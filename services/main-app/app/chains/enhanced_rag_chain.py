"""
增强RAG链 - 集成重排序功能
实现多级检索和重排序优化的RAG链
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel
from app.core.config import settings
from app.services.vector_store import vector_store_service
from app.services.reranking_service import reranking_service
from app.services.multi_stage_retrieval import multi_stage_retrieval
from app.services.llm_service_enhanced import unified_llm_service

logger = logging.getLogger(__name__)


class EnhancedRAGRequest(BaseModel):
    """增强RAG请求模型"""
    query: str
    use_reranking: bool = True
    top_k: int = 10
    rerank_top_k: int = 5
    similarity_threshold: float = 0.7
    response_type: str = "standard"  # "quick", "standard", "detailed"
    max_tokens: int = 1024


class EnhancedRAGResponse(BaseModel):
    """增强RAG响应模型"""
    query: str
    response: str
    used_rag: bool
    documents_retrieved: int
    documents_reranked: int
    retrieval_time_ms: float
    reranking_time_ms: float
    llm_time_ms: float
    total_time_ms: float
    retrieval_stage: str
    reranking_used: bool
    confidence_score: float


class EnhancedRAGChain:
    """增强RAG链 - 集成重排序功能"""
    
    def __init__(self):
        self.vector_store = vector_store_service
        self.reranking_service = reranking_service
        self.multi_stage_retrieval = multi_stage_retrieval
        self.llm_service = unified_llm_service
        
        # 性能统计
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "total_retrieval_time": 0.0,
            "total_reranking_time": 0.0,
            "total_llm_time": 0.0,
            "avg_response_time": 0.0
        }
    
    async def ainvoke(self, request: EnhancedRAGRequest) -> EnhancedRAGResponse:
        """
        异步调用增强RAG链
        
        Args:
            request: RAG请求
            
        Returns:
            EnhancedRAGResponse: RAG响应
        """
        start_time = asyncio.get_event_loop().time()
        self.stats["total_requests"] += 1
        
        try:
            # 第一阶段：多级检索
            retrieval_start_time = asyncio.get_event_loop().time()
            
            retrieval_result = await self.multi_stage_retrieval.combined_retrieval(
                request={
                    "query": request.query,
                    "top_k": request.top_k,
                    "similarity_threshold": request.similarity_threshold,
                    "rerank_top_k": request.rerank_top_k,
                    "use_reranking": request.use_reranking
                }
            )
            
            retrieval_time = (asyncio.get_event_loop().time() - retrieval_start_time) * 1000
            
            if not retrieval_result.documents:
                # 没有检索到文档，直接使用LLM
                llm_start_time = asyncio.get_event_loop().time()
                
                response = await self.llm_service.generate(
                    prompt=request.query,
                    max_tokens=request.max_tokens,
                    temperature=0.7
                )
                
                llm_time = (asyncio.get_event_loop().time() - llm_start_time) * 1000
                total_time = (asyncio.get_event_loop().time() - start_time) * 1000
                
                return EnhancedRAGResponse(
                    query=request.query,
                    response=response,
                    used_rag=False,
                    documents_retrieved=0,
                    documents_reranked=0,
                    retrieval_time_ms=retrieval_time,
                    reranking_time_ms=0.0,
                    llm_time_ms=llm_time,
                    total_time_ms=total_time,
                    retrieval_stage="none",
                    reranking_used=False,
                    confidence_score=0.5
                )
            
            # 第二阶段：构建上下文
            context = self._build_context(retrieval_result.documents, request.response_type)
            
            # 第三阶段：LLM生成
            llm_start_time = asyncio.get_event_loop().time()
            
            prompt = self._build_prompt(request.query, context, request.response_type)
            
            response = await self.llm_service.generate(
                prompt=prompt,
                max_tokens=request.max_tokens,
                temperature=0.7
            )
            
            llm_time = (asyncio.get_event_loop().time() - llm_start_time) * 1000
            total_time = (asyncio.get_event_loop().time() - start_time) * 1000
            
            # 计算置信度分数
            confidence_score = self._calculate_confidence_score(
                retrieval_result.scores,
                retrieval_result.reranking_used
            )
            
            # 更新统计
            self.stats["successful_requests"] += 1
            self.stats["total_retrieval_time"] += retrieval_time
            self.stats["total_reranking_time"] += retrieval_result.reranking_time_ms
            self.stats["total_llm_time"] += llm_time
            self.stats["avg_response_time"] = (
                (self.stats["total_retrieval_time"] + 
                 self.stats["total_reranking_time"] + 
                 self.stats["total_llm_time"]) / 
                self.stats["successful_requests"]
            )
            
            logger.info(f"增强RAG链完成: 查询='{request.query[:50]}...', 检索{len(retrieval_result.documents)}个文档, 总时间{total_time:.2f}ms")
            
            return EnhancedRAGResponse(
                query=request.query,
                response=response,
                used_rag=True,
                documents_retrieved=len(retrieval_result.documents),
                documents_reranked=len(retrieval_result.documents) if retrieval_result.reranking_used else 0,
                retrieval_time_ms=retrieval_time,
                reranking_time_ms=retrieval_result.reranking_time_ms,
                llm_time_ms=llm_time,
                total_time_ms=total_time,
                retrieval_stage=retrieval_result.retrieval_stage,
                reranking_used=retrieval_result.reranking_used,
                confidence_score=confidence_score
            )
            
        except Exception as e:
            logger.error(f"增强RAG链失败: {e}")
            self.stats["failed_requests"] += 1
            
            # 返回fallback响应
            total_time = (asyncio.get_event_loop().time() - start_time) * 1000
            
            return EnhancedRAGResponse(
                query=request.query,
                response=f"抱歉，处理您的请求时出现错误：{str(e)}",
                used_rag=False,
                documents_retrieved=0,
                documents_reranked=0,
                retrieval_time_ms=0.0,
                reranking_time_ms=0.0,
                llm_time_ms=0.0,
                total_time_ms=total_time,
                retrieval_stage="error",
                reranking_used=False,
                confidence_score=0.0
            )
    
    def _build_context(self, documents: List[str], response_type: str) -> str:
        """
        构建上下文
        
        Args:
            documents: 检索到的文档列表
            response_type: 响应类型
            
        Returns:
            str: 构建的上下文
        """
        if not documents:
            return ""
        
        # 根据响应类型调整上下文长度
        if response_type == "quick":
            max_docs = 3
            max_length = 500
        elif response_type == "detailed":
            max_docs = 10
            max_length = 2000
        else:  # standard
            max_docs = 5
            max_length = 1000
        
        # 选择文档并截断长度
        selected_docs = documents[:max_docs]
        context_parts = []
        
        for i, doc in enumerate(selected_docs):
            if len(doc) > max_length:
                doc = doc[:max_length] + "..."
            
            context_parts.append(f"文档{i+1}: {doc}")
        
        return "\n\n".join(context_parts)
    
    def _build_prompt(self, query: str, context: str, response_type: str) -> str:
        """
        构建提示词
        
        Args:
            query: 用户查询
            context: 上下文信息
            response_type: 响应类型
            
        Returns:
            str: 构建的提示词
        """
        if not context:
            return query
        
        # 根据响应类型调整提示词
        if response_type == "quick":
            system_prompt = "请基于以下文档内容，简洁地回答用户问题："
        elif response_type == "detailed":
            system_prompt = "请基于以下文档内容，详细分析并回答用户问题，提供全面的解释和建议："
        else:  # standard
            system_prompt = "请基于以下文档内容，准确回答用户问题："
        
        prompt = f"{system_prompt}\n\n相关文档：\n{context}\n\n用户问题：{query}\n\n回答："
        
        return prompt
    
    def _calculate_confidence_score(self, scores: List[float], reranking_used: bool) -> float:
        """
        计算置信度分数
        
        Args:
            scores: 检索分数列表
            reranking_used: 是否使用了重排序
            
        Returns:
            float: 置信度分数 (0-1)
        """
        if not scores:
            return 0.0
        
        # 计算平均分数
        avg_score = sum(scores) / len(scores)
        
        # 重排序提供更高的置信度
        confidence_multiplier = 1.2 if reranking_used else 1.0
        
        # 归一化到0-1范围
        confidence = min(1.0, avg_score * confidence_multiplier)
        
        return confidence
    
    async def quick_response(self, query: str) -> EnhancedRAGResponse:
        """
        快速响应模式
        
        Args:
            query: 用户查询
            
        Returns:
            EnhancedRAGResponse: RAG响应
        """
        request = EnhancedRAGRequest(
            query=query,
            use_reranking=False,
            top_k=5,
            response_type="quick",
            max_tokens=512
        )
        
        return await self.ainvoke(request)
    
    async def standard_response(self, query: str) -> EnhancedRAGResponse:
        """
        标准响应模式
        
        Args:
            query: 用户查询
            
        Returns:
            EnhancedRAGResponse: RAG响应
        """
        request = EnhancedRAGRequest(
            query=query,
            use_reranking=True,
            top_k=10,
            rerank_top_k=5,
            response_type="standard",
            max_tokens=1024
        )
        
        return await self.ainvoke(request)
    
    async def detailed_response(self, query: str) -> EnhancedRAGResponse:
        """
        详细响应模式
        
        Args:
            query: 用户查询
            
        Returns:
            EnhancedRAGResponse: RAG响应
        """
        request = EnhancedRAGRequest(
            query=query,
            use_reranking=True,
            top_k=15,
            rerank_top_k=8,
            response_type="detailed",
            max_tokens=2048
        )
        
        return await self.ainvoke(request)
    
    def get_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        return {
            **self.stats,
            "success_rate": (
                self.stats["successful_requests"] / max(1, self.stats["total_requests"])
            ) * 100,
            "avg_retrieval_time": (
                self.stats["total_retrieval_time"] / max(1, self.stats["successful_requests"])
            ),
            "avg_reranking_time": (
                self.stats["total_reranking_time"] / max(1, self.stats["successful_requests"])
            ),
            "avg_llm_time": (
                self.stats["total_llm_time"] / max(1, self.stats["successful_requests"])
            )
        }
    
    def reset_stats(self):
        """重置统计"""
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "total_retrieval_time": 0.0,
            "total_reranking_time": 0.0,
            "total_llm_time": 0.0,
            "avg_response_time": 0.0
        }


# 全局增强RAG链实例
enhanced_rag_chain = EnhancedRAGChain()