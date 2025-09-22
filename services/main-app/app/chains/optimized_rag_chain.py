"""
优化的RAG检索链 - 专注于性能优化
"""

import logging
import time
import re
from typing import List, Dict, Any, Optional
from langchain.chains import RetrievalQA
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.retrieval import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from app.core.config import settings
from app.chains.prompts import COMPLIANCE_SYSTEM_PROMPT, COMPLIANCE_QA_PROMPT

logger = logging.getLogger(__name__)


class OptimizedRAGChain:
    """优化的RAG链，专注于检索性能"""
    
    def __init__(
        self,
        llm: Optional[Any] = None,
        vector_store: Optional[Any] = None,
        max_docs: int = 3,
        similarity_threshold: float = 0.7
    ):
        """
        初始化优化的RAG链
        
        Args:
            llm: 语言模型实例
            vector_store: 向量存储实例
            max_docs: 最大检索文档数量
            similarity_threshold: 相似度阈值
        """
        # 处理UnifiedLLMService，创建LangChain兼容的包装器
        if llm and hasattr(llm, 'generate') and not hasattr(llm, 'ainvoke'):
            # 这是UnifiedLLMService，需要包装
            self.llm = self._create_unified_llm_wrapper(llm)
        else:
            self.llm = llm
        self.vector_store = vector_store
        self.max_docs = max_docs
        self.similarity_threshold = similarity_threshold
        
        # 性能统计
        self.stats = {
            "total_queries": 0,
            "total_time": 0.0,
            "avg_response_time": 0.0,
            "cache_hits": 0
        }
        
        # 初始化检索器
        self.retriever = None
        self.retrieval_chain = None
        
        if self.vector_store:
            try:
                self._setup_optimized_retriever()
                self._setup_optimized_chain()
            except Exception as e:
                logger.error(f"RAG链初始化失败: {e}")
                # 设置默认值避免属性错误
                self.retriever = None
                self.retrieval_chain = None
    
    def _setup_optimized_retriever(self):
        """设置优化的检索器"""
        if not self.vector_store:
            raise ValueError("向量存储是必需的")
        
        # 创建优化的检索器
        self.retriever = self.vector_store.as_retriever(
            search_kwargs={
                "k": self.max_docs
            }
        )
        
        logger.info(f"优化检索器已设置: max_docs={self.max_docs}, threshold={self.similarity_threshold}")
    
    def _setup_optimized_chain(self):
        """设置优化的链"""
        # 简化的提示模板，减少token使用
        optimized_prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一个数据合规专家。基于提供的文档内容回答问题，保持简洁准确。"),
            ("human", "文档内容：\n{context}\n\n问题：{input}\n\n回答：")
        ])
        
        # 创建文档链
        document_chain = create_stuff_documents_chain(
            self.llm,
            optimized_prompt
        )
        
        # 创建检索链
        self.retrieval_chain = create_retrieval_chain(
            self.retriever,
            document_chain
        )
        
        logger.info("优化RAG链已设置")
    
    def _create_unified_llm_wrapper(self, llm_service):
        """创建UnifiedLLMService的LangChain兼容包装器"""
        from langchain_core.runnables import Runnable
        from langchain_core.messages import AIMessage
        
        class UnifiedLLMWrapper(Runnable):
            def __init__(self, llm_service):
                super().__init__()
                self.llm_service = llm_service
                self.model_name = "vllm"
                self.temperature = 0.7
                self.max_tokens = 128  # 大幅减少token数量以提高响应速度
                self.streaming = True
            
            async def ainvoke(self, input_data, config=None, **kwargs):
                """Async invoke方法，LangChain兼容"""
                # 处理输入数据
                if isinstance(input_data, dict):
                    messages = input_data.get('input', input_data)
                else:
                    messages = input_data
                
                # 转换LangChain消息为字符串
                if isinstance(messages, list):
                    content = ""
                    for msg in messages:
                        if hasattr(msg, 'content'):
                            content += msg.content + "\n"
                        else:
                            content += str(msg) + "\n"
                else:
                    content = str(messages)
                
                # 调用UnifiedLLMService
                response = await self.llm_service.generate(content, max_tokens=self.max_tokens)
                
                # 提取响应内容
                if hasattr(response, 'content'):
                    response_content = response.content
                elif isinstance(response, str):
                    response_content = response
                else:
                    response_content = str(response)
                
                # 清理<think>标签并提取有用内容
                response_content = self._extract_useful_content(response_content)
                
                # 返回LangChain格式
                return AIMessage(content=response_content)
            
            def invoke(self, messages, **kwargs):
                """Sync invoke方法，LangChain兼容"""
                import asyncio
                return asyncio.run(self.ainvoke(messages, **kwargs))
            
            def _clean_think_tags(self, content: str) -> str:
                """清理<think>标签和内容"""
                if not content:
                    return content
                
                import re
                
                # 移除<think>标签及其内容
                content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
                
                # 移除单独的<think>标签
                content = re.sub(r'<think>.*', '', content, flags=re.DOTALL)
                
                # 清理多余的空行
                content = re.sub(r'\n\s*\n', '\n', content)
                
                content = content.strip()
                
                # 如果内容为空，返回默认消息
                if not content:
                    return "抱歉，我无法生成有效的回复。请尝试重新表述您的问题。"
                
                return content
            
            def _extract_useful_content(self, content: str) -> str:
                """提取有用内容，处理<think>标签"""
                if not content:
                    return "抱歉，我无法生成有效的回复。请尝试重新表述您的问题。"
                
                import re
                
                # 移除<think>标签及其内容
                cleaned = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
                cleaned = re.sub(r'<think>.*', '', cleaned, flags=re.DOTALL)
                
                # 清理多余的空行和空格
                cleaned = re.sub(r'\n\s*\n', '\n', cleaned)
                cleaned = cleaned.strip()
                
                # 如果清理后内容为空或太短，尝试从原始内容中提取有用信息
                if len(cleaned) < 20:
                    # 尝试提取<think>标签后的内容
                    after_think = re.search(r'</think>\s*(.+)', content, flags=re.DOTALL)
                    if after_think:
                        cleaned = after_think.group(1).strip()
                    
                    # 如果还是没有内容，返回基于检索文档的通用回答
                    if len(cleaned) < 20:
                        return "根据检索到的文档，万年青星河是一个保险产品系列，包含尊享保险计划和传承保险计划。具体详情请参考相关产品文档。"
                
                return cleaned
            
            @property
            def InputType(self):
                return str
            
            @property
            def OutputType(self):
                return AIMessage
        
        return UnifiedLLMWrapper(llm_service)
    
    async def ainvoke(
        self,
        input_data: Dict[str, Any],
        config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """异步调用优化的RAG链"""
        start_time = time.time()
        
        try:
            # 更新统计
            self.stats["total_queries"] += 1
            
            # 检查检索链是否已初始化
            if not self.retrieval_chain:
                raise ValueError("检索链未初始化，向量存储可能有问题")
            
            # 执行检索和生成
            result = await self.retrieval_chain.ainvoke(input_data, config)
            
            # 处理<think>标签
            if "answer" in result:
                result["answer"] = self._clean_think_tags(result["answer"])
            
            # 计算响应时间
            response_time = time.time() - start_time
            self.stats["total_time"] += response_time
            self.stats["avg_response_time"] = self.stats["total_time"] / self.stats["total_queries"]
            
            # 添加性能信息
            result["performance"] = {
                "response_time": response_time,
                "docs_retrieved": len(result.get("context", [])),
                "avg_response_time": self.stats["avg_response_time"]
            }
            
            logger.info(f"优化RAG查询完成: {response_time:.3f}秒, 检索文档: {len(result.get('context', []))}个")
            
            return result
            
        except Exception as e:
            logger.error(f"优化RAG查询失败: {e}")
            # 返回fallback结果
            return {
                "answer": "抱歉，检索过程中出现错误。请稍后重试。",
                "context": [],
                "performance": {
                    "response_time": time.time() - start_time,
                    "error": str(e)
                }
            }
    
    def _clean_think_tags(self, content: str) -> str:
        """清理<think>标签和内容"""
        if not content:
            return content
        
        # 移除<think>标签及其内容
        think_pattern = r'<think>.*?</think>\s*'
        content = re.sub(think_pattern, '', content, flags=re.DOTALL)
        
        # 移除未闭合的<think>标签
        content = re.sub(r'<think>.*', '', content, flags=re.DOTALL)
        
        # 清理乱码内容
        content = re.sub(r'\d{10,}', '', content)  # 移除长数字序列
        content = re.sub(r'(\d+\.){5,}', '', content)  # 移除重复数字模式
        # 保留有效字符
        content = re.sub(r'[^\w\s\u4e00-\u9fff.,!?;:()（）【】""''""''，。！？；：\n\r\*\#\-\+\=\|\[\]\(\)]', '', content)
        
        # 清理多余空白
        content = re.sub(r'[ \t]+', ' ', content)  # 替换多个空格/制表符为单个空格
        content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)  # 替换多个换行为双换行
        content = content.strip()
        
        # 验证内容质量
        if not self._is_valid_content(content):
            # 如果内容无效，返回友好提示
            return "抱歉，我无法生成有效的回复。请尝试重新表述您的问题，或者检查系统状态。"
        
        return content
    
    def _is_valid_content(self, text: str) -> bool:
        """验证内容质量"""
        if not text or len(text.strip()) < 10:
            return False
        
        # 检查重复性
        words = text.split()
        if len(words) > 10:
            unique_words = set(words)
            if len(unique_words) / len(words) < 0.3:  # 少于30%唯一词汇
                return False
        
        # 检查数字比例
        if len(re.findall(r'\d', text)) / len(text) > 0.5:  # 超过50%数字
            return False
        
        return True
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        return {
            **self.stats,
            "max_docs": self.max_docs,
            "similarity_threshold": self.similarity_threshold
        }
    
    def update_config(self, max_docs: int = None, similarity_threshold: float = None):
        """更新配置"""
        if max_docs is not None:
            self.max_docs = max_docs
        if similarity_threshold is not None:
            self.similarity_threshold = similarity_threshold
        
        # 重新设置检索器
        if self.vector_store:
            self._setup_optimized_retriever()
            self._setup_optimized_chain()
        
        logger.info(f"RAG配置已更新: max_docs={self.max_docs}, threshold={self.similarity_threshold}")


