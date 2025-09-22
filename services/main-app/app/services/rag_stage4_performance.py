"""
RAG第四阶段：性能优化服务
优化RAG链响应时间、提升检索准确性、实现并发请求处理、添加性能监控、实现系统负载均衡
"""

import logging
import time
import asyncio
import concurrent.futures
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from collections import defaultdict, deque
import statistics

from app.core.config import settings
from app.services.rag_stage4_integration import RAGStage4IntegrationService

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """性能指标"""
    response_time: float = 0.0
    throughput: float = 0.0
    error_rate: float = 0.0
    cache_hit_rate: float = 0.0
    memory_usage: float = 0.0
    cpu_usage: float = 0.0
    active_connections: int = 0
    queue_size: int = 0


@dataclass
class LoadBalancerConfig:
    """负载均衡配置"""
    max_concurrent_requests: int = 100
    request_timeout: float = 30.0
    health_check_interval: float = 5.0
    circuit_breaker_threshold: int = 10
    circuit_breaker_timeout: float = 60.0
    retry_attempts: int = 3
    retry_delay: float = 1.0


@dataclass
class CircuitBreakerState:
    """熔断器状态"""
    is_open: bool = False
    failure_count: int = 0
    last_failure_time: Optional[datetime] = None
    success_count: int = 0


