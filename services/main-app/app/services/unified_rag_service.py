"""
统一RAG服务
整合Embedding、Reranking、LLM三个本地服务，实现完整的RAG流程
"""

import logging
import time
import asyncio
from typing import List, Dict, Any, Optional, AsyncGenerator
from dataclasses import dataclass, field
from datetime import datetime

from app.core.rag_config import rag_config
from app.services.simple_rag_service import LocalEmbeddingService
from app.services.reranking_service import reranking_service
from app.services.llm_service_enhanced import unified_llm_service
from app.services.vector_store import vector_store_service
from app.services.rag_monitoring import rag_monitoring

logger = logging.getLogger(__name__)


@dataclass
class RAGRequest:
    """RAG查询请求"""
    query: str
    top_k: int = 20  # Embedding检索数量
    rerank_k: int = 5  # Reranking后保留数量
    similarity_threshold: float = 0.7
    use_reranking: bool = True
    stream: bool = False
    max_tokens: int = 2048
    temperature: float = 0.7


@dataclass
class RAGResponse:
    """RAG查询响应"""
    query: str
    response: str
    documents: List[Dict[str, Any]] = field(default_factory=list)
    used_rag: bool = True
    stages_completed: List[str] = field(default_factory=list)
    
    # 性能指标
    embedding_time_ms: float = 0.0
    retrieval_time_ms: float = 0.0
    reranking_time_ms: float = 0.0
    llm_time_ms: float = 0.0
    total_time_ms: float = 0.0
    
    # 元数据
    documents_retrieved: int = 0
    documents_reranked: int = 0
    documents_used: int = 0
    confidence_score: float = 0.0
    
    # 错误信息
    error: Optional[str] = None


