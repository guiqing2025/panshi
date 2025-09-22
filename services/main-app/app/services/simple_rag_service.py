"""
简化的RAG问答服务 - 专注于可靠的知识库问答
"""

import logging
import time
from typing import List, Dict, Any, Optional
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from app.core.config import settings
from app.services.llm_service_enhanced import unified_llm_service

logger = logging.getLogger(__name__)


class SimpleRAGService:
    """简化的RAG服务，专注于知识库问答"""
    
    def __init__(self):
        self.vector_store = None
        self.embeddings = None
        self.retriever = None
        self.llm_chain = None
        self._initialized = False
        
    async def initialize(self):
        """初始化RAG服务"""
        if self._initialized:
            return
            
        try:
            # 初始化嵌入模型
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
            
            # 初始化向量存储
            await self._init_vector_store()
            
            # 初始化检索器
            if self.vector_store:
                self.retriever = self.vector_store.as_retriever(
                    search_kwargs={"k": 3}  # 检索3个最相关的文档
                )
                
                # 创建RAG链
                self._create_rag_chain()
                
            self._initialized = True
            logger.info("简化RAG服务初始化完成")
            
        except Exception as e:
            logger.error(f"RAG服务初始化失败: {e}")
            raise
    
    async def _init_vector_store(self):
        """初始化向量存储"""
        try:
            # 尝试连接ChromaDB服务器
            chroma_server_host = getattr(settings, 'CHROMA_SERVER_HOST', 'localhost')
            chroma_server_port = getattr(settings, 'CHROMA_SERVER_PORT', 8005)
            
            import chromadb
            client = chromadb.HttpClient(
                host=chroma_server_host,
                port=chroma_server_port,
                settings=chromadb.Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # 测试连接
            client.heartbeat()
            logger.info(f"连接到ChromaDB服务器: {chroma_server_host}:{chroma_server_port}")
            
            # 创建向量存储
            self.vector_store = Chroma(
                collection_name="compliance_docs",
                embedding_function=self.embeddings,
                client=client
            )
            
        except Exception as server_error:
            logger.warning(f"ChromaDB服务器连接失败: {server_error}")
            logger.info("使用本地持久化存储")
            
            # 回退到本地存储
            persist_dir = getattr(settings, 'CHROMA_PERSIST_DIRECTORY', './data/chroma')
            self.vector_store = Chroma(
                collection_name="compliance_docs",
                embedding_function=self.embeddings,
                persist_directory=persist_dir
            )
    
    def _create_rag_chain(self):
        """创建RAG链"""
        # 简化的提示模板
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的数据合规分析助手。请基于提供的知识库文档内容来回答用户的问题。

要求：
1. 优先使用知识库中的信息
2. 如果知识库信息不足，请明确说明
3. 回答要准确、专业、易懂
4. 引用具体的文档内容

知识库内容：
{context}

用户问题：{question}

请基于知识库内容提供详细回答："""),
            ("human", "{question}")
        ])
        
        # 不创建复杂的链，直接在ask_question中处理
    
    def _format_docs(self, docs):
        """格式化检索到的文档"""
        return "\n\n".join([
            f"文档 {i+1}:\n{doc.page_content}\n来源: {doc.metadata.get('filename', '未知')}"
            for i, doc in enumerate(docs)
        ])
    
    def _clean_think_tags(self, content: str) -> str:
        """清理<think>标签和内容"""
        if not content:
            return content
        
        import re
        
        # 移除<think>标签及其内容
        think_pattern = r'<think>.*?</think>\s*'
        content = re.sub(think_pattern, '', content, flags=re.DOTALL)
        
        # 移除未闭合的<think>标签
        content = re.sub(r'<think>.*', '', content, flags=re.DOTALL)
        
        # 清理多余空白
        content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)
        content = content.strip()
        
        return content
    
    async def ask_question(self, question: str) -> Dict[str, Any]:
        """回答用户问题"""
        start_time = time.time()
        
        try:
            if not self._initialized:
                await self.initialize()
            
            if not self.retriever:
                return {
                    "answer": "抱歉，RAG服务未正确初始化。请检查知识库状态。",
                    "sources": [],
                    "error": "RAG服务未初始化"
                }
            
            # 检索相关文档
            docs = await self.retriever.ainvoke(question)
            
            if not docs:
                return {
                    "answer": "抱歉，在知识库中没有找到与您问题相关的文档。请尝试使用不同的关键词或检查知识库是否有相关文档。",
                    "sources": [],
                    "response_time": time.time() - start_time,
                    "docs_retrieved": 0
                }
            
            # 格式化文档内容
            context = self._format_docs(docs)
            
            # 创建完整的提示
            formatted_prompt = self.prompt_template.format(
                context=context,
                question=question
            )
            
            # 使用LLM服务生成回答
            llm_response = await unified_llm_service.generate(
                messages=formatted_prompt,
                max_tokens=2048
            )
            
            # 提取回答内容
            if hasattr(llm_response, 'content'):
                answer = llm_response.content
            elif isinstance(llm_response, dict):
                answer = llm_response.get('content', str(llm_response))
            else:
                answer = str(llm_response)
            
            # 清理<think>标签
            answer = self._clean_think_tags(answer)
            
            # 格式化来源信息
            sources = [
                {
                    "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                    "filename": doc.metadata.get('filename', '未知文档'),
                    "metadata": doc.metadata
                }
                for doc in docs
            ]
            
            response_time = time.time() - start_time
            
            return {
                "answer": answer,
                "sources": sources,
                "response_time": response_time,
                "docs_retrieved": len(docs)
            }
            
        except Exception as e:
            logger.error(f"RAG问答失败: {e}")
            return {
                "answer": f"抱歉，处理您的问题时出现错误：{str(e)}",
                "sources": [],
                "error": str(e),
                "response_time": time.time() - start_time
            }
    
    async def get_knowledge_base_stats(self) -> Dict[str, Any]:
        """获取知识库统计信息"""
        try:
            if not self._initialized:
                await self.initialize()
            
            if not self.vector_store:
                return {"error": "向量存储未初始化"}
            
            # 获取文档数量
            if hasattr(self.vector_store, '_collection'):
                collection = self.vector_store._collection
                doc_count = collection.count()
            else:
                doc_count = "未知"
            
            return {
                "status": "healthy" if self._initialized else "not_initialized",
                "document_count": doc_count,
                "collection_name": "compliance_docs",
                "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
            }
            
        except Exception as e:
            logger.error(f"获取知识库统计失败: {e}")
            return {"error": str(e)}
    
    async def search_documents(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """搜索相关文档"""
        try:
            if not self._initialized:
                await self.initialize()
            
            if not self.vector_store:
                return []
            
            # 执行相似度搜索
            results = self.vector_store.similarity_search_with_score(query, k=k)
            
            formatted_results = []
            for doc, score in results:
                formatted_results.append({
                    "content": doc.page_content,
                    "filename": doc.metadata.get('filename', '未知文档'),
                    "score": float(score),
                    "metadata": doc.metadata
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"文档搜索失败: {e}")
            return []


# 单例实例
simple_rag_service = SimpleRAGService()
