"""
RAG优化API端点
提供重排序功能相关的API接口
"""

import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from app.services.rag_optimization_service import rag_optimization_service, RAGOptimizationRequest
from app.services.multi_stage_retrieval import multi_stage_retrieval, RetrievalRequest
from app.services.reranking_optimizer import reranking_optimizer
from app.services.reranking_monitor import reranking_monitor
from app.chains.enhanced_rag_chain import enhanced_rag_chain, EnhancedRAGRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/rag-optimization", tags=["RAG Optimization"])


class RAGQueryRequest(BaseModel):
    """RAG查询请求"""
    query: str
    mode: str = "standard"  # "quick", "standard", "detailed", "enhanced"
    use_reranking: bool = True
    adaptive_strategy: bool = True
    max_tokens: int = 1024


class RetrievalQueryRequest(BaseModel):
    """检索查询请求"""
    query: str
    top_k: int = 10
    similarity_threshold: float = 0.7
    rerank_top_k: Optional[int] = None
    use_reranking: bool = True


class OptimizationTestRequest(BaseModel):
    """优化测试请求"""
    test_queries: List[str]
    current_config: Optional[Dict[str, Any]] = None


@router.get("/health")
async def health_check():
    """健康检查"""
    try:
        health_status = await rag_optimization_service.get_health_status()
        return {
            "status": "healthy",
            "service": "RAG Optimization Service",
            "details": health_status
        }
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"服务不可用: {str(e)}"
        )


@router.post("/query")
async def optimize_query(request: RAGQueryRequest):
    """
    优化查询处理
    
    支持多种模式：
    - quick: 快速响应，不使用重排序
    - standard: 标准响应，使用重排序
    - detailed: 详细响应，使用重排序
    - enhanced: 增强响应，使用最优配置
    """
    try:
        optimization_request = RAGOptimizationRequest(
            query=request.query,
            mode=request.mode,
            use_reranking=request.use_reranking,
            adaptive_strategy=request.adaptive_strategy,
            max_tokens=request.max_tokens
        )
        
        result = await rag_optimization_service.optimize_query(optimization_request)
        
        return {
            "query": result.query,
            "response": result.response,
            "mode": result.mode,
            "used_rag": result.used_rag,
            "reranking_used": result.reranking_used,
            "adaptive_strategy_used": result.adaptive_strategy_used,
            "confidence_score": result.confidence_score,
            "performance_metrics": result.performance_metrics,
            "optimization_suggestions": result.optimization_suggestions
        }
        
    except Exception as e:
        logger.error(f"查询优化失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询优化失败: {str(e)}"
        )


@router.post("/retrieval")
async def multi_stage_retrieval_query(request: RetrievalQueryRequest):
    """
    多级检索查询
    
    实现粗检索（向量相似度搜索）和精检索（重排序模型优化）
    """
    try:
        retrieval_request = RetrievalRequest(
            query=request.query,
            top_k=request.top_k,
            similarity_threshold=request.similarity_threshold,
            rerank_top_k=request.rerank_top_k,
            use_reranking=request.use_reranking
        )
        
        result = await multi_stage_retrieval.combined_retrieval(retrieval_request)
        
        return {
            "query": result.query,
            "documents": result.documents,
            "scores": result.scores,
            "indices": result.indices,
            "retrieval_stage": result.retrieval_stage,
            "processing_time_ms": result.processing_time_ms,
            "reranking_used": result.reranking_used,
            "reranking_time_ms": result.reranking_time_ms
        }
        
    except Exception as e:
        logger.error(f"多级检索失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"多级检索失败: {str(e)}"
        )


@router.post("/adaptive-retrieval")
async def adaptive_retrieval_query(
    query: str,
    top_k: int = 10,
    query_complexity: Optional[str] = None
):
    """
    自适应检索查询
    
    根据查询复杂度自动调整检索策略
    """
    try:
        result = await multi_stage_retrieval.adaptive_retrieval(
            query=query,
            top_k=top_k,
            query_complexity=query_complexity
        )
        
        return {
            "query": result.query,
            "documents": result.documents,
            "scores": result.scores,
            "indices": result.indices,
            "retrieval_stage": result.retrieval_stage,
            "processing_time_ms": result.processing_time_ms,
            "reranking_used": result.reranking_used,
            "reranking_time_ms": result.reranking_time_ms
        }
        
    except Exception as e:
        logger.error(f"自适应检索失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"自适应检索失败: {str(e)}"
        )


