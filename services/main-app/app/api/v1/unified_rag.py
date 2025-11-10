"""
统一RAG API端点
提供基于三个本地模型服务的统一RAG查询接口
"""

import logging
from typing import Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field
from fastapi.responses import StreamingResponse

from app.services.unified_rag_service import (
    unified_rag_service,
    RAGRequest,
    RAGResponse
)
from app.core.auth import get_current_active_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/rag", tags=["Unified RAG"])


class UnifiedRAGQueryRequest(BaseModel):
    """统一RAG查询请求"""
    query: str = Field(..., description="用户查询", min_length=1, max_length=2000)
    top_k: int = Field(20, description="Embedding检索的文档数量", ge=1, le=50)
    rerank_k: int = Field(5, description="Reranking后保留的文档数量", ge=1, le=20)
    similarity_threshold: float = Field(0.7, description="向量相似度阈值", ge=0.0, le=1.0)
    use_reranking: bool = Field(True, description="是否使用Reranking")
    max_tokens: int = Field(2048, description="LLM最大生成token数", ge=100, le=8192)
    temperature: float = Field(0.7, description="LLM温度参数", ge=0.0, le=2.0)


class UnifiedRAGQueryResponse(BaseModel):
    """统一RAG查询响应"""
    query: str
    response: str
    documents: list = Field(default_factory=list)
    used_rag: bool
    stages_completed: list = Field(default_factory=list)
    
    # 性能指标
    embedding_time_ms: float
    retrieval_time_ms: float
    reranking_time_ms: float
    llm_time_ms: float
    total_time_ms: float
    
    # 元数据
    documents_retrieved: int
    documents_reranked: int
    documents_used: int
    confidence_score: float
    
    # 错误信息
    error: Optional[str] = None


@router.get("/health")
async def health_check():
    """健康检查"""
    try:
        stats = unified_rag_service.get_stats()
        return {
            "status": "healthy" if stats.get("initialized", False) else "unhealthy",
            "initialized": stats.get("initialized", False),
            "stats": {
                "total_queries": stats.get("total_queries", 0),
                "successful_queries": stats.get("successful_queries", 0),
                "failed_queries": stats.get("failed_queries", 0),
                "avg_response_time_ms": stats.get("avg_response_time", 0.0)
            }
        }
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"服务不可用: {str(e)}"
        )


@router.post("/query", response_model=UnifiedRAGQueryResponse)
async def query(
    request: UnifiedRAGQueryRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    统一RAG查询接口
    
    流程：
    1. Embedding阶段：向量检索 → Top-K文档
    2. Reranking阶段：重排序 → Top-N文档
    3. LLM阶段：生成答案
    """
    try:
        logger.info(f"收到RAG查询: {request.query[:100]}... (用户: {current_user.get('username', 'unknown')})")
        
        # 构建RAG请求
        rag_request = RAGRequest(
            query=request.query,
            top_k=request.top_k,
            rerank_k=request.rerank_k,
            similarity_threshold=request.similarity_threshold,
            use_reranking=request.use_reranking,
            max_tokens=request.max_tokens,
            temperature=request.temperature
        )
        
        # 执行RAG查询
        rag_response = await unified_rag_service.query(rag_request)
        
        # 转换为响应模型
        return UnifiedRAGQueryResponse(
            query=rag_response.query,
            response=rag_response.response,
            documents=rag_response.documents,
            used_rag=rag_response.used_rag,
            stages_completed=rag_response.stages_completed,
            embedding_time_ms=rag_response.embedding_time_ms,
            retrieval_time_ms=rag_response.retrieval_time_ms,
            reranking_time_ms=rag_response.reranking_time_ms,
            llm_time_ms=rag_response.llm_time_ms,
            total_time_ms=rag_response.total_time_ms,
            documents_retrieved=rag_response.documents_retrieved,
            documents_reranked=rag_response.documents_reranked,
            documents_used=rag_response.documents_used,
            confidence_score=rag_response.confidence_score,
            error=rag_response.error
        )
        
    except Exception as e:
        logger.error(f"RAG查询失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"RAG查询失败: {str(e)}"
        )


@router.get("/stats")
async def get_stats(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取RAG服务统计信息"""
    try:
        stats = unified_rag_service.get_stats()
        return {
            "stats": stats,
            "timestamp": str(datetime.now())
        }
    except Exception as e:
        logger.error(f"获取统计信息失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计信息失败: {str(e)}"
        )


@router.get("/config")
async def get_config(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取RAG配置"""
    try:
        config = unified_rag_service.config.to_dict()
        return {
            "config": config,
            "timestamp": str(datetime.now())
        }
    except Exception as e:
        logger.error(f"获取配置失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取配置失败: {str(e)}"
        )


@router.get("/monitoring/performance")
async def get_performance(
    hours: int = 24,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取性能监控数据"""
    try:
        from app.services.rag_monitoring import rag_monitoring
        
        return {
            "performance_summary": rag_monitoring.get_performance_summary(hours=hours),
            "stage_performance": rag_monitoring.get_stage_performance(),
            "health_status": rag_monitoring.get_health_status(),
            "timestamp": str(datetime.now())
        }
    except Exception as e:
        logger.error(f"获取性能数据失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取性能数据失败: {str(e)}"
        )


@router.get("/monitoring/errors")
async def get_errors(
    hours: int = 24,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取错误摘要"""
    try:
        from app.services.rag_monitoring import rag_monitoring
        
        return rag_monitoring.get_error_summary(hours=hours)
    except Exception as e:
        logger.error(f"获取错误摘要失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取错误摘要失败: {str(e)}"
        )

