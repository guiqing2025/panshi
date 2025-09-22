"""
RAG第四阶段性能优化API端点
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import logging
import asyncio

from app.services.rag_stage4_performance import (
    rag_stage4_performance_optimizer,
    LoadBalancerConfig,
    RAGStage4PerformanceOptimizer
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/rag-stage4-performance", tags=["RAG Stage 4 Performance"])


class PerformanceQueryRequest(BaseModel):
    """性能优化查询请求"""
    query: str = Field(..., description="用户查询", min_length=1, max_length=1000)
    user_id: Optional[str] = Field(None, description="用户ID")
    session_id: Optional[str] = Field(None, description="会话ID")
    stream: bool = Field(False, description="是否流式响应")
    use_cache: bool = Field(True, description="是否使用缓存")


class LoadBalancerConfigRequest(BaseModel):
    """负载均衡配置请求"""
    max_concurrent_requests: Optional[int] = Field(None, description="最大并发请求数", ge=1, le=1000)
    request_timeout: Optional[float] = Field(None, description="请求超时时间", ge=1.0, le=300.0)
    health_check_interval: Optional[float] = Field(None, description="健康检查间隔", ge=1.0, le=60.0)
    circuit_breaker_threshold: Optional[int] = Field(None, description="熔断器阈值", ge=1, le=100)
    circuit_breaker_timeout: Optional[float] = Field(None, description="熔断器超时时间", ge=10.0, le=600.0)
    retry_attempts: Optional[int] = Field(None, description="重试次数", ge=0, le=10)
    retry_delay: Optional[float] = Field(None, description="重试延迟", ge=0.1, le=10.0)


class PerformanceResponse(BaseModel):
    """性能优化响应"""
    success: bool
    response: str
    used_rag: bool
    processing_time: float
    cached: bool
    request_id: str
    error: Optional[str] = None


async def get_performance_optimizer():
    """获取性能优化器实例"""
    return rag_stage4_performance_optimizer


@router.post("/query", response_model=PerformanceResponse)
async def process_optimized_query(
    request: PerformanceQueryRequest,
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    处理性能优化的查询请求
    """
    try:
        logger.info(f"收到性能优化查询: {request.query[:100]}...")
        
        result = await optimizer.process_query_optimized(
            query=request.query,
            user_id=request.user_id,
            session_id=request.session_id,
            stream=request.stream,
            use_cache=request.use_cache
        )
        
        return PerformanceResponse(
            success=result["success"],
            response=result["response"],
            used_rag=result["used_rag"],
            processing_time=result["processing_time"],
            cached=result["cached"],
            request_id=result["request_id"],
            error=result.get("error")
        )
        
    except Exception as e:
        logger.error(f"性能优化查询处理失败: {e}")
        raise HTTPException(status_code=500, detail=f"查询处理失败: {str(e)}")


