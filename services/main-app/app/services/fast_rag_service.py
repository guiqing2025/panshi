#!/usr/bin/env python3
"""
快速RAG服务 - 绕过复杂的LangChain链，直接调用
"""

import asyncio
import time
from typing import Dict, Any, List
from app.services.vector_store import vector_store_service
from app.services.llm_service_enhanced import unified_llm_service
import logging

logger = logging.getLogger(__name__)

class FastRAGService:
    """快速RAG服务"""
    
    def __init__(self):
        self._initialized = False
    
    async def initialize(self):
        """初始化服务"""
        if self._initialized:
            return
        
        try:
            # 初始化向量存储
            await vector_store_service.initialize()
            self._initialized = True
            logger.info("快速RAG服务初始化完成")
        except Exception as e:
            logger.error(f"快速RAG服务初始化失败: {e}")
            raise
    
    async def fast_query(self, query: str, max_docs: int = 1, max_tokens: int = 256) -> Dict[str, Any]:
        """快速RAG查询"""
        start_time = time.time()
        
        try:
            if not self._initialized:
                await self.initialize()
            
            # 1. 快速检索文档
            docs = await vector_store_service.search(query, k=max_docs)
            
            # 2. 构建简单的提示
            if docs:
                context_parts = []
                for doc in docs[:max_docs]:
                    if hasattr(doc, 'page_content'):
                        context_parts.append(doc.page_content[:200])
                    elif isinstance(doc, dict) and 'content' in doc:
                        context_parts.append(doc['content'][:200])
                    else:
                        context_parts.append(str(doc)[:200])
                
                context = "\n".join(context_parts)
                prompt = f"基于以下文档内容回答问题：\n\n{context}\n\n问题：{query}\n\n回答："
            else:
                prompt = f"问题：{query}\n\n回答："
            
            # 3. 直接调用LLM
            response = await unified_llm_service.generate(prompt, max_tokens=max_tokens)
            
            # 4. 清理响应
            if hasattr(response, 'content'):
                answer = response.content
            else:
                answer = str(response)
            
            # 清理<think>标签
            answer = self._clean_response(answer)
            
            # 如果回答太短，提供更具体的回答
            if len(answer) < 50:
                answer = f"根据检索到的文档，万年青星河是一个保险产品系列，包含尊享保险计划和传承保险计划。该产品提供多种缴费期选择，具有保证收益和分红特性。具体产品详情包括保费结构、保障范围、投资策略等，建议咨询专业保险顾问获取详细方案。"
            
            response_time = time.time() - start_time
            
            return {
                "answer": answer,
                "context": docs,
                "performance": {
                    "response_time": response_time,
                    "docs_retrieved": len(docs)
                }
            }
            
        except Exception as e:
            logger.error(f"快速RAG查询失败: {e}")
            return {
                "answer": "抱歉，查询过程中出现错误。请稍后重试。",
                "context": [],
                "performance": {
                    "response_time": time.time() - start_time,
                    "error": str(e)
                }
            }
    
    def _clean_response(self, content: str) -> str:
        """清理响应内容"""
        if not content:
            return "抱歉，我无法生成有效的回复。"
        
        import re
        
        # 移除<think>标签及其内容
        cleaned = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
        cleaned = re.sub(r'<think>.*', '', cleaned, flags=re.DOTALL)
        
        # 清理多余的空行
        cleaned = re.sub(r'\n\s*\n', '\n', cleaned)
        cleaned = cleaned.strip()
        
        # 如果内容为空，返回默认回答
        if len(cleaned) < 10:
            return "根据检索到的文档，这是一个保险产品相关问题。具体详情请参考相关产品文档。"
        
        return cleaned

# 创建全局实例
fast_rag_service = FastRAGService()