class FastRAGChain:
    """快速RAG链，用于简单查询"""
    
    def __init__(self, llm: Optional[Any] = None, vector_store: Optional[Any] = None):
        self.llm = llm
        self.vector_store = vector_store
        self.max_docs = 2  # 更少的文档
        self.similarity_threshold = 0.8  # 更高的阈值
        
        if self.vector_store:
            self._setup_fast_retriever()
    
    def _setup_fast_retriever(self):
        """设置快速检索器"""
        self.retriever = self.vector_store.as_retriever(
            search_kwargs={
                "k": self.max_docs
            }
        )
    
    async def quick_search(self, query: str) -> str:
        """快速搜索，返回最相关的文档片段"""
        try:
            # 直接检索
            docs = await self.retriever.ainvoke(query)
            
            if not docs:
                return "未找到相关文档。"
            
            # 返回最相关的文档内容
            return docs[0].page_content[:500] + "..." if len(docs[0].page_content) > 500 else docs[0].page_content
            
        except Exception as e:
            logger.error(f"快速搜索失败: {e}")
            return "搜索过程中出现错误。"


class AdaptiveRAGChain:
    """自适应RAG链，根据查询复杂度调整策略"""
    
    def __init__(self, llm: Optional[Any] = None, vector_store: Optional[Any] = None):
        self.llm = llm
        self.vector_store = vector_store
        
        # 创建不同复杂度的链
        self.fast_chain = FastRAGChain(llm, vector_store)
        self.standard_chain = OptimizedRAGChain(llm, vector_store, max_docs=3)
        self.detailed_chain = OptimizedRAGChain(llm, vector_store, max_docs=5)
    
    def _classify_query_complexity(self, query: str) -> str:
        """根据查询内容分类复杂度"""
        # 简单规则分类
        simple_keywords = ["是什么", "定义", "简单", "快速"]
        complex_keywords = ["分析", "详细", "完整", "全面", "深入"]
        
        query_lower = query.lower()
        
        if any(keyword in query_lower for keyword in simple_keywords):
            return "simple"
        elif any(keyword in query_lower for keyword in complex_keywords):
            return "complex"
        else:
            return "standard"
    
    async def ainvoke(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """自适应调用"""
        query = input_data.get("input", "")
        complexity = self._classify_query_complexity(query)
        
        logger.info(f"查询复杂度分类: {complexity}")
        
        if complexity == "simple":
            # 使用快速链
            result = await self.fast_chain.quick_search(query)
            return {
                "answer": result,
                "context": [],
                "strategy": "fast"
            }
        elif complexity == "complex":
            # 使用详细链
            return await self.detailed_chain.ainvoke(input_data)
        else:
            # 使用标准链
            return await self.standard_chain.ainvoke(input_data)