class RAGStage4PerformanceOptimizer:
    """RAG第四阶段性能优化器"""
    
    def __init__(self, config: Optional[LoadBalancerConfig] = None):
        self.config = config or LoadBalancerConfig()
        self.rag_service = RAGStage4IntegrationService()
        
        # 性能监控
        self.metrics = PerformanceMetrics()
        self.metrics_history = deque(maxlen=1000)  # 保留最近1000个指标
        
        # 负载均衡
        self.active_requests = 0
        self.request_queue = asyncio.Queue(maxsize=self.config.max_concurrent_requests)
        self.circuit_breaker = CircuitBreakerState()
        
        # 缓存
        self.response_cache = {}
        self.cache_stats = {"hits": 0, "misses": 0}
        
        # 并发控制
        self.semaphore = asyncio.Semaphore(self.config.max_concurrent_requests)
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=10)
        
        # 性能统计
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "cached_requests": 0,
            "response_times": deque(maxlen=1000),
            "error_types": defaultdict(int)
        }
        
        self._initialized = False
    
    async def initialize(self):
        """初始化性能优化器"""
        if self._initialized:
            return
        
        try:
            # 初始化RAG服务
            await self.rag_service.initialize()
            
            # 启动监控任务
            asyncio.create_task(self._monitor_performance())
            asyncio.create_task(self._health_check_loop())
            
            self._initialized = True
            logger.info("RAG第四阶段性能优化器初始化完成")
            
        except Exception as e:
            logger.error(f"RAG第四阶段性能优化器初始化失败: {e}")
            raise
    
    async def process_query_optimized(self, 
                                    query: str, 
                                    user_id: Optional[str] = None,
                                    session_id: Optional[str] = None,
                                    stream: bool = False,
                                    use_cache: bool = True) -> Dict[str, Any]:
        """
        优化的查询处理 - 包含性能优化和负载均衡
        """
        start_time = time.time()
        request_id = f"{user_id}_{session_id}_{int(start_time)}"
        
        try:
            # 检查熔断器状态
            if self.circuit_breaker.is_open:
                if self._should_reset_circuit_breaker():
                    self._reset_circuit_breaker()
                else:
                    raise Exception("服务暂时不可用，熔断器已打开")
            
            # 检查缓存
            if use_cache:
                cached_response = self._get_cached_response(query, user_id)
                if cached_response:
                    self.cache_stats["hits"] += 1
                    self.stats["cached_requests"] += 1
                    return {
                        "success": True,
                        "response": cached_response["response"],
                        "used_rag": cached_response["used_rag"],
                        "processing_time": time.time() - start_time,
                        "cached": True,
                        "request_id": request_id
                    }
                else:
                    self.cache_stats["misses"] += 1
            
            # 并发控制
            async with self.semaphore:
                # 处理请求
                result = await self._process_with_retry(
                    query=query,
                    user_id=user_id,
                    session_id=session_id,
                    stream=stream
                )
                
                # 更新统计
                self._update_stats(result, time.time() - start_time)
                
                # 缓存结果
                if use_cache and result.get("success"):
                    self._cache_response(query, user_id, result)
                
                return {
                    **result,
                    "request_id": request_id,
                    "cached": False
                }
                
        except Exception as e:
            # 更新错误统计
            self.stats["failed_requests"] += 1
            self.stats["error_types"][type(e).__name__] += 1
            self._update_circuit_breaker(False)
            
            logger.error(f"优化查询处理失败: {e}")
            return {
                "success": False,
                "response": "",
                "used_rag": False,
                "processing_time": time.time() - start_time,
                "error": str(e),
                "request_id": request_id
            }
    
    async def _process_with_retry(self, **kwargs) -> Dict[str, Any]:
        """带重试的请求处理"""
        last_exception = None
        
        for attempt in range(self.config.retry_attempts):
            try:
                result = await self.rag_service.process_query(**kwargs)
                self._update_circuit_breaker(True)
                return {
                    "success": result.success,
                    "response": result.response,
                    "used_rag": result.used_rag,
                    "processing_time": result.processing_time,
                    "stages_completed": result.stages_completed,
                    "metadata": result.metadata,
                    "error": result.error
                }
                
            except Exception as e:
                last_exception = e
                if attempt < self.config.retry_attempts - 1:
                    await asyncio.sleep(self.config.retry_delay * (2 ** attempt))  # 指数退避
                    logger.warning(f"请求重试 {attempt + 1}/{self.config.retry_attempts}: {e}")
                else:
                    logger.error(f"请求最终失败: {e}")
        
        raise last_exception
    
    def _get_cached_response(self, query: str, user_id: Optional[str]) -> Optional[Dict[str, Any]]:
        """获取缓存的响应"""
        cache_key = f"{user_id}_{hash(query)}"
        cached = self.response_cache.get(cache_key)
        
        if cached and time.time() - cached["timestamp"] < 300:  # 5分钟缓存
            return cached["data"]
        
        return None
    
    def _cache_response(self, query: str, user_id: Optional[str], result: Dict[str, Any]):
        """缓存响应"""
        cache_key = f"{user_id}_{hash(query)}"
        self.response_cache[cache_key] = {
            "data": result,
            "timestamp": time.time()
        }
        
        # 清理过期缓存
        if len(self.response_cache) > 1000:
            self._cleanup_cache()
    
    def _cleanup_cache(self):
        """清理过期缓存"""
        current_time = time.time()
        expired_keys = [
            key for key, value in self.response_cache.items()
            if current_time - value["timestamp"] > 300
        ]
        
        for key in expired_keys:
            del self.response_cache[key]
    
    def _update_circuit_breaker(self, success: bool):
        """更新熔断器状态"""
        if success:
            self.circuit_breaker.success_count += 1
            self.circuit_breaker.failure_count = 0
            
            if self.circuit_breaker.is_open:
                self.circuit_breaker.is_open = False
                logger.info("熔断器重置为关闭状态")
        else:
            self.circuit_breaker.failure_count += 1
            self.circuit_breaker.last_failure_time = datetime.now()
            
            if self.circuit_breaker.failure_count >= self.config.circuit_breaker_threshold:
                self.circuit_breaker.is_open = True
                logger.warning("熔断器打开，服务暂时不可用")
    
    def _should_reset_circuit_breaker(self) -> bool:
        """检查是否应该重置熔断器"""
        if not self.circuit_breaker.is_open:
            return False
        
        if self.circuit_breaker.last_failure_time:
            time_since_failure = datetime.now() - self.circuit_breaker.last_failure_time
            return time_since_failure.total_seconds() >= self.config.circuit_breaker_timeout
        
        return False
    
    def _reset_circuit_breaker(self):
        """重置熔断器"""
        self.circuit_breaker.is_open = False
        self.circuit_breaker.failure_count = 0
        self.circuit_breaker.success_count = 0
        self.circuit_breaker.last_failure_time = None
        logger.info("熔断器已重置")
    
    def _update_stats(self, result: Dict[str, Any], response_time: float):
        """更新统计信息"""
        self.stats["total_requests"] += 1
        self.stats["response_times"].append(response_time)
        
        if result.get("success"):
            self.stats["successful_requests"] += 1
        else:
            self.stats["failed_requests"] += 1
    
    async def _monitor_performance(self):
        """性能监控循环"""
        while True:
            try:
                await asyncio.sleep(10)  # 每10秒更新一次
                await self._update_metrics()
                
            except Exception as e:
                logger.error(f"性能监控失败: {e}")
                await asyncio.sleep(30)  # 出错时等待更长时间
    
    async def _update_metrics(self):
        """更新性能指标"""
        try:
            # 计算响应时间统计
            if self.stats["response_times"]:
                response_times = list(self.stats["response_times"])
                self.metrics.response_time = statistics.mean(response_times)
            
            # 计算吞吐量
            if self.stats["total_requests"] > 0:
                self.metrics.throughput = self.stats["successful_requests"] / self.stats["total_requests"]
            
            # 计算错误率
            if self.stats["total_requests"] > 0:
                self.metrics.error_rate = self.stats["failed_requests"] / self.stats["total_requests"]
            
            # 计算缓存命中率
            total_cache_requests = self.cache_stats["hits"] + self.cache_stats["misses"]
            if total_cache_requests > 0:
                self.metrics.cache_hit_rate = self.cache_stats["hits"] / total_cache_requests
            
            # 更新连接数
            self.metrics.active_connections = self.active_requests
            self.metrics.queue_size = self.request_queue.qsize()
            
            # 保存历史指标
            self.metrics_history.append({
                "timestamp": datetime.now(),
                "metrics": self.metrics
            })
            
        except Exception as e:
            logger.error(f"更新性能指标失败: {e}")
    
    async def _health_check_loop(self):
        """健康检查循环"""
        while True:
            try:
                await asyncio.sleep(self.config.health_check_interval)
                await self._perform_health_check()
                
            except Exception as e:
                logger.error(f"健康检查失败: {e}")
                await asyncio.sleep(30)
    
    async def _perform_health_check(self):
        """执行健康检查"""
        try:
            # 检查RAG服务健康状态
            health_status = await self.rag_service.health_check()
            
            if health_status.get("status") != "healthy":
                logger.warning(f"RAG服务健康状态异常: {health_status}")
            
        except Exception as e:
            logger.error(f"健康检查执行失败: {e}")
    
    async def get_performance_report(self) -> Dict[str, Any]:
        """获取性能报告"""
        try:
            # 计算最近1小时的统计
            one_hour_ago = datetime.now() - timedelta(hours=1)
            recent_metrics = [
                m for m in self.metrics_history
                if m["timestamp"] > one_hour_ago
            ]
            
            # 计算趋势
            if len(recent_metrics) > 1:
                response_time_trend = self._calculate_trend(
                    [m["metrics"].response_time for m in recent_metrics]
                )
                throughput_trend = self._calculate_trend(
                    [m["metrics"].throughput for m in recent_metrics]
                )
            else:
                response_time_trend = 0.0
                throughput_trend = 0.0
            
            return {
                "current_metrics": {
                    "response_time": self.metrics.response_time,
                    "throughput": self.metrics.throughput,
                    "error_rate": self.metrics.error_rate,
                    "cache_hit_rate": self.metrics.cache_hit_rate,
                    "active_connections": self.metrics.active_connections,
                    "queue_size": self.metrics.queue_size
                },
                "trends": {
                    "response_time_trend": response_time_trend,
                    "throughput_trend": throughput_trend
                },
                "statistics": {
                    "total_requests": self.stats["total_requests"],
                    "successful_requests": self.stats["successful_requests"],
                    "failed_requests": self.stats["failed_requests"],
                    "cached_requests": self.stats["cached_requests"],
                    "error_types": dict(self.stats["error_types"])
                },
                "circuit_breaker": {
                    "is_open": self.circuit_breaker.is_open,
                    "failure_count": self.circuit_breaker.failure_count,
                    "success_count": self.circuit_breaker.success_count
                },
                "cache_stats": self.cache_stats,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"生成性能报告失败: {e}")
            return {"error": str(e)}
    
    def _calculate_trend(self, values: List[float]) -> float:
        """计算趋势（简单线性回归斜率）"""
        if len(values) < 2:
            return 0.0
        
        n = len(values)
        x = list(range(n))
        y = values
        
        # 计算斜率
        x_mean = sum(x) / n
        y_mean = sum(y) / n
        
        numerator = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return 0.0
        
        return numerator / denominator
    
    async def optimize_performance(self) -> Dict[str, Any]:
        """性能优化建议"""
        try:
            recommendations = []
            
            # 响应时间优化
            if self.metrics.response_time > 5.0:
                recommendations.append({
                    "type": "response_time",
                    "priority": "high",
                    "message": "响应时间过长，建议优化检索策略或增加缓存",
                    "current_value": self.metrics.response_time,
                    "target_value": 2.0
                })
            
            # 错误率优化
            if self.metrics.error_rate > 0.1:
                recommendations.append({
                    "type": "error_rate",
                    "priority": "high",
                    "message": "错误率过高，建议检查服务稳定性",
                    "current_value": self.metrics.error_rate,
                    "target_value": 0.05
                })
            
            # 缓存命中率优化
            if self.metrics.cache_hit_rate < 0.3:
                recommendations.append({
                    "type": "cache_hit_rate",
                    "priority": "medium",
                    "message": "缓存命中率较低，建议优化缓存策略",
                    "current_value": self.metrics.cache_hit_rate,
                    "target_value": 0.5
                })
            
            # 吞吐量优化
            if self.metrics.throughput < 0.8:
                recommendations.append({
                    "type": "throughput",
                    "priority": "medium",
                    "message": "吞吐量较低，建议优化并发处理",
                    "current_value": self.metrics.throughput,
                    "target_value": 0.9
                })
            
            return {
                "recommendations": recommendations,
                "optimization_score": self._calculate_optimization_score(),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"生成性能优化建议失败: {e}")
            return {"error": str(e)}
    
    def _calculate_optimization_score(self) -> float:
        """计算优化评分（0-100）"""
        try:
            score = 100.0
            
            # 响应时间评分
            if self.metrics.response_time > 5.0:
                score -= 30
            elif self.metrics.response_time > 2.0:
                score -= 15
            
            # 错误率评分
            if self.metrics.error_rate > 0.1:
                score -= 25
            elif self.metrics.error_rate > 0.05:
                score -= 10
            
            # 缓存命中率评分
            if self.metrics.cache_hit_rate < 0.3:
                score -= 15
            elif self.metrics.cache_hit_rate < 0.5:
                score -= 8
            
            # 吞吐量评分
            if self.metrics.throughput < 0.8:
                score -= 20
            elif self.metrics.throughput < 0.9:
                score -= 10
            
            return max(0.0, score)
            
        except Exception as e:
            logger.error(f"计算优化评分失败: {e}")
            return 0.0


# 全局实例
rag_stage4_performance_optimizer = RAGStage4PerformanceOptimizer()
