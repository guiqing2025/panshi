"""
RAG第四阶段：端到端流程集成服务
实现完整的RAG文档库流程：用户问题 → 向量化 → 向量检索 → 重排序 → 上下文增强 → LLM生成 → 最终回答
"""

import logging
import time
import asyncio
from typing import Dict, Any, Optional, List, AsyncGenerator
from datetime import datetime
from dataclasses import dataclass

from app.core.config import settings
from app.services.llm_service_enhanced import unified_llm_service
from app.services.vector_store_optimized import optimized_vector_store_service
from app.services.rag_optimization_service import rag_optimization_service
from app.services.rag_stage3_optimizer import RAGStage3Optimizer
from app.chains.enhanced_rag_chain import EnhancedRAGChain

logger = logging.getLogger(__name__)


@dataclass
class RAGStage4Config:
    """RAG第四阶段配置"""
    # 向量化配置
    embedding_model: str = "Qwen3-Embedding-8B"
    embedding_api_base: str = "http://localhost:8010/v1"
    embedding_api_key: str = "123456"
    
    # 重排序配置
    reranking_model: str = "Qwen3-Reranker-8B"
    reranking_api_base: str = "http://localhost:8012/v1"
    reranking_api_key: str = "123456"
    
    # 检索配置
    initial_k: int = 20  # 初始检索文档数
    rerank_k: int = 5    # 重排序后保留文档数
    similarity_threshold: float = 0.7
    
    # 上下文配置
    max_context_tokens: int = 4000
    max_segment_tokens: int = 1000
    
    # LLM配置
    llm_model: str = "vllm"
    llm_api_base: str = "http://localhost:8001/v1"
    llm_api_key: str = "123456"
    max_tokens: int = 2048
    temperature: float = 0.7


@dataclass
class RAGStage4Result:
    """RAG第四阶段结果"""
    success: bool
    response: str
    used_rag: bool
    processing_time: float
    stages_completed: List[str]
    metadata: Dict[str, Any]
    error: Optional[str] = None