@router.get("/performance-report")
async def get_performance_report(
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    获取性能报告
    """
    try:
        report = await optimizer.get_performance_report()
        return report
        
    except Exception as e:
        logger.error(f"获取性能报告失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取性能报告失败: {str(e)}")


@router.get("/optimization-recommendations")
async def get_optimization_recommendations(
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    获取性能优化建议
    """
    try:
        recommendations = await optimizer.optimize_performance()
        return recommendations
        
    except Exception as e:
        logger.error(f"获取优化建议失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取优化建议失败: {str(e)}")


@router.post("/config")
async def update_load_balancer_config(
    request: LoadBalancerConfigRequest,
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    更新负载均衡配置
    """
    try:
        # 创建新配置
        new_config = LoadBalancerConfig()
        
        # 应用更新的配置
        if request.max_concurrent_requests:
            new_config.max_concurrent_requests = request.max_concurrent_requests
        if request.request_timeout:
            new_config.request_timeout = request.request_timeout
        if request.health_check_interval:
            new_config.health_check_interval = request.health_check_interval
        if request.circuit_breaker_threshold:
            new_config.circuit_breaker_threshold = request.circuit_breaker_threshold
        if request.circuit_breaker_timeout:
            new_config.circuit_breaker_timeout = request.circuit_breaker_timeout
        if request.retry_attempts:
            new_config.retry_attempts = request.retry_attempts
        if request.retry_delay:
            new_config.retry_delay = request.retry_delay
        
        # 更新优化器配置
        optimizer.config = new_config
        
        # 更新信号量
        optimizer.semaphore = asyncio.Semaphore(new_config.max_concurrent_requests)
        
        return {
            "success": True,
            "message": "负载均衡配置更新成功",
            "config": {
                "max_concurrent_requests": new_config.max_concurrent_requests,
                "request_timeout": new_config.request_timeout,
                "health_check_interval": new_config.health_check_interval,
                "circuit_breaker_threshold": new_config.circuit_breaker_threshold,
                "circuit_breaker_timeout": new_config.circuit_breaker_timeout,
                "retry_attempts": new_config.retry_attempts,
                "retry_delay": new_config.retry_delay
            }
        }
        
    except Exception as e:
        logger.error(f"更新负载均衡配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"配置更新失败: {str(e)}")


@router.get("/config")
async def get_load_balancer_config(
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    获取负载均衡配置
    """
    try:
        config = optimizer.config
        return {
            "max_concurrent_requests": config.max_concurrent_requests,
            "request_timeout": config.request_timeout,
            "health_check_interval": config.health_check_interval,
            "circuit_breaker_threshold": config.circuit_breaker_threshold,
            "circuit_breaker_timeout": config.circuit_breaker_timeout,
            "retry_attempts": config.retry_attempts,
            "retry_delay": config.retry_delay
        }
        
    except Exception as e:
        logger.error(f"获取负载均衡配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取配置失败: {str(e)}")


@router.get("/health")
async def performance_health_check(
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    性能优化服务健康检查
    """
    try:
        # 检查优化器状态
        health_status = {
            "status": "healthy" if optimizer._initialized else "not_initialized",
            "initialized": optimizer._initialized,
            "circuit_breaker": {
                "is_open": optimizer.circuit_breaker.is_open,
                "failure_count": optimizer.circuit_breaker.failure_count,
                "success_count": optimizer.circuit_breaker.success_count
            },
            "active_requests": optimizer.active_requests,
            "queue_size": optimizer.request_queue.qsize(),
            "cache_size": len(optimizer.response_cache),
            "metrics": {
                "response_time": optimizer.metrics.response_time,
                "throughput": optimizer.metrics.throughput,
                "error_rate": optimizer.metrics.error_rate,
                "cache_hit_rate": optimizer.metrics.cache_hit_rate
            }
        }
        
        return health_status
        
    except Exception as e:
        logger.error(f"性能优化健康检查失败: {e}")
        raise HTTPException(status_code=500, detail=f"健康检查失败: {str(e)}")


@router.post("/reset-circuit-breaker")
async def reset_circuit_breaker(
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    重置熔断器
    """
    try:
        optimizer._reset_circuit_breaker()
        return {
            "success": True,
            "message": "熔断器已重置"
        }
        
    except Exception as e:
        logger.error(f"重置熔断器失败: {e}")
        raise HTTPException(status_code=500, detail=f"重置熔断器失败: {str(e)}")


@router.post("/clear-cache")
async def clear_cache(
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    清空缓存
    """
    try:
        optimizer.response_cache.clear()
        optimizer.cache_stats = {"hits": 0, "misses": 0}
        
        return {
            "success": True,
            "message": "缓存已清空"
        }
        
    except Exception as e:
        logger.error(f"清空缓存失败: {e}")
        raise HTTPException(status_code=500, detail=f"清空缓存失败: {str(e)}")


@router.get("/cache-stats")
async def get_cache_stats(
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    获取缓存统计信息
    """
    try:
        total_requests = optimizer.cache_stats["hits"] + optimizer.cache_stats["misses"]
        hit_rate = optimizer.cache_stats["hits"] / total_requests if total_requests > 0 else 0
        
        return {
            "cache_size": len(optimizer.response_cache),
            "hits": optimizer.cache_stats["hits"],
            "misses": optimizer.cache_stats["misses"],
            "hit_rate": hit_rate,
            "total_requests": total_requests
        }
        
    except Exception as e:
        logger.error(f"获取缓存统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取缓存统计失败: {str(e)}")


@router.post("/initialize")
async def initialize_performance_optimizer(
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    初始化性能优化器
    """
    try:
        await optimizer.initialize()
        return {
            "success": True,
            "message": "性能优化器初始化成功"
        }
        
    except Exception as e:
        logger.error(f"性能优化器初始化失败: {e}")
        raise HTTPException(status_code=500, detail=f"初始化失败: {str(e)}")


@router.post("/test")
async def test_performance_optimization(
    optimizer: RAGStage4PerformanceOptimizer = Depends(get_performance_optimizer)
):
    """
    测试性能优化功能
    """
    try:
        # 测试查询
        test_query = "什么是数据合规管理？"
        
        result = await optimizer.process_query_optimized(
            query=test_query,
            user_id="test_user",
            session_id="test_session",
            use_cache=True
        )
        
        return {
            "success": True,
            "test_query": test_query,
            "result": {
                "success": result["success"],
                "used_rag": result["used_rag"],
                "processing_time": result["processing_time"],
                "cached": result["cached"],
                "response_length": len(result["response"]) if result["response"] else 0,
                "error": result.get("error")
            },
            "performance_metrics": {
                "response_time": optimizer.metrics.response_time,
                "throughput": optimizer.metrics.throughput,
                "error_rate": optimizer.metrics.error_rate,
                "cache_hit_rate": optimizer.metrics.cache_hit_rate
            }
        }
        
    except Exception as e:
        logger.error(f"性能优化测试失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试失败: {str(e)}")
