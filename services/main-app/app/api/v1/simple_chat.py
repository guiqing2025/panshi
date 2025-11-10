"""
简化的聊天API - 专注于文档库问答
"""

import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from app.core.security import get_current_active_user
from app.services.simple_rag_service import simple_rag_service
<<<<<<< HEAD
=======
from app.services.rag_adapter import rag_adapter
>>>>>>> archive

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/simple-chat", tags=["Simple Chat"])


class SimpleChatRequest(BaseModel):
    """简化的聊天请求"""
    question: str
    use_knowledge_base: bool = True


class SimpleChatResponse(BaseModel):
    """简化的聊天响应"""
    answer: str
    sources: list
    response_time: float
    docs_retrieved: int
    error: Optional[str] = None


@router.post("/ask", response_model=SimpleChatResponse)
async def ask_question(
    request: SimpleChatRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    简单的文档库问答接口
    """
    try:
        if not request.question.strip():
            raise HTTPException(
                status_code=400,
                detail="问题不能为空"
            )
        
<<<<<<< HEAD
        # 使用简化的RAG服务
        result = await simple_rag_service.ask_question(request.question)
        
        return SimpleChatResponse(
            answer=result.get("answer", "抱歉，无法回答您的问题。"),
            sources=result.get("sources", []),
            response_time=result.get("response_time", 0.0),
            docs_retrieved=result.get("docs_retrieved", 0),
            error=result.get("error")
        )
=======
        # 优先使用UnifiedRAGService（新架构）
        try:
            result = await rag_adapter.query(
                query=request.question,
                top_k=20,
                rerank_k=5,
                use_reranking=True
            )
            
            return SimpleChatResponse(
                answer=result.get("answer", "抱歉，无法回答您的问题。"),
                sources=result.get("sources", []),
                response_time=result.get("response_time", 0.0),
                docs_retrieved=result.get("docs_retrieved", 0),
                error=result.get("error")
            )
        except Exception as e:
            logger.warning(f"UnifiedRAGService失败，回退到SimpleRAGService: {e}")
            # 回退到旧的SimpleRAGService
            result = await simple_rag_service.ask_question(request.question)
            
            return SimpleChatResponse(
                answer=result.get("answer", "抱歉，无法回答您的问题。"),
                sources=result.get("sources", []),
                response_time=result.get("response_time", 0.0),
                docs_retrieved=result.get("docs_retrieved", 0),
                error=result.get("error")
            )
>>>>>>> archive
        
    except Exception as e:
        logger.error(f"简单聊天API错误: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"处理问题时出现错误: {str(e)}"
        )


@router.get("/knowledge-base/stats")
async def get_knowledge_base_stats(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取文档库统计信息
    """
    try:
        stats = await simple_rag_service.get_knowledge_base_stats()
        return stats
        
    except Exception as e:
        logger.error(f"获取文档库统计失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取文档库统计失败: {str(e)}"
        )


@router.post("/search")
async def search_documents(
    request: SimpleChatRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    搜索相关文档
    """
    try:
        if not request.question.strip():
            raise HTTPException(
                status_code=400,
                detail="搜索查询不能为空"
            )
        
        results = await simple_rag_service.search_documents(request.question, k=5)
        
        return {
            "query": request.question,
            "results": results,
            "total_found": len(results)
        }
        
    except Exception as e:
        logger.error(f"文档搜索失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"文档搜索失败: {str(e)}"
        )