class UnifiedRAGService:
    """统一RAG服务"""
    
    def __init__(self, config=None):
        self.config = config or rag_config
        self.embedding_service = None
        self.vector_store = None
        self._initialized = False
        
        # 性能统计
        self.stats = {
            "total_queries": 0,
            "successful_queries": 0,
            "failed_queries": 0,
            "avg_response_time": 0.0,
            "total_embedding_time": 0.0,
            "total_retrieval_time": 0.0,
            "total_reranking_time": 0.0,
            "total_llm_time": 0.0
        }
    
    async def initialize(self):
        """初始化RAG服务"""
        if self._initialized:
            return
        
        try:
            logger.info("初始化统一RAG服务...")
            
            # 初始化Embedding服务
            try:
                self.embedding_service = LocalEmbeddingService(
                    api_base=self.config.embedding_api_base,
                    api_key=self.config.embedding_api_key,
                    model=self.config.embedding_model
                )
                logger.info(f"Embedding服务初始化成功: {self.config.embedding_api_base}")
            except Exception as e:
                logger.error(f"Embedding服务初始化失败: {e}")
                raise
            
            # 初始化向量存储
            try:
                # 确保vector_store_service已初始化
                if not vector_store_service._initialized:
                    logger.info("初始化vector_store_service...")
                    await vector_store_service.initialize()
                
                # 获取向量存储实例
                self.vector_store = vector_store_service.vector_store
                logger.info(f"vector_store_service._initialized: {vector_store_service._initialized}")
                logger.info(f"vector_store_service.vector_store: {self.vector_store is not None}")
                
                if self.vector_store:
                    logger.info("向量存储初始化成功")
                else:
                    logger.warning("向量存储未初始化，RAG功能可能受限")
                    logger.warning(f"vector_store_service状态: _initialized={vector_store_service._initialized}, vector_store={vector_store_service.vector_store}")
                    # 尝试重新初始化
                    logger.info("尝试重新初始化vector_store_service...")
                    await vector_store_service.initialize()
                    self.vector_store = vector_store_service.vector_store
                    if self.vector_store:
                        logger.info("向量存储重新初始化成功")
                    else:
                        logger.error("向量存储重新初始化仍然失败")
            except Exception as e:
                logger.error(f"向量存储初始化失败: {e}", exc_info=True)
                self.vector_store = None
            
            # 初始化LLM服务
            try:
                await unified_llm_service.initialize()
                logger.info("LLM服务初始化成功")
            except Exception as e:
                logger.warning(f"LLM服务初始化失败: {e}")
            
            # 初始化Reranking服务（已在reranking_service模块中初始化）
            logger.info("Reranking服务已就绪")
            
            self._initialized = True
            logger.info("统一RAG服务初始化完成")
            
        except Exception as e:
            logger.error(f"统一RAG服务初始化失败: {e}")
            raise
    
    async def query(self, request: RAGRequest) -> RAGResponse:
        """
        执行RAG查询
        
        流程：
        1. Embedding阶段：向量检索 → Top-K文档
        2. Reranking阶段：重排序 → Top-N文档
        3. LLM阶段：生成答案
        """
        start_time = time.time()
        self.stats["total_queries"] += 1
        
        stages_completed = []
        documents = []
        response_text = ""
        error = None
        
        try:
            if not self._initialized:
                await self.initialize()
            
            # ========== 阶段1: Embedding + 向量检索 ==========
            embedding_start = time.time()
            stages_completed.append("embedding")
            
            # 确保向量存储可用
            if not self.vector_store:
                # 尝试从vector_store_service获取
                if vector_store_service._initialized and vector_store_service.vector_store:
                    self.vector_store = vector_store_service.vector_store
                    logger.info("从vector_store_service获取向量存储")
                else:
                    # 尝试重新初始化
                    await vector_store_service.initialize()
                    self.vector_store = vector_store_service.vector_store
            
            if not self.vector_store:
                raise Exception("向量存储未初始化")
            
            # 使用向量存储进行检索
            # 注意：vector_store_service.search可能是同步方法
            try:
                if hasattr(vector_store_service, 'search'):
                    if asyncio.iscoroutinefunction(vector_store_service.search):
                        retrieval_results = await vector_store_service.search(
                            query=request.query,
                            k=request.top_k,
                            filter=None
                        )
                    else:
                        retrieval_results = vector_store_service.search(
                            query=request.query,
                            k=request.top_k,
                            filter=None
                        )
                elif self.vector_store and hasattr(self.vector_store, 'similarity_search'):
                    # 使用LangChain的similarity_search
                    retrieval_results = self.vector_store.similarity_search(
                        query=request.query,
                        k=request.top_k
                    )
                else:
                    raise Exception("向量存储服务未正确初始化")
            except Exception as e:
                logger.error(f"向量检索失败: {e}")
                retrieval_results = []
            
            embedding_time = (time.time() - embedding_start) * 1000
            
            if not retrieval_results:
                logger.warning(f"未检索到相关文档: {request.query[:50]}...")
                # 如果没有检索到文档，直接使用LLM生成
                stages_completed.append("llm")
                llm_start = time.time()
                llm_response = await unified_llm_service.generate(
                    prompt=request.query,
                    max_tokens=request.max_tokens,
                    temperature=request.temperature
                )
                llm_time = (time.time() - llm_start) * 1000
                
                return RAGResponse(
                    query=request.query,
                    response=llm_response.content if hasattr(llm_response, 'content') else str(llm_response),
                    used_rag=False,
                    stages_completed=stages_completed,
                    embedding_time_ms=embedding_time,
                    retrieval_time_ms=0.0,
                    reranking_time_ms=0.0,
                    llm_time_ms=llm_time,
                    total_time_ms=(time.time() - start_time) * 1000,
                    documents_retrieved=0,
                    documents_reranked=0,
                    documents_used=0
                )
            
            # 提取文档内容
            retrieved_docs = []
            for result in retrieval_results:
                if isinstance(result, dict):
                    content = result.get('content', result.get('text', ''))
                    metadata = result.get('metadata', {})
                    score = result.get('score', 0.0)
                elif hasattr(result, 'page_content'):
                    # LangChain Document对象
                    content = result.page_content
                    metadata = getattr(result, 'metadata', {})
                    score = getattr(result, 'score', 0.0) if hasattr(result, 'score') else 0.0
                else:
                    content = str(result)
                    metadata = {}
                    score = 0.0
                
                retrieved_docs.append({
                    'content': content,
                    'metadata': metadata,
                    'score': score
                })
            
            retrieval_time = (time.time() - embedding_start) * 1000
            stages_completed.append("retrieval")
            
            # ========== 阶段2: Reranking ==========
            reranking_start = time.time()
            final_docs = retrieved_docs
            
            if request.use_reranking and len(retrieved_docs) > 1:
                try:
                    # 提取文档文本
                    doc_texts = [doc['content'] for doc in retrieved_docs]
                    
                    # 调用Reranking服务
                    rerank_result = await reranking_service.rerank_documents(
                        query=request.query,
                        documents=doc_texts,
                        top_k=request.rerank_k,
                        normalize_scores=True
                    )
                    
                    # 重新组织文档
                    if rerank_result.reranked_documents:
                        final_docs = []
                        for i, doc_text in enumerate(rerank_result.reranked_documents):
                            # 找到对应的原始文档
                            original_doc = next(
                                (d for d in retrieved_docs if d['content'] == doc_text),
                                {'content': doc_text, 'metadata': {}}
                            )
                            final_docs.append({
                                'content': doc_text,
                                'metadata': original_doc.get('metadata', {}),
                                'score': rerank_result.scores[i] if i < len(rerank_result.scores) else 0.0
                            })
                    
                    stages_completed.append("reranking")
                    logger.info(f"Reranking完成: {len(retrieved_docs)} -> {len(final_docs)}")
                    
                except Exception as e:
                    logger.warning(f"Reranking失败，使用原始结果: {e}")
                    # 如果Reranking失败，使用原始结果
                    final_docs = retrieved_docs[:request.rerank_k]
            
            reranking_time = (time.time() - reranking_start) * 1000
            
            # ========== 阶段3: LLM生成 ==========
            llm_start = time.time()
            stages_completed.append("llm")
            
            # 构建上下文
            context = self._build_context(final_docs)
            
            # 构建提示词
            prompt = self._build_prompt(request.query, context)
            
            # 调用LLM生成答案
            llm_response = await unified_llm_service.generate(
                prompt=prompt,
                max_tokens=request.max_tokens,
                temperature=request.temperature
            )
            
            llm_time = (time.time() - llm_start) * 1000
            
            # 提取响应内容
            if hasattr(llm_response, 'content'):
                response_text = llm_response.content
            elif isinstance(llm_response, str):
                response_text = llm_response
            else:
                response_text = str(llm_response)
            
            # 计算置信度（基于文档数量和相关性）
            confidence = self._calculate_confidence(final_docs, reranking_time > 0)
            
            total_time = (time.time() - start_time) * 1000
            
            # 更新统计
            self.stats["successful_queries"] += 1
            self.stats["total_embedding_time"] += embedding_time
            self.stats["total_retrieval_time"] += retrieval_time
            self.stats["total_reranking_time"] += reranking_time
            self.stats["total_llm_time"] += llm_time
            self.stats["avg_response_time"] = (
                self.stats["avg_response_time"] * (self.stats["successful_queries"] - 1) + total_time
            ) / self.stats["successful_queries"]
            
            # 创建响应对象
            rag_response = RAGResponse(
                query=request.query,
                response=response_text,
                documents=final_docs,
                used_rag=True,
                stages_completed=stages_completed,
                embedding_time_ms=embedding_time,
                retrieval_time_ms=retrieval_time,
                reranking_time_ms=reranking_time,
                llm_time_ms=llm_time,
                total_time_ms=total_time,
                documents_retrieved=len(retrieved_docs),
                documents_reranked=len(final_docs) if request.use_reranking else 0,
                documents_used=len(final_docs),
                confidence_score=confidence
            )
            
            # 记录到监控服务
            rag_monitoring.record_query(
                query=request.query,
                response_time=total_time / 1000.0,  # 转换为秒
                stages_completed=stages_completed,
                documents_retrieved=rag_response.documents_retrieved,
                documents_used=rag_response.documents_used,
                success=True
            )
            rag_monitoring.record_stage_time("embedding", embedding_time)
            rag_monitoring.record_stage_time("retrieval", retrieval_time)
            if reranking_time > 0:
                rag_monitoring.record_stage_time("reranking", reranking_time)
            rag_monitoring.record_stage_time("llm", llm_time)
            
            return rag_response
            
        except Exception as e:
            error_msg = f"RAG查询失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self.stats["failed_queries"] += 1
            
            # 记录错误到监控服务
            rag_monitoring.record_query(
                query=request.query,
                response_time=(time.time() - start_time),
                stages_completed=stages_completed,
                documents_retrieved=0,
                documents_used=0,
                success=False,
                error=error_msg
            )
            
            return RAGResponse(
                query=request.query,
                response="",
                used_rag=False,
                stages_completed=stages_completed,
                total_time_ms=(time.time() - start_time) * 1000,
                error=error_msg
            )
    
    def _build_context(self, documents: List[Dict[str, Any]]) -> str:
        """构建上下文"""
        context_parts = []
        
        for i, doc in enumerate(documents[:self.config.rerank_k], 1):
            content = doc.get('content', '')
            metadata = doc.get('metadata', {})
            filename = metadata.get('filename', metadata.get('source', '未知'))
            
            context_parts.append(f"文档 {i} (来源: {filename}):\n{content}\n")
        
        return "\n".join(context_parts)
    
    def _build_prompt(self, query: str, context: str) -> str:
        """构建提示词"""
        return f"""你是一个专业的文档内容分析助手。请基于提供的文档内容回答用户的问题。

严格规则：
1. 只能使用文档中明确写出的内容
2. 如果文档中没有相关信息，请说"文档中未包含此信息"
3. 不要添加任何文档中没有的细节、条款、章节或内容
4. 不要根据常识或经验补充信息
5. 直接引用文档原文，用引号标注
6. 回答要简洁、准确，控制在150-300字

文档内容：
{context}

用户问题：{query}

请严格按照文档内容回答："""
    
    def _calculate_confidence(self, documents: List[Dict[str, Any]], used_reranking: bool) -> float:
        """计算置信度"""
        if not documents:
            return 0.0
        
        # 基础置信度：基于文档数量
        base_confidence = min(0.7, len(documents) * 0.1)
        
        # 如果使用了Reranking，增加置信度
        if used_reranking:
            base_confidence += 0.2
        
        # 如果有相关性分数，使用平均分数
        scores = [doc.get('score', 0.0) for doc in documents if 'score' in doc]
        if scores:
            avg_score = sum(scores) / len(scores)
            base_confidence = (base_confidence + avg_score) / 2
        
        return min(1.0, base_confidence)
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        stats = {
            **self.stats,
            "initialized": self._initialized,
            "config": self.config.to_dict()
        }
        
        # 计算平均时间
        if self.stats["successful_queries"] > 0:
            stats["avg_embedding_time"] = self.stats["total_embedding_time"] / self.stats["successful_queries"]
            stats["avg_retrieval_time"] = self.stats["total_retrieval_time"] / self.stats["successful_queries"]
            stats["avg_reranking_time"] = self.stats["total_reranking_time"] / self.stats["successful_queries"]
            stats["avg_llm_time"] = self.stats["total_llm_time"] / self.stats["successful_queries"]
        else:
            stats["avg_embedding_time"] = 0.0
            stats["avg_retrieval_time"] = 0.0
            stats["avg_reranking_time"] = 0.0
            stats["avg_llm_time"] = 0.0
        
        return stats


# 全局实例
unified_rag_service = UnifiedRAGService()

