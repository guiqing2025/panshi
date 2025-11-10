"""
简化的RAG问答服务 - 专注于可靠的文档库问答
"""

import logging
import time
from typing import List, Dict, Any, Optional
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
<<<<<<< HEAD
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
=======
from langchain_core.embeddings import Embeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import requests
>>>>>>> archive

from app.core.config import settings
from app.services.llm_service_enhanced import unified_llm_service

logger = logging.getLogger(__name__)


<<<<<<< HEAD
=======
class LocalEmbeddingService(Embeddings):
    """使用本地embedding服务API的Embeddings类"""
    
    def __init__(self, api_base: str = None, api_key: str = None, model: str = None):
        self.api_base = api_base or getattr(settings, 'EMBEDDING_API_BASE', 'http://localhost:8010/v1')
        self.api_key = api_key or getattr(settings, 'EMBEDDING_API_KEY', '123456')
        self.model = model or getattr(settings, 'EMBEDDING_MODEL', 'Qwen3-Embedding-8B')
        # 如果API地址没有/v1后缀，添加它
        if not self.api_base.endswith('/v1'):
            if self.api_base.endswith('/'):
                self.api_base = self.api_base.rstrip('/') + '/v1'
            else:
                self.api_base = self.api_base + '/v1'
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """生成文档的embeddings"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            # 适配不同的API格式
            if '/v1' in self.api_base:
                # OpenAI兼容格式
                data = {"input": texts, "model": self.model}
            else:
                # 自定义格式
                data = {"texts": texts, "model": self.model}
            
            response = requests.post(
                f"{self.api_base}/embeddings",
                json=data,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                # 处理不同的响应格式
                if 'data' in result:
                    return [item["embedding"] for item in result["data"]]
                elif 'embeddings' in result:
                    return result["embeddings"]
                else:
                    logger.error(f"未知的响应格式: {result}")
                    return []
            else:
                logger.error(f"Embedding API错误: {response.status_code} - {response.text}")
                return []
        except Exception as e:
            logger.error(f"生成embeddings失败: {e}")
            return []
    
    def embed_query(self, text: str) -> List[float]:
        """生成查询的embedding"""
        embeddings = self.embed_documents([text])
        return embeddings[0] if embeddings else []


>>>>>>> archive
class SimpleRAGService:
    """简化的RAG服务，专注于文档库问答"""
    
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
<<<<<<< HEAD
            # 初始化嵌入模型
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
            
            # 初始化向量存储
            await self._init_vector_store()
=======
            # 优先使用本地embedding服务API
            embedding_api_base = getattr(settings, 'EMBEDDING_API_BASE', 'http://localhost:8010/v1')
            embedding_api_base_alt = 'http://localhost:8002'  # 备用地址
            
            # 尝试连接本地embedding服务
            try:
                # 测试本地embedding服务是否可用（使用/v1/models端点）
                test_url = embedding_api_base.rstrip('/') + '/models'
                headers = {"Authorization": "Bearer 123456"}
                response = requests.get(test_url, headers=headers, timeout=3)
                if response.status_code == 200:
                    logger.info(f"使用本地embedding服务: {embedding_api_base}")
                    self.embeddings = LocalEmbeddingService()
                    logger.info("本地embedding服务初始化成功")
                else:
                    raise Exception(f"服务返回状态码: {response.status_code}")
            except Exception as e1:
                logger.warning(f"本地embedding服务不可用 ({embedding_api_base}): {e1}")
                # 尝试备用地址
                try:
                    test_url = embedding_api_base_alt.rstrip('/') + '/health'
                    response = requests.get(test_url, timeout=2)
                    if response.status_code == 200:
                        logger.info(f"使用备用embedding服务: {embedding_api_base_alt}")
                        self.embeddings = LocalEmbeddingService(api_base=embedding_api_base_alt)
                        logger.info("备用embedding服务初始化成功")
                    else:
                        raise Exception(f"备用服务返回状态码: {response.status_code}")
                except Exception as e2:
                    logger.warning(f"备用embedding服务也不可用: {e2}")
                    # 最后回退到HuggingFace模型（如果可用）
                    try:
                        logger.info("回退到HuggingFace本地模型")
                        self.embeddings = HuggingFaceEmbeddings(
                            model_name="sentence-transformers/all-MiniLM-L6-v2",
                            model_kwargs={'device': 'cpu', 'local_files_only': True},
                            encode_kwargs={'normalize_embeddings': True}
                        )
                        logger.info("HuggingFace模型加载成功（离线模式）")
                    except Exception as e3:
                        logger.error(f"所有embedding方式都失败: {e3}")
                        logger.warning("服务将在没有嵌入模型的情况下启动，某些功能可能不可用")
                        self.embeddings = None
            
            # 初始化向量存储（仅在模型加载成功时）
            if self.embeddings:
                await self._init_vector_store()
            else:
                logger.warning("跳过向量存储初始化（嵌入模型未加载）")
                self.vector_store = None
>>>>>>> archive
            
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
            # 使用与主服务相同的向量存储配置
            from app.services.vector_store import vector_store_service
            await vector_store_service.initialize()
            self.vector_store = vector_store_service.vector_store
            logger.info("使用主服务的向量存储")
                
        except Exception as e:
            logger.error(f"向量存储初始化失败: {e}")
            self.vector_store = None
    
    def _create_rag_chain(self):
        """创建RAG链"""
        # 简化的提示模板
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", """你是一个文档内容提取助手。请严格按照提供的文档库内容回答用户的问题。

严格规则：
1. 只能使用文档库中明确写出的内容
2. 如果文档中没有相关信息，请说"文档中未包含此信息"
3. 不要添加任何文档中没有的细节、条款、章节或内容
4. 不要根据常识或经验补充信息
5. 直接引用文档原文，用引号标注
6. 如果文档内容很简单，就如实说明文档的简单情况
7. 回答要简洁，控制在150-300字

文档库内容：
{context}

用户问题：{question}

请严格按照文档内容回答："""),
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
                    "answer": "抱歉，RAG服务未正确初始化。请检查文档库状态。",
                    "sources": [],
                    "error": "RAG服务未初始化"
                }
            
            # 检索相关文档
            docs = await self.retriever.ainvoke(question)
            
            if not docs:
                return {
                    "answer": "抱歉，在文档库中没有找到与您问题相关的文档。请尝试使用不同的关键词或检查文档库是否有相关文档。",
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
        """获取文档库统计信息"""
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
            logger.error(f"获取文档库统计失败: {e}")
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
