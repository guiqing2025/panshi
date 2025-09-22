"""
重排序API端点
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field

from app.services.reranking_service import reranking_service, RerankRequest, RerankResponse
from app.core.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reranking", tags=["reranking"])


class RerankDocumentsRequest(BaseModel):
    """重排序文档请求"""
    query: str = Field(..., description="查询文本")
    documents: List[str] = Field(..., description="文档列表")
    top_k: Optional[int] = Field(None, description="返回的文档数量")
    normalize_scores: bool = Field(True, description="是否标准化分数")


class BatchRerankRequest(BaseModel):
    """批量重排序请求"""
    queries: List[str] = Field(..., description="查询列表")
    documents_list: List[List[str]] = Field(..., description="文档列表的列表")
    top_k: Optional[int] = Field(None, description="返回的文档数量")
    normalize_scores: bool = Field(True, description="是否标准化分数")


@router.get("/health")
async def health_check():
    """重排序服务健康检查"""
    try:
        health_status = await reranking_service.health_check()
        return {
            "status": "healthy",
            "service": "reranking",
            "details": health_status
        }
    except Exception as e:
        logger.error(f"重排序服务健康检查失败: {e}")
        raise HTTPException(status_code=503, detail=f"重排序服务不可用: {str(e)}")


@router.post("/rerank", response_model=RerankResponse)
async def rerank_documents(
    request: RerankDocumentsRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    重排序文档
    
    根据查询文本对文档列表进行重排序，返回最相关的文档
    """
    try:
        if not request.documents:
            raise HTTPException(status_code=400, detail="文档列表不能为空")
        
        if not request.query.strip():
            raise HTTPException(status_code=400, detail="查询文本不能为空")
        
        result = await reranking_service.rerank_documents(
            query=request.query,
            documents=request.documents,
            top_k=request.top_k,
            normalize_scores=request.normalize_scores
        )
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 执行重排序: {len(request.documents)}个文档")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"重排序请求失败: {e}")
        raise HTTPException(status_code=500, detail=f"重排序失败: {str(e)}")


@router.post("/batch-rerank")
async def batch_rerank_documents(
    request: BatchRerankRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    批量重排序文档
    
    对多个查询和文档列表进行批量重排序
    """
    try:
        if len(request.queries) != len(request.documents_list):
            raise HTTPException(status_code=400, detail="查询数量和文档列表数量不匹配")
        
        if not request.queries:
            raise HTTPException(status_code=400, detail="查询列表不能为空")
        
        results = await reranking_service.batch_rerank(
            queries=request.queries,
            documents_list=request.documents_list,
            top_k=request.top_k,
            normalize_scores=request.normalize_scores
        )
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 执行批量重排序: {len(request.queries)}个查询")
        
        return {
            "results": results,
            "total_queries": len(request.queries),
            "success_count": len([r for r in results if r.reranked_documents])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量重排序请求失败: {e}")
        raise HTTPException(status_code=500, detail=f"批量重排序失败: {str(e)}")


@router.get("/stats")
async def get_reranking_stats(current_user: dict = Depends(get_current_user)):
    """获取重排序服务统计信息"""
    try:
        stats = reranking_service.get_stats()
        return {
            "service": "reranking",
            "stats": stats
        }
    except Exception as e:
        logger.error(f"获取重排序统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取统计失败: {str(e)}")


@router.post("/stats/reset")
async def reset_reranking_stats(
    current_user: dict = Depends(get_current_user),
    background_tasks: BackgroundTasks = None
):
    """重置重排序服务统计信息"""
    try:
        reranking_service.reset_stats()
        logger.info(f"用户 {current_user.get('email', 'unknown')} 重置重排序统计")
        
        return {
            "message": "统计信息已重置",
            "service": "reranking"
        }
    except Exception as e:
        logger.error(f"重置重排序统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"重置统计失败: {str(e)}")


@router.get("/models")
async def get_available_models():
    """获取可用的重排序模型"""
    try:
        health_status = await reranking_service.health_check()
        return {
            "models": health_status.get("models", []),
            "current_model": reranking_service.model_name,
            "status": health_status.get("status", "unknown")
        }
    except Exception as e:
        logger.error(f"获取重排序模型失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取模型失败: {str(e)}")
