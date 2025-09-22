"""
多级检索API端点
"""

import logging
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field

from app.services.multi_stage_retrieval import multi_stage_retrieval
from app.core.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/multi-stage-retrieval", tags=["multi-stage-retrieval"])


class MultiStageRetrievalRequest(BaseModel):
    """多级检索请求"""
    query: str = Field(..., description="查询文本")
    coarse_k: Optional[int] = Field(None, description="粗检索文档数量")
    fine_k: Optional[int] = Field(None, description="精检索文档数量")
    query_complexity: Optional[str] = Field("medium", description="查询复杂度: simple, medium, complex")


class MultiStageRetrievalResponse(BaseModel):
    """多级检索响应"""
    documents: List[Dict[str, Any]] = Field(..., description="检索到的文档")
    stats: Dict[str, Any] = Field(..., description="检索统计信息")


@router.post("/retrieve", response_model=MultiStageRetrievalResponse)
async def multi_stage_retrieve(
    request: MultiStageRetrievalRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    执行多级检索
    
    结合粗检索和精检索，提供高质量的文档检索结果
    """
    try:
        if not request.query.strip():
            raise HTTPException(status_code=400, detail="查询文本不能为空")
        
        # 执行多级检索
        documents, stats = await multi_stage_retrieval.multi_stage_retrieval(
            query=request.query,
            coarse_k=request.coarse_k,
            fine_k=request.fine_k
        )
        
        # 转换文档格式
        doc_results = []
        for doc in documents:
            doc_results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": doc.metadata.get("rerank_score", doc.metadata.get("score", 1.0))
            })
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 执行多级检索: {len(doc_results)}个文档")
        
        return MultiStageRetrievalResponse(
            documents=doc_results,
            stats=stats
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"多级检索请求失败: {e}")
        raise HTTPException(status_code=500, detail=f"多级检索失败: {str(e)}")


@router.post("/adaptive-retrieve", response_model=MultiStageRetrievalResponse)
async def adaptive_retrieve(
    request: MultiStageRetrievalRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    执行自适应检索
    
    根据查询复杂度自动调整检索策略
    """
    try:
        if not request.query.strip():
            raise HTTPException(status_code=400, detail="查询文本不能为空")
        
        # 验证查询复杂度
        if request.query_complexity not in ["simple", "medium", "complex"]:
            raise HTTPException(status_code=400, detail="查询复杂度必须是 simple, medium 或 complex")
        
        # 执行自适应检索
        documents, stats = await multi_stage_retrieval.adaptive_retrieval(
            query=request.query,
            query_complexity=request.query_complexity
        )
        
        # 转换文档格式
        doc_results = []
        for doc in documents:
            doc_results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": doc.metadata.get("rerank_score", doc.metadata.get("score", 1.0))
            })
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 执行自适应检索: {len(doc_results)}个文档, 复杂度: {request.query_complexity}")
        
        return MultiStageRetrievalResponse(
            documents=doc_results,
            stats=stats
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"自适应检索请求失败: {e}")
        raise HTTPException(status_code=500, detail=f"自适应检索失败: {str(e)}")


@router.get("/stats")
async def get_retrieval_stats(current_user: dict = Depends(get_current_user)):
    """获取多级检索统计信息"""
    try:
        stats = multi_stage_retrieval.get_stats()
        return {
            "service": "multi-stage-retrieval",
            "stats": stats
        }
    except Exception as e:
        logger.error(f"获取多级检索统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取统计失败: {str(e)}")


@router.post("/stats/reset")
async def reset_retrieval_stats(current_user: dict = Depends(get_current_user)):
    """重置多级检索统计信息"""
    try:
        multi_stage_retrieval.reset_stats()
        logger.info(f"用户 {current_user.get('email', 'unknown')} 重置多级检索统计")
        
        return {
            "message": "统计信息已重置",
            "service": "multi-stage-retrieval"
        }
    except Exception as e:
        logger.error(f"重置多级检索统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"重置统计失败: {str(e)}")


@router.get("/config")
async def get_retrieval_config(current_user: dict = Depends(get_current_user)):
    """获取多级检索配置"""
    try:
        return {
            "coarse_k": multi_stage_retrieval.coarse_k,
            "fine_k": multi_stage_retrieval.fine_k,
            "similarity_threshold": multi_stage_retrieval.similarity_threshold,
            "use_reranking": multi_stage_retrieval.use_reranking,
            "reranking_enabled": multi_stage_retrieval.use_reranking
        }
    except Exception as e:
        logger.error(f"获取多级检索配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取配置失败: {str(e)}")


@router.post("/test")
async def test_retrieval(
    query: str = Query(..., description="测试查询"),
    complexity: str = Query("medium", description="查询复杂度"),
    current_user: dict = Depends(get_current_user)
):
    """
    测试多级检索功能
    
    用于测试和调试多级检索系统
    """
    try:
        if not query.strip():
            raise HTTPException(status_code=400, detail="查询文本不能为空")
        
        # 执行测试检索
        documents, stats = await multi_stage_retrieval.adaptive_retrieval(
            query=query,
            query_complexity=complexity
        )
        
        # 构建测试结果
        test_result = {
            "query": query,
            "complexity": complexity,
            "documents_found": len(documents),
            "stats": stats,
            "sample_documents": []
        }
        
        # 添加示例文档（最多3个）
        for i, doc in enumerate(documents[:3]):
            test_result["sample_documents"].append({
                "rank": i + 1,
                "content_preview": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                "metadata": doc.metadata,
                "score": doc.metadata.get("rerank_score", doc.metadata.get("score", 1.0))
            })
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 测试多级检索: {len(documents)}个文档")
        
        return test_result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"测试多级检索失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试检索失败: {str(e)}")
