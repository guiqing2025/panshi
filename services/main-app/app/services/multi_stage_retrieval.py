"""
多级检索策略实现
实现粗检索（向量相似度搜索）和精检索（重排序模型优化）
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel
from app.core.config import settings
from app.services.vector_store import vector_store_service
from app.services.reranking_service import reranking_service

logger = logging.getLogger(__name__)


class RetrievalRequest(BaseModel):
    """检索请求模型"""
    query: str
    top_k: int = 10
    similarity_threshold: float = 0.7
    rerank_top_k: Optional[int] = None
    use_reranking: bool = True


class RetrievalResponse(BaseModel):
    """检索响应模型"""
    query: str
    documents: List[str]
    scores: List[float]
    indices: List[int]
    retrieval_stage: str  # "coarse", "fine", "combined"
    processing_time_ms: float
    reranking_used: bool = False
    reranking_time_ms: float = 0.0


class MultiStageRetrieval:
    """多级检索策略实现"""
    
    def __init__(self):
        self.vector_store = vector_store_service
        self.reranking_service = reranking_service
        
        # 性能统计
        self.stats = {
            "total_requests": 0,
            "coarse_retrieval_requests": 0,
            "fine_retrieval_requests": 0,
            "combined_retrieval_requests": 0,
            "total_time": 0.0,
            "avg_response_time": 0.0
        }
    
    async def coarse_retrieval(
        self,
        query: str,
        top_k: int = 20,
        similarity_threshold: float = 0.7
    ) -> Tuple[List[str], List[float], List[int]]:
        """
        粗检索：使用向量相似度搜索
        
        Args:
            query: 查询文本
            top_k: 返回的文档数量
            similarity_threshold: 相似度阈值
            
        Returns:
            Tuple[文档列表, 分数列表, 索引列表]
        """
        try:
            # 使用向量存储服务进行相似度搜索
            results = await self.vector_store.search(
                query=query,
                k=top_k,
                filter=None
            )
            
            documents = []
            scores = []
            indices = []
            
            for i, result in enumerate(results):
                if isinstance(result, dict):
                    content = result.get('content', result.get('text', ''))
                    score = result.get('score', 1.0 - (i * 0.1))  # 使用实际分数或递减分数
                else:
                    content = str(result)
                    score = 1.0 - (i * 0.1)  # 简单的递减分数
                
                if score >= similarity_threshold:
                    documents.append(content)
                    scores.append(score)
                    indices.append(i)
            
            logger.info(f"粗检索完成: 查询='{query[:50]}...', 返回{len(documents)}个文档")
            return documents, scores, indices
            
        except Exception as e:
            logger.error(f"粗检索失败: {e}")
            return [], [], []
    
    async def fine_retrieval(
        self,
        query: str,
        documents: List[str],
        top_k: Optional[int] = None
    ) -> Tuple[List[str], List[float], List[int]]:
        """
        精检索：使用重排序模型优化
        
        Args:
            query: 查询文本
            documents: 候选文档列表
            top_k: 返回的文档数量
            
        Returns:
            Tuple[重排序后的文档列表, 分数列表, 索引列表]
        """
        try:
            if not documents:
                return [], [], []
            
            # 使用重排序服务
            rerank_result = await self.reranking_service.rerank_documents(
                query=query,
                documents=documents,
                top_k=top_k,
                normalize_scores=True
            )
            
            logger.info(f"精检索完成: 查询='{query[:50]}...', {len(documents)}个文档 -> {len(rerank_result.reranked_documents)}个结果")
            return (
                rerank_result.reranked_documents,
                rerank_result.scores,
                rerank_result.indices
            )
            
        except Exception as e:
            logger.error(f"精检索失败: {e}")
            # 返回原始文档作为fallback
            return documents[:top_k] if top_k else documents, [1.0] * len(documents), list(range(len(documents)))
    
    async def combined_retrieval(
        self,
        request: RetrievalRequest
    ) -> RetrievalResponse:
        """
        组合检索：粗检索 + 精检索
        
        Args:
            request: 检索请求
            
        Returns:
            RetrievalResponse: 检索结果
        """
        start_time = asyncio.get_event_loop().time()
        self.stats["total_requests"] += 1
        self.stats["combined_retrieval_requests"] += 1
        
        try:
            # 第一阶段：粗检索
            coarse_docs, coarse_scores, coarse_indices = await self.coarse_retrieval(
                query=request.query,
                top_k=request.top_k * 2,  # 检索更多候选文档
                similarity_threshold=request.similarity_threshold
            )
            
            if not coarse_docs:
                return RetrievalResponse(
                    query=request.query,
                    documents=[],
                    scores=[],
                    indices=[],
                    retrieval_stage="combined",
                    processing_time_ms=0.0,
                    reranking_used=False
                )
            
            # 第二阶段：精检索（如果启用）
            if request.use_reranking and len(coarse_docs) > 1:
                rerank_start_time = asyncio.get_event_loop().time()
                
                fine_docs, fine_scores, fine_indices = await self.fine_retrieval(
                    query=request.query,
                    documents=coarse_docs,
                    top_k=request.rerank_top_k or request.top_k
                )
                
                rerank_time = (asyncio.get_event_loop().time() - rerank_start_time) * 1000
                
                processing_time = (asyncio.get_event_loop().time() - start_time) * 1000
                
                # 更新统计
                self.stats["total_time"] += processing_time
                self.stats["avg_response_time"] = (
                    self.stats["total_time"] / self.stats["total_requests"]
                )
                
                return RetrievalResponse(
                    query=request.query,
                    documents=fine_docs,
                    scores=fine_scores,
                    indices=fine_indices,
                    retrieval_stage="combined",
                    processing_time_ms=processing_time,
                    reranking_used=True,
                    reranking_time_ms=rerank_time
                )
            else:
                # 只使用粗检索结果
                processing_time = (asyncio.get_event_loop().time() - start_time) * 1000
                
                # 更新统计
                self.stats["total_time"] += processing_time
                self.stats["avg_response_time"] = (
                    self.stats["total_time"] / self.stats["total_requests"]
                )
                
                return RetrievalResponse(
                    query=request.query,
                    documents=coarse_docs[:request.top_k],
                    scores=coarse_scores[:request.top_k],
                    indices=coarse_indices[:request.top_k],
                    retrieval_stage="coarse",
                    processing_time_ms=processing_time,
                    reranking_used=False
                )
                
        except Exception as e:
            logger.error(f"组合检索失败: {e}")
            processing_time = (asyncio.get_event_loop().time() - start_time) * 1000
            
            return RetrievalResponse(
                query=request.query,
                documents=[],
                scores=[],
                indices=[],
                retrieval_stage="combined",
                processing_time_ms=processing_time,
                reranking_used=False
            )
    
    async def adaptive_retrieval(
        self,
        query: str,
        top_k: int = 10,
        query_complexity: Optional[str] = None
    ) -> RetrievalResponse:
        """
        自适应检索：根据查询复杂度调整检索策略
        
        Args:
            query: 查询文本
            top_k: 返回的文档数量
            query_complexity: 查询复杂度 ("simple", "medium", "complex")
            
        Returns:
            RetrievalResponse: 检索结果
        """
        # 自动检测查询复杂度
        if query_complexity is None:
            query_complexity = self._detect_query_complexity(query)
        
        # 根据复杂度调整参数
        if query_complexity == "simple":
            # 简单查询：只使用粗检索
            request = RetrievalRequest(
                query=query,
                top_k=top_k,
                similarity_threshold=0.8,
                use_reranking=False
            )
        elif query_complexity == "medium":
            # 中等查询：使用组合检索，较少候选文档
            request = RetrievalRequest(
                query=query,
                top_k=top_k,
                similarity_threshold=0.7,
                rerank_top_k=top_k,
                use_reranking=True
            )
        else:  # complex
            # 复杂查询：使用组合检索，更多候选文档
            request = RetrievalRequest(
                query=query,
                top_k=top_k,
                similarity_threshold=0.6,
                rerank_top_k=top_k,
                use_reranking=True
            )
        
        return await self.combined_retrieval(request)
    
    def _detect_query_complexity(self, query: str) -> str:
        """
        检测查询复杂度
        
        Args:
            query: 查询文本
            
        Returns:
            str: 查询复杂度 ("simple", "medium", "complex")
        """
        query_lower = query.lower()
        
        # 简单查询指标
        simple_indicators = ["什么是", "如何", "怎么", "为什么", "哪个"]
        complex_indicators = ["分析", "比较", "对比", "评估", "总结", "详细", "全面"]
        
        # 检查查询长度
        if len(query) < 20:
            return "simple"
        elif len(query) > 100:
            return "complex"
        
        # 检查关键词
        if any(indicator in query_lower for indicator in complex_indicators):
            return "complex"
        elif any(indicator in query_lower for indicator in simple_indicators):
            return "simple"
        else:
            return "medium"
    
    def get_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        return {
            **self.stats,
            "success_rate": (
                (self.stats["total_requests"] - self.stats.get("failed_requests", 0)) / 
                max(1, self.stats["total_requests"])
            ) * 100
        }
    
    def reset_stats(self):
        """重置统计"""
        self.stats = {
            "total_requests": 0,
            "coarse_retrieval_requests": 0,
            "fine_retrieval_requests": 0,
            "combined_retrieval_requests": 0,
            "total_time": 0.0,
            "avg_response_time": 0.0
        }


# 全局多级检索实例
multi_stage_retrieval = MultiStageRetrieval()