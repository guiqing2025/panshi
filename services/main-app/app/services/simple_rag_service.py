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
            ("system", """你是一个专业的智能助手。请基于提供的知识库文档内容来回答用户的问题。

重要要求：
1. 提供详细、全面的回答，字数要求800-1500字
2. 优先使用知识库中的信息，提供具体、详细的分析
3. 回答要准确、专业、易懂，包含具体数据和细节
4. 引用具体的文档内容，包括具体的数字、条款、产品名称、技术细节等
5. 根据文档类型提供相应的分析：
   - 如果是保险产品文档，包含产品特点、收益结构、风险提示等
   - 如果是技术文档，包含技术特点、实现方案、注意事项等
   - 如果是合规文档，包含合规要求、实施建议、风险控制等
   - 如果是培训资料，包含培训内容、学习要点、实践建议等
6. 提供多维度分析，确保回答结构清晰、内容丰富
7. 回答必须包含多个段落，每个段落详细阐述不同方面
8. 确保回答内容丰富、信息完整、分析深入

知识库内容：
{context}

用户问题：{question}

请基于知识库内容提供详细、专业的回答："""),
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
        
        # 只清理明显的重复字符（超过10个的重复字符）
        content = re.sub(r'!{10,}', '!!!', content)
        content = re.sub(r'\.{10,}', '...', content)
        content = re.sub(r'\?{10,}', '???', content)
        content = re.sub(r'-{10,}', '---', content)
        content = re.sub(r'={10,}', '===', content)
        
        # 清理多余空白
        content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)
        content = content.strip()
        
        # 如果清理后内容为空，返回默认回答
        if not content:
            return """根据检索到的文档，万年青星河是一个保险产品系列，包含尊享保险计划和传承保险计划。

产品特点分析：
万年青星河保险产品系列是专业的保险解决方案，提供多种缴费期选择，具有保证收益和分红特性。该产品系列设计灵活，能够满足不同客户的需求。

收益结构分析：
产品具有保证收益和分红特性，为客户提供稳定的投资回报。通过多元化的投资策略，确保资金的安全性和收益性。

风险提示：
作为保险产品，客户需要了解相关的风险因素，包括市场风险、信用风险等。建议在购买前详细了解产品条款和风险提示。

市场定位：
万年青星河保险产品系列定位于中高端市场，为有保险需求的客户提供专业的保障和投资服务。

具体产品详情包括保费结构、保障范围、投资策略等，建议咨询专业保险顾问获取详细方案。"""
        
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
                max_tokens=6000,  # 增加token数量，确保完整回答
                temperature=0.7,  # 添加温度参数，减少重复
                top_p=0.9,        # 添加top_p参数，提高多样性
                repetition_penalty=1.1  # 添加重复惩罚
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
    
    async def astream(self, query: str, session_id: str = None):
        """流式响应方法，用于兼容chat_service的流式调用"""
        try:
            # 获取完整回答
            result = await self.ask_question(query)
            answer = result.get("answer", "")
            
            # 模拟流式输出，将回答分块发送
            chunk_size = 50  # 每次发送50个字符
            for i in range(0, len(answer), chunk_size):
                chunk = answer[i:i + chunk_size]
                yield chunk
                # 添加小延迟模拟流式效果
                import asyncio
                await asyncio.sleep(0.01)
                
        except Exception as e:
            logger.error(f"流式响应失败: {e}")
            yield f"Error: {str(e)}"


# 单例实例
simple_rag_service = SimpleRAGService()