class RAGStage4IntegrationService:
    """RAG第四阶段集成服务 - 端到端流程"""
    
    def __init__(self, config: Optional[RAGStage4Config] = None):
        self.config = config or RAGStage4Config()
        self.vector_store = None
        self.rag_chain = None
        self.stage3_optimizer = None
        self.performance_stats = {
            "total_queries": 0,
            "total_time": 0.0,
            "successful_queries": 0,
            "failed_queries": 0,
            "stage_times": {
                "vectorization": 0.0,
                "retrieval": 0.0,
                "reranking": 0.0,
                "context_building": 0.0,
                "llm_generation": 0.0
            }
        }
        self._initialized = False
    
    async def initialize(self):
        """初始化RAG第四阶段集成服务"""
        if self._initialized:
            return
        
        try:
            logger.info("开始初始化RAG第四阶段集成服务")
            
            # 初始化向量存储
            await optimized_vector_store_service.initialize()
            self.vector_store = optimized_vector_store_service
            
            # 初始化RAG优化服务
            await rag_optimization_service.initialize()
            
            # 初始化第三阶段优化器
            self.stage3_optimizer = RAGStage3Optimizer(
                chunk_size=1000,
                chunk_overlap=100,
                max_context_tokens=self.config.max_context_tokens,
                max_segment_tokens=self.config.max_segment_tokens
            )
            
            # 初始化增强RAG链
            self.rag_chain = EnhancedRAGChain(
                llm=unified_llm_service,
                vector_store=self.vector_store,
                use_reranking=True,
                k=self.config.initial_k,
                rerank_k=self.config.rerank_k
            )
            
            self._initialized = True
            logger.info("RAG第四阶段集成服务初始化完成")
            
        except Exception as e:
            logger.error(f"RAG第四阶段集成服务初始化失败: {e}")
            raise
    
    async def process_query(self, 
                          query: str, 
                          user_id: Optional[str] = None,
                          session_id: Optional[str] = None,
                          stream: bool = False) -> RAGStage4Result:
        """
        处理用户查询 - 完整的端到端RAG流程
        
        Args:
            query: 用户查询
            user_id: 用户ID
            session_id: 会话ID
            stream: 是否流式响应
            
        Returns:
            RAGStage4Result: 处理结果
        """
        start_time = time.time()
        stages_completed = []
        metadata = {
            "query": query,
            "user_id": user_id,
            "session_id": session_id,
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            if not self._initialized:
                await self.initialize()
            
            logger.info(f"开始处理查询: {query[:100]}...")
            
            # 阶段1：用户问题向量化
            logger.info("阶段1：用户问题向量化")
            stage_start = time.time()
            
            query_embedding = await self._vectorize_query(query)
            if not query_embedding:
                return RAGStage4Result(
                    success=False,
                    response="",
                    used_rag=False,
                    processing_time=time.time() - start_time,
                    stages_completed=stages_completed,
                    metadata=metadata,
                    error="查询向量化失败"
                )
            
            stages_completed.append("vectorization")
            self.performance_stats["stage_times"]["vectorization"] += time.time() - stage_start
            
            # 阶段2：向量检索到重排序
            logger.info("阶段2：向量检索到重排序")
            stage_start = time.time()
            
            retrieved_docs = await self._retrieve_and_rerank(query, query_embedding)
            if not retrieved_docs:
                return RAGStage4Result(
                    success=False,
                    response="",
                    used_rag=False,
                    processing_time=time.time() - start_time,
                    stages_completed=stages_completed,
                    metadata=metadata,
                    error="文档检索失败"
                )
            
            stages_completed.append("retrieval")
            stages_completed.append("reranking")
            self.performance_stats["stage_times"]["retrieval"] += time.time() - stage_start
            
            # 阶段3：文档片段到上下文增强
            logger.info("阶段3：文档片段到上下文增强")
            stage_start = time.time()
            
            enhanced_context = await self._build_enhanced_context(query, retrieved_docs)
            if not enhanced_context:
                return RAGStage4Result(
                    success=False,
                    response="",
                    used_rag=False,
                    processing_time=time.time() - start_time,
                    stages_completed=stages_completed,
                    metadata=metadata,
                    error="上下文构建失败"
                )
            
            stages_completed.append("context_building")
            self.performance_stats["stage_times"]["context_building"] += time.time() - stage_start
            
            # 阶段4：LLM生成到最终回答
            logger.info("阶段4：LLM生成到最终回答")
            stage_start = time.time()
            
            if stream:
                # 流式响应
                response_generator = await self._generate_streaming_response(
                    query, enhanced_context, user_id, session_id
                )
                return RAGStage4Result(
                    success=True,
                    response="",  # 流式响应时为空
                    used_rag=True,
                    processing_time=time.time() - start_time,
                    stages_completed=stages_completed,
                    metadata=metadata
                )
            else:
                # 非流式响应
                final_response = await self._generate_final_response(
                    query, enhanced_context, user_id, session_id
                )
                
                stages_completed.append("llm_generation")
                self.performance_stats["stage_times"]["llm_generation"] += time.time() - stage_start
                
                # 更新统计信息
                self.performance_stats["total_queries"] += 1
                self.performance_stats["total_time"] += time.time() - start_time
                self.performance_stats["successful_queries"] += 1
                
                metadata.update({
                    "retrieved_docs_count": len(retrieved_docs),
                    "context_length": len(enhanced_context),
                    "stages_completed": stages_completed
                })
                
                return RAGStage4Result(
                    success=True,
                    response=final_response,
                    used_rag=True,
                    processing_time=time.time() - start_time,
                    stages_completed=stages_completed,
                    metadata=metadata
                )
                
        except Exception as e:
            logger.error(f"RAG第四阶段处理失败: {e}")
            self.performance_stats["failed_queries"] += 1
            
            return RAGStage4Result(
                success=False,
                response="",
                used_rag=False,
                processing_time=time.time() - start_time,
                stages_completed=stages_completed,
                metadata=metadata,
                error=str(e)
            )
    
    async def _vectorize_query(self, query: str) -> Optional[List[float]]:
        """阶段1：用户问题向量化"""
        try:
            # 使用嵌入服务向量化查询
            embedding_response = await unified_llm_service.generate_embedding(
                text=query,
                model=self.config.embedding_model
            )
            
            if embedding_response and "embedding" in embedding_response:
                return embedding_response["embedding"]
            else:
                logger.error("嵌入服务返回无效响应")
                return None
                
        except Exception as e:
            logger.error(f"查询向量化失败: {e}")
            return None
    
    async def _retrieve_and_rerank(self, query: str, query_embedding: List[float]) -> Optional[List[Dict[str, Any]]]:
        """阶段2：向量检索到重排序"""
        try:
            # 使用增强RAG链进行检索和重排序
            if self.rag_chain:
                # 使用增强RAG链的检索功能
                retrieved_docs = await self.rag_chain.retrieve_documents(
                    query=query,
                    k=self.config.initial_k
                )
                
                # 重排序
                if len(retrieved_docs) > self.config.rerank_k:
                    reranked_docs = await self.rag_chain.rerank_documents(
                        query=query,
                        documents=retrieved_docs,
                        top_k=self.config.rerank_k
                    )
                    return reranked_docs
                else:
                    return retrieved_docs
            else:
                # 使用向量存储直接检索
                docs = await self.vector_store.similarity_search_with_score(
                    query=query,
                    k=self.config.initial_k
                )
                
                # 过滤低相似度文档
                filtered_docs = [
                    doc for doc, score in docs 
                    if score >= self.config.similarity_threshold
                ]
                
                return filtered_docs[:self.config.rerank_k]
                
        except Exception as e:
            logger.error(f"文档检索和重排序失败: {e}")
            return None
    
    async def _build_enhanced_context(self, query: str, retrieved_docs: List[Dict[str, Any]]) -> Optional[str]:
        """阶段3：文档片段到上下文增强"""
        try:
            if not retrieved_docs:
                return None
            
            # 提取文档内容
            doc_texts = []
            for doc in retrieved_docs:
                if hasattr(doc, 'page_content'):
                    doc_texts.append(doc.page_content)
                elif isinstance(doc, dict) and 'content' in doc:
                    doc_texts.append(doc['content'])
                elif isinstance(doc, str):
                    doc_texts.append(doc)
            
            if not doc_texts:
                return None
            
            # 使用第三阶段优化器构建增强上下文
            combined_text = "\n\n".join(doc_texts)
            optimization_result = await self.stage3_optimizer.optimize_rag_stage3(
                text=combined_text,
                metadata={"source": "retrieved_documents"},
                query=query
            )
            
            if optimization_result['success']:
                return optimization_result['optimized_context']
            else:
                # 如果优化失败，使用简单拼接
                return combined_text[:self.config.max_context_tokens]
                
        except Exception as e:
            logger.error(f"上下文构建失败: {e}")
            return None
    
    async def _generate_final_response(self, query: str, context: str, user_id: Optional[str], session_id: Optional[str]) -> str:
        """阶段4：LLM生成到最终回答（非流式）"""
        try:
            # 构建提示词
            prompt = self._build_compliance_prompt(query, context)
            
            # 调用LLM生成回答
            response = await unified_llm_service.generate(
                prompt=prompt,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                user_id=user_id,
                session_id=session_id
            )
            
            if response and "response" in response:
                return response["response"]
            else:
                return "抱歉，我无法生成回答。"
                
        except Exception as e:
            logger.error(f"LLM生成失败: {e}")
            return "抱歉，生成回答时出现错误。"
    
    async def _generate_streaming_response(self, query: str, context: str, user_id: Optional[str], session_id: Optional[str]) -> AsyncGenerator[str, None]:
        """阶段4：LLM生成到最终回答（流式）"""
        try:
            # 构建提示词
            prompt = self._build_compliance_prompt(query, context)
            
            # 调用LLM生成流式回答
            async for chunk in unified_llm_service.generate_stream(
                prompt=prompt,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                user_id=user_id,
                session_id=session_id
            ):
                if chunk and "response" in chunk:
                    yield chunk["response"]
                    
        except Exception as e:
            logger.error(f"流式LLM生成失败: {e}")
            yield "抱歉，生成回答时出现错误。"
    
    def _build_compliance_prompt(self, query: str, context: str) -> str:
        """构建合规分析提示词"""
        return f"""你是一位专业的数据合规分析专家。请基于以下文档库内容，为用户的问题提供详细、准确、专业的合规分析回答。

文档库内容：
{context}

用户问题：{query}

请提供：
1. 核心要点分析
2. 合规风险评估
3. 具体建议和解决方案
4. 相关法规依据

回答要求：
- 基于文档库内容进行分析
- 提供具体可行的建议
- 引用相关法规条款
- 语言专业、准确、易懂
"""
    
    async def get_performance_stats(self) -> Dict[str, Any]:
        """获取性能统计信息"""
        if self.performance_stats["total_queries"] > 0:
            avg_time = self.performance_stats["total_time"] / self.performance_stats["total_queries"]
            success_rate = self.performance_stats["successful_queries"] / self.performance_stats["total_queries"]
        else:
            avg_time = 0.0
            success_rate = 0.0
        
        return {
            "total_queries": self.performance_stats["total_queries"],
            "successful_queries": self.performance_stats["successful_queries"],
            "failed_queries": self.performance_stats["failed_queries"],
            "success_rate": success_rate,
            "average_response_time": avg_time,
            "stage_times": self.performance_stats["stage_times"],
            "service_status": "healthy" if self._initialized else "not_initialized"
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            if not self._initialized:
                return {"status": "not_initialized", "message": "服务未初始化"}
            
            # 检查各个组件
            checks = {
                "vector_store": self.vector_store is not None,
                "rag_chain": self.rag_chain is not None,
                "stage3_optimizer": self.stage3_optimizer is not None,
                "llm_service": unified_llm_service is not None
            }
            
            all_healthy = all(checks.values())
            
            return {
                "status": "healthy" if all_healthy else "degraded",
                "checks": checks,
                "performance_stats": await self.get_performance_stats()
            }
            
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}


# 全局实例
rag_stage4_integration_service = RAGStage4IntegrationService()