@router.post("/optimize-parameters")
async def optimize_parameters(request: OptimizationTestRequest):
    """
    优化参数
    
    基于测试查询优化重排序参数
    """
    try:
        result = await rag_optimization_service.optimize_parameters(request.test_queries)
        
        return {
            "best_config": result["best_config"],
            "performance_improvement": result["performance_improvement"],
            "recommendations": result["recommendations"]
        }
        
    except Exception as e:
        logger.error(f"参数优化失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"参数优化失败: {str(e)}"
        )


@router.get("/recommendations")
async def get_optimization_recommendations():
    """获取优化建议"""
    try:
        recommendations = await rag_optimization_service.get_optimization_recommendations()
        return recommendations
        
    except Exception as e:
        logger.error(f"获取优化建议失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取优化建议失败: {str(e)}"
        )


@router.get("/stats")
async def get_performance_stats():
    """获取性能统计"""
    try:
        return {
            "rag_optimization_stats": rag_optimization_service.get_stats(),
            "multi_stage_retrieval_stats": multi_stage_retrieval.get_stats(),
            "reranking_optimizer_trends": reranking_optimizer.analyze_performance_trends(),
            "reranking_monitor_dashboard": reranking_monitor.get_monitoring_dashboard_data(),
            "enhanced_rag_chain_stats": enhanced_rag_chain.get_stats()
        }
        
    except Exception as e:
        logger.error(f"获取性能统计失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取性能统计失败: {str(e)}"
        )


@router.get("/monitoring/dashboard")
async def get_monitoring_dashboard():
    """获取监控仪表盘数据"""
    try:
        dashboard_data = reranking_monitor.get_monitoring_dashboard_data()
        return dashboard_data
        
    except Exception as e:
        logger.error(f"获取监控仪表盘失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取监控仪表盘失败: {str(e)}"
        )


@router.get("/monitoring/alerts")
async def get_active_alerts():
    """获取活跃告警"""
    try:
        alerts = reranking_monitor.get_active_alerts()
        return {
            "active_alerts": [alert.dict() for alert in alerts],
            "alert_summary": reranking_monitor.get_alert_summary()
        }
        
    except Exception as e:
        logger.error(f"获取活跃告警失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取活跃告警失败: {str(e)}"
        )


@router.post("/monitoring/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, acknowledged_by: str = "system"):
    """确认告警"""
    try:
        success = await reranking_monitor.acknowledge_alert(alert_id, acknowledged_by)
        if success:
            return {"message": f"告警 {alert_id} 已确认"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"告警 {alert_id} 不存在或已处理"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"确认告警失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"确认告警失败: {str(e)}"
        )


@router.post("/monitoring/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str):
    """解决告警"""
    try:
        success = await reranking_monitor.resolve_alert(alert_id)
        if success:
            return {"message": f"告警 {alert_id} 已解决"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"告警 {alert_id} 不存在或已处理"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"解决告警失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"解决告警失败: {str(e)}"
        )


@router.post("/enhanced-rag")
async def enhanced_rag_query(request: RAGQueryRequest):
    """
    增强RAG查询
    
    使用增强RAG链进行查询处理
    """
    try:
        enhanced_request = EnhancedRAGRequest(
            query=request.query,
            use_reranking=request.use_reranking,
            top_k=10,
            rerank_top_k=5,
            similarity_threshold=0.7,
            response_type=request.mode,
            max_tokens=request.max_tokens
        )
        
        result = await enhanced_rag_chain.ainvoke(enhanced_request)
        
        return {
            "query": result.query,
            "response": result.response,
            "used_rag": result.used_rag,
            "documents_retrieved": result.documents_retrieved,
            "documents_reranked": result.documents_reranked,
            "retrieval_time_ms": result.retrieval_time_ms,
            "reranking_time_ms": result.reranking_time_ms,
            "llm_time_ms": result.llm_time_ms,
            "total_time_ms": result.total_time_ms,
            "retrieval_stage": result.retrieval_stage,
            "reranking_used": result.reranking_used,
            "confidence_score": result.confidence_score
        }
        
    except Exception as e:
        logger.error(f"增强RAG查询失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"增强RAG查询失败: {str(e)}"
        )


@router.get("/config")
async def get_current_config():
    """获取当前配置"""
    try:
        return {
            "default_config": reranking_optimizer.default_config.dict(),
            "param_ranges": reranking_optimizer.param_ranges,
            "performance_weights": reranking_optimizer.performance_weights,
            "monitoring_config": reranking_monitor.monitoring_config,
            "alert_rules": reranking_monitor.alert_rules
        }
        
    except Exception as e:
        logger.error(f"获取配置失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取配置失败: {str(e)}"
        )