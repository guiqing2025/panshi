"""
重排序参数优化服务
实现重排序参数的自动优化和性能监控
"""

import logging
import asyncio
import json
from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel
from datetime import datetime, timedelta
from app.core.config import settings

logger = logging.getLogger(__name__)


class OptimizationConfig(BaseModel):
    """优化配置模型"""
    top_k: int = 10
    similarity_threshold: float = 0.7
    rerank_top_k: int = 5
    normalize_scores: bool = True
    batch_size: int = 32
    max_documents: int = 100


class PerformanceMetrics(BaseModel):
    """性能指标模型"""
    query: str
    response_time_ms: float
    accuracy_score: float
    relevance_score: float
    user_satisfaction: Optional[float] = None
    timestamp: datetime
    config_used: OptimizationConfig


class OptimizationResult(BaseModel):
    """优化结果模型"""
    best_config: OptimizationConfig
    performance_improvement: float
    recommendations: List[str]
    test_results: List[PerformanceMetrics]


class RerankingOptimizer:
    """重排序参数优化器"""
    
    def __init__(self):
        self.performance_history: List[PerformanceMetrics] = []
        self.optimization_history: List[OptimizationResult] = []
        
        # 默认配置
        self.default_config = OptimizationConfig()
        
        # 优化参数范围
        self.param_ranges = {
            "top_k": [5, 10, 15, 20, 25],
            "similarity_threshold": [0.5, 0.6, 0.7, 0.8, 0.9],
            "rerank_top_k": [3, 5, 7, 10, 15],
            "batch_size": [16, 32, 64, 128],
            "max_documents": [50, 100, 150, 200]
        }
        
        # 性能权重
        self.performance_weights = {
            "response_time": 0.3,
            "accuracy": 0.4,
            "relevance": 0.3
        }
    
    async def record_performance(
        self,
        query: str,
        response_time_ms: float,
        config: OptimizationConfig,
        accuracy_score: float = 0.0,
        relevance_score: float = 0.0,
        user_satisfaction: Optional[float] = None
    ):
        """
        记录性能指标
        
        Args:
            query: 查询文本
            response_time_ms: 响应时间（毫秒）
            config: 使用的配置
            accuracy_score: 准确度分数
            relevance_score: 相关性分数
            user_satisfaction: 用户满意度
        """
        metrics = PerformanceMetrics(
            query=query,
            response_time_ms=response_time_ms,
            accuracy_score=accuracy_score,
            relevance_score=relevance_score,
            user_satisfaction=user_satisfaction,
            timestamp=datetime.now(),
            config_used=config
        )
        
        self.performance_history.append(metrics)
        
        # 保持历史记录在合理范围内
        if len(self.performance_history) > 1000:
            self.performance_history = self.performance_history[-500:]
        
        logger.info(f"记录性能指标: 查询='{query[:50]}...', 响应时间={response_time_ms:.2f}ms, 准确度={accuracy_score:.2f}")
    
    def calculate_performance_score(self, metrics: PerformanceMetrics) -> float:
        """
        计算综合性能分数
        
        Args:
            metrics: 性能指标
            
        Returns:
            float: 综合性能分数 (0-1)
        """
        # 响应时间分数（越小越好）
        time_score = max(0, 1 - (metrics.response_time_ms / 5000))  # 5秒为基准
        
        # 准确度分数
        accuracy_score = metrics.accuracy_score
        
        # 相关性分数
        relevance_score = metrics.relevance_score
        
        # 综合分数
        total_score = (
            time_score * self.performance_weights["response_time"] +
            accuracy_score * self.performance_weights["accuracy"] +
            relevance_score * self.performance_weights["relevance"]
        )
        
        return min(1.0, max(0.0, total_score))
    
    def analyze_performance_trends(self, days: int = 7) -> Dict[str, Any]:
        """
        分析性能趋势
        
        Args:
            days: 分析的天数
            
        Returns:
            Dict[str, Any]: 性能趋势分析结果
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_metrics = [
            m for m in self.performance_history 
            if m.timestamp >= cutoff_date
        ]
        
        if not recent_metrics:
            return {
                "trend": "no_data",
                "avg_response_time": 0.0,
                "avg_accuracy": 0.0,
                "avg_relevance": 0.0,
                "total_queries": 0
            }
        
        # 计算平均值
        avg_response_time = sum(m.response_time_ms for m in recent_metrics) / len(recent_metrics)
        avg_accuracy = sum(m.accuracy_score for m in recent_metrics) / len(recent_metrics)
        avg_relevance = sum(m.relevance_score for m in recent_metrics) / len(recent_metrics)
        
        # 分析趋势
        if len(recent_metrics) >= 2:
            # 比较前半段和后半段
            mid_point = len(recent_metrics) // 2
            first_half = recent_metrics[:mid_point]
            second_half = recent_metrics[mid_point:]
            
            first_avg_time = sum(m.response_time_ms for m in first_half) / len(first_half)
            second_avg_time = sum(m.response_time_ms for m in second_half) / len(second_half)
            
            if second_avg_time < first_avg_time * 0.9:
                trend = "improving"
            elif second_avg_time > first_avg_time * 1.1:
                trend = "degrading"
            else:
                trend = "stable"
        else:
            trend = "insufficient_data"
        
        return {
            "trend": trend,
            "avg_response_time": avg_response_time,
            "avg_accuracy": avg_accuracy,
            "avg_relevance": avg_relevance,
            "total_queries": len(recent_metrics),
            "performance_score": (
                avg_accuracy * self.performance_weights["accuracy"] +
                avg_relevance * self.performance_weights["relevance"] +
                max(0, 1 - (avg_response_time / 5000)) * self.performance_weights["response_time"]
            )
        }
    
    def get_optimal_config(self, query_type: str = "general") -> OptimizationConfig:
        """
        获取最优配置
        
        Args:
            query_type: 查询类型 ("simple", "complex", "general")
            
        Returns:
            OptimizationConfig: 最优配置
        """
        if not self.performance_history:
            return self.default_config
        
        # 根据查询类型筛选历史数据
        if query_type == "simple":
            relevant_metrics = [
                m for m in self.performance_history 
                if len(m.query) < 50 and m.response_time_ms < 2000
            ]
        elif query_type == "complex":
            relevant_metrics = [
                m for m in self.performance_history 
                if len(m.query) > 100 or m.response_time_ms > 3000
            ]
        else:
            relevant_metrics = self.performance_history
        
        if not relevant_metrics:
            return self.default_config
        
        # 按配置分组并计算平均性能
        config_performance = {}
        for metrics in relevant_metrics:
            config_key = (
                metrics.config_used.top_k,
                metrics.config_used.similarity_threshold,
                metrics.config_used.rerank_top_k
            )
            
            if config_key not in config_performance:
                config_performance[config_key] = []
            
            performance_score = self.calculate_performance_score(metrics)
            config_performance[config_key].append(performance_score)
        
        # 找到最佳配置
        best_config_key = None
        best_avg_score = 0.0
        
        for config_key, scores in config_performance.items():
            avg_score = sum(scores) / len(scores)
            if avg_score > best_avg_score:
                best_avg_score = avg_score
                best_config_key = config_key
        
        if best_config_key:
            top_k, similarity_threshold, rerank_top_k = best_config_key
            return OptimizationConfig(
                top_k=top_k,
                similarity_threshold=similarity_threshold,
                rerank_top_k=rerank_top_k,
                normalize_scores=True,
                batch_size=32,
                max_documents=100
            )
        else:
            return self.default_config
    
    def generate_optimization_recommendations(self) -> List[str]:
        """
        生成优化建议
        
        Returns:
            List[str]: 优化建议列表
        """
        recommendations = []
        
        if not self.performance_history:
            return ["暂无性能数据，建议收集更多测试数据"]
        
        # 分析最近性能
        recent_trends = self.analyze_performance_trends(days=7)
        
        # 响应时间建议
        if recent_trends["avg_response_time"] > 3000:
            recommendations.append("响应时间过长，建议减少top_k或rerank_top_k参数")
        
        # 准确度建议
        if recent_trends["avg_accuracy"] < 0.7:
            recommendations.append("准确度较低，建议提高similarity_threshold或增加rerank_top_k")
        
        # 相关性建议
        if recent_trends["avg_relevance"] < 0.7:
            recommendations.append("相关性较低，建议优化重排序模型或调整检索策略")
        
        # 趋势建议
        if recent_trends["trend"] == "degrading":
            recommendations.append("性能呈下降趋势，建议检查系统配置或模型状态")
        elif recent_trends["trend"] == "improving":
            recommendations.append("性能呈改善趋势，当前配置效果良好")
        
        # 数据量建议
        if recent_trends["total_queries"] < 50:
            recommendations.append("测试数据较少，建议增加测试用例以获得更准确的优化结果")
        
        return recommendations
    
    async def optimize_parameters(
        self,
        test_queries: List[str],
        current_config: Optional[OptimizationConfig] = None
    ) -> OptimizationResult:
        """
        优化参数
        
        Args:
            test_queries: 测试查询列表
            current_config: 当前配置
            
        Returns:
            OptimizationResult: 优化结果
        """
        if current_config is None:
            current_config = self.default_config
        
        logger.info(f"开始参数优化，测试查询数: {len(test_queries)}")
        
        # 测试当前配置
        current_performance = await self._test_config(current_config, test_queries)
        
        # 测试不同参数组合
        best_config = current_config
        best_performance = current_performance
        
        # 测试top_k参数
        for top_k in self.param_ranges["top_k"]:
            test_config = current_config.copy()
            test_config.top_k = top_k
            
            performance = await self._test_config(test_config, test_queries)
            if performance > best_performance:
                best_performance = performance
                best_config = test_config
        
        # 测试similarity_threshold参数
        for threshold in self.param_ranges["similarity_threshold"]:
            test_config = current_config.copy()
            test_config.similarity_threshold = threshold
            
            performance = await self._test_config(test_config, test_queries)
            if performance > best_performance:
                best_performance = performance
                best_config = test_config
        
        # 测试rerank_top_k参数
        for rerank_top_k in self.param_ranges["rerank_top_k"]:
            test_config = current_config.copy()
            test_config.rerank_top_k = rerank_top_k
            
            performance = await self._test_config(test_config, test_queries)
            if performance > best_performance:
                best_performance = performance
                best_config = test_config
        
        # 计算性能提升
        performance_improvement = ((best_performance - current_performance) / current_performance) * 100
        
        # 生成建议
        recommendations = self.generate_optimization_recommendations()
        
        # 创建优化结果
        result = OptimizationResult(
            best_config=best_config,
            performance_improvement=performance_improvement,
            recommendations=recommendations,
            test_results=[]
        )
        
        self.optimization_history.append(result)
        
        logger.info(f"参数优化完成，性能提升: {performance_improvement:.2f}%")
        
        return result
    
    async def _test_config(
        self,
        config: OptimizationConfig,
        test_queries: List[str]
    ) -> float:
        """
        测试配置性能
        
        Args:
            config: 测试配置
            test_queries: 测试查询
            
        Returns:
            float: 平均性能分数
        """
        # 这里应该实际调用检索服务进行测试
        # 为了演示，我们返回一个模拟的性能分数
        await asyncio.sleep(0.1)  # 模拟测试时间
        
        # 基于配置参数计算模拟性能分数
        time_score = max(0, 1 - (config.top_k * 10) / 1000)  # top_k越大，时间越长
        accuracy_score = min(1.0, config.similarity_threshold + 0.2)  # 阈值越高，准确度越高
        relevance_score = min(1.0, config.rerank_top_k / 10)  # rerank_top_k越大，相关性越好
        
        return (
            time_score * self.performance_weights["response_time"] +
            accuracy_score * self.performance_weights["accuracy"] +
            relevance_score * self.performance_weights["relevance"]
        )
    
    def get_optimization_history(self) -> List[Dict[str, Any]]:
        """获取优化历史"""
        return [
            {
                "timestamp": result.best_config,
                "best_config": result.best_config.dict(),
                "performance_improvement": result.performance_improvement,
                "recommendations": result.recommendations
            }
            for result in self.optimization_history
        ]
    
    def export_performance_data(self, filepath: str):
        """导出性能数据"""
        data = {
            "performance_history": [
                {
                    "query": m.query,
                    "response_time_ms": m.response_time_ms,
                    "accuracy_score": m.accuracy_score,
                    "relevance_score": m.relevance_score,
                    "user_satisfaction": m.user_satisfaction,
                    "timestamp": m.timestamp.isoformat(),
                    "config_used": m.config_used.dict()
                }
                for m in self.performance_history
            ],
            "optimization_history": self.get_optimization_history()
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"性能数据已导出到: {filepath}")


# 全局重排序优化器实例
reranking_optimizer = RerankingOptimizer()