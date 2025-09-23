"""
重排序优化API端点
"""

import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field

from app.services.reranking_optimizer import reranking_optimizer, OptimizationConfig, PerformanceMetrics
from app.core.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reranking-optimization", tags=["reranking-optimization"])


class PerformanceRecordRequest(BaseModel):
    """性能记录请求"""
    response_time: float = Field(..., description="响应时间（秒）")
    success_rate: float = Field(..., description="成功率（0-1）")
    relevance_score: float = Field(..., description="相关性分数（0-1）")
    throughput: float = Field(..., description="吞吐量（查询/秒）")
    query_complexity: str = Field(default="medium", description="查询复杂度")


class OptimizationSuggestionRequest(BaseModel):
    """优化建议请求"""
    query_complexity: str = Field(default="medium", description="查询复杂度")


class ParameterOptimizationRequest(BaseModel):
    """参数优化请求"""
    parameter: str = Field(..., description="参数名称")
    value: Any = Field(..., description="新参数值")
    reason: str = Field(default="manual_optimization", description="优化原因")


@router.post("/record-performance")
async def record_performance(
    request: PerformanceRecordRequest,
    current_user: dict = Depends(get_current_user)
):
    """记录重排序性能指标"""
    try:
        # 验证输入
        if not (0 <= request.success_rate <= 1):
            raise HTTPException(status_code=400, detail="成功率必须在0-1之间")
        
        if not (0 <= request.relevance_score <= 1):
            raise HTTPException(status_code=400, detail="相关性分数必须在0-1之间")
        
        if request.query_complexity not in ["simple", "medium", "complex"]:
            raise HTTPException(status_code=400, detail="查询复杂度必须是 simple, medium 或 complex")
        
        # 创建性能指标对象
        metrics = PerformanceMetrics(
            response_time=request.response_time,
            success_rate=request.success_rate,
            relevance_score=request.relevance_score,
            throughput=request.throughput
        )
        
        # 记录性能
        reranking_optimizer.record_performance(
            config=reranking_optimizer.current_config,
            metrics=metrics,
            query_complexity=request.query_complexity
        )
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 记录重排序性能指标")
        
        return {
            "status": "success",
            "message": "性能指标已记录",
            "recorded_metrics": {
                "response_time": metrics.response_time,
                "success_rate": metrics.success_rate,
                "relevance_score": metrics.relevance_score,
                "throughput": metrics.throughput,
                "query_complexity": request.query_complexity
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"记录性能指标失败: {e}")
        raise HTTPException(status_code=500, detail=f"记录性能指标失败: {str(e)}")


@router.post("/suggest-optimization")
async def suggest_optimization(
    request: OptimizationSuggestionRequest,
    current_user: dict = Depends(get_current_user)
):
    """获取重排序参数优化建议"""
    try:
        suggestions = reranking_optimizer.suggest_optimization(
            query_complexity=request.query_complexity
        )
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 获取优化建议")
        
        return suggestions
        
    except Exception as e:
        logger.error(f"获取优化建议失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取优化建议失败: {str(e)}")


@router.post("/apply-optimization")
async def apply_optimization(
    request: ParameterOptimizationRequest,
    current_user: dict = Depends(get_current_user)
):
    """应用重排序参数优化"""
    try:
        result = reranking_optimizer.apply_optimization(
            parameter=request.parameter,
            new_value=request.value,
            reason=request.reason
        )
        
        if result["status"] == "success":
            logger.info(f"用户 {current_user.get('email', 'unknown')} 应用参数优化: {request.parameter}")
        else:
            logger.warning(f"参数优化失败: {result.get('message', '未知错误')}")
        
        return result
        
    except Exception as e:
        logger.error(f"应用参数优化失败: {e}")
        raise HTTPException(status_code=500, detail=f"应用参数优化失败: {str(e)}")


@router.post("/auto-optimize")
async def auto_optimize(
    query_complexity: str = Query(default="medium", description="查询复杂度"),
    current_user: dict = Depends(get_current_user)
):
    """自动优化重排序参数"""
    try:
        if query_complexity not in ["simple", "medium", "complex"]:
            raise HTTPException(status_code=400, detail="查询复杂度必须是 simple, medium 或 complex")
        
        result = reranking_optimizer.auto_optimize(query_complexity=query_complexity)
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 执行自动优化")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"自动优化失败: {e}")
        raise HTTPException(status_code=500, detail=f"自动优化失败: {str(e)}")


@router.get("/config")
async def get_current_config(current_user: dict = Depends(get_current_user)):
    """获取当前重排序配置"""
    try:
        return {
            "current_config": reranking_optimizer.current_config.__dict__,
            "param_ranges": reranking_optimizer.param_ranges
        }
    except Exception as e:
        logger.error(f"获取当前配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取当前配置失败: {str(e)}")


@router.get("/optimal-config")
async def get_optimal_config(
    query_complexity: str = Query(default="medium", description="查询复杂度"),
    current_user: dict = Depends(get_current_user)
):
    """获取最优重排序配置"""
    try:
        if query_complexity not in ["simple", "medium", "complex"]:
            raise HTTPException(status_code=400, detail="查询复杂度必须是 simple, medium 或 complex")
        
        optimal_config = reranking_optimizer.get_optimal_config(query_complexity)
        
        return {
            "optimal_config": optimal_config.__dict__,
            "query_complexity": query_complexity,
            "current_config": reranking_optimizer.current_config.__dict__
        }
    except Exception as e:
        logger.error(f"获取最优配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取最优配置失败: {str(e)}")


@router.get("/performance-analysis")
async def get_performance_analysis(current_user: dict = Depends(get_current_user)):
    """获取性能分析报告"""
    try:
        analysis = reranking_optimizer.analyze_performance_trends()
        
        return {
            "analysis": analysis,
            "optimization_stats": reranking_optimizer.get_stats()
        }
    except Exception as e:
        logger.error(f"获取性能分析失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取性能分析失败: {str(e)}")


@router.get("/stats")
async def get_optimization_stats(current_user: dict = Depends(get_current_user)):
    """获取重排序优化统计信息"""
    try:
        stats = reranking_optimizer.get_stats()
        return {
            "service": "reranking-optimization",
            "stats": stats
        }
    except Exception as e:
        logger.error(f"获取优化统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取优化统计失败: {str(e)}")


@router.post("/stats/reset")
async def reset_optimization_stats(current_user: dict = Depends(get_current_user)):
    """重置重排序优化统计信息"""
    try:
        reranking_optimizer.reset_stats()
        logger.info(f"用户 {current_user.get('email', 'unknown')} 重置优化统计")
        
        return {
            "message": "优化统计信息已重置",
            "service": "reranking-optimization"
        }
    except Exception as e:
        logger.error(f"重置优化统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"重置优化统计失败: {str(e)}")


@router.get("/test-optimization")
async def test_optimization(
    query_complexity: str = Query(default="medium", description="查询复杂度"),
    current_user: dict = Depends(get_current_user)
):
    """测试重排序优化功能"""
    try:
        if query_complexity not in ["simple", "medium", "complex"]:
            raise HTTPException(status_code=400, detail="查询复杂度必须是 simple, medium 或 complex")
        
        # 获取当前配置
        current_config = reranking_optimizer.current_config
        
        # 获取最优配置
        optimal_config = reranking_optimizer.get_optimal_config(query_complexity)
        
        # 获取优化建议
        suggestions = reranking_optimizer.suggest_optimization(query_complexity)
        
        # 获取性能分析
        analysis = reranking_optimizer.analyze_performance_trends()
        
        return {
            "test_results": {
                "current_config": current_config.__dict__,
                "optimal_config": optimal_config.__dict__,
                "suggestions": suggestions,
                "performance_analysis": analysis,
                "optimization_stats": reranking_optimizer.get_stats()
            },
            "query_complexity": query_complexity
        }
        
    except Exception as e:
        logger.error(f"测试重排序优化失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试重排序优化失败: {str(e)}")
