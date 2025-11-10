"""
RAG适配器 - 提供向后兼容的接口
允许现有API逐步迁移到UnifiedRAGService
"""

import logging
from typing import Dict, Any, Optional, List
from app.services.unified_rag_service import (
    unified_rag_service,
    RAGRequest,
    RAGResponse
)

logger = logging.getLogger(__name__)


class RAGAdapter:
    """RAG适配器 - 提供统一的接口适配"""
    
    @staticmethod
    async def query(
        query: str,
        top_k: int = 20,
        rerank_k: int = 5,
        use_reranking: bool = True,
        max_tokens: int = 2048,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        统一的RAG查询接口（适配器模式）
        
        返回格式兼容现有API
        """
        try:
            # 使用UnifiedRAGService
            rag_request = RAGRequest(
                query=query,
                top_k=top_k,
                rerank_k=rerank_k,
                use_reranking=use_reranking,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            rag_response = await unified_rag_service.query(rag_request)
            
            # 转换为兼容格式
            return {
                "answer": rag_response.response,
                "response": rag_response.response,
                "sources": [
                    {
                        "content": doc.get("content", ""),
                        "metadata": doc.get("metadata", {}),
                        "score": doc.get("score", 0.0)
                    }
                    for doc in rag_response.documents
                ],
                "response_time": rag_response.total_time_ms / 1000.0,
                "docs_retrieved": rag_response.documents_retrieved,
                "docs_used": rag_response.documents_used,
                "used_rag": rag_response.used_rag,
                "stages_completed": rag_response.stages_completed,
                "confidence_score": rag_response.confidence_score,
                "performance": {
                    "embedding_time_ms": rag_response.embedding_time_ms,
                    "retrieval_time_ms": rag_response.retrieval_time_ms,
                    "reranking_time_ms": rag_response.reranking_time_ms,
                    "llm_time_ms": rag_response.llm_time_ms,
                    "total_time_ms": rag_response.total_time_ms
                },
                "error": rag_response.error
            }
        except Exception as e:
            logger.error(f"RAG适配器查询失败: {e}", exc_info=True)
            return {
                "answer": "",
                "response": "",
                "sources": [],
                "response_time": 0.0,
                "docs_retrieved": 0,
                "docs_used": 0,
                "used_rag": False,
                "error": str(e)
            }
    
    @staticmethod
    async def get_stats() -> Dict[str, Any]:
        """获取统计信息"""
        try:
            return unified_rag_service.get_stats()
        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
            return {"error": str(e)}


# 全局实例
rag_adapter = RAGAdapter()

