"""
重排序服务 - 集成Qwen3-Reranker-8B模型
"""

import logging
import httpx
import asyncio
from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel
from app.core.config import settings

logger = logging.getLogger(__name__)


class RerankRequest(BaseModel):
    """重排序请求模型"""
    query: str
    documents: List[str]
    top_k: Optional[int] = None
    normalize_scores: bool = True


class RerankResponse(BaseModel):
    """重排序响应模型"""
    reranked_documents: List[str]
    scores: List[float]
    indices: List[int]
    processing_time_ms: float
    model_used: str
    is_cached: bool = False


class RerankingService:
<<<<<<< HEAD
    """重排序服务 - 使用Qwen3-Reranker-8B模型"""
    
    def __init__(self):
        self.api_base = "http://localhost:8012/v1"
        self.api_key = "123456"
        self.model_name = "Qwen3-Reranker-8B"
=======
    """重排序服务 - 使用本地Qwen3-Reranker-8B模型 (端口 8012)"""
    
    def __init__(self):
        # 使用RAG配置中的Reranking服务地址
        from app.core.rag_config import rag_config
        self.api_base = rag_config.reranking_api_base
        self.api_key = rag_config.reranking_api_key
        self.model_name = rag_config.reranking_model
>>>>>>> archive
        self.timeout = 30.0
        self.max_retries = 3
        self._client = None
        
        # 性能统计
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "total_time": 0.0,
            "avg_response_time": 0.0
        }
    
    async def _get_client(self) -> httpx.AsyncClient:
        """获取HTTP客户端"""
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=self.timeout,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
            )
        return self._client
    
    async def close(self):
        """关闭HTTP客户端"""
        if self._client:
            await self._client.aclose()
            self._client = None
    
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            client = await self._get_client()
            response = await client.get(f"{self.api_base}/models")
            
            if response.status_code == 200:
                models = response.json()
                model_available = any(
                    model["id"] == self.model_name 
                    for model in models.get("data", [])
                )
                
                return {
                    "status": "healthy" if model_available else "unhealthy",
                    "model_available": model_available,
                    "models": models.get("data", []),
                    "response_time_ms": response.elapsed.total_seconds() * 1000
                }
            else:
                return {
                    "status": "unhealthy",
                    "error": f"HTTP {response.status_code}",
                    "response_time_ms": response.elapsed.total_seconds() * 1000
                }
                
        except Exception as e:
            logger.error(f"重排序服务健康检查失败: {e}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "response_time_ms": 0.0
            }
    
    async def rerank_documents(
        self,
        query: str,
        documents: List[str],
        top_k: Optional[int] = None,
        normalize_scores: bool = True
    ) -> RerankResponse:
        """
        重排序文档
        
        Args:
            query: 查询文本
            documents: 文档列表
            top_k: 返回的文档数量
            normalize_scores: 是否标准化分数
            
        Returns:
            RerankResponse: 重排序结果
        """
        start_time = asyncio.get_event_loop().time()
        self.stats["total_requests"] += 1
        
        try:
            if not documents:
                return RerankResponse(
                    reranked_documents=[],
                    scores=[],
                    indices=[],
                    processing_time_ms=0.0,
                    model_used=self.model_name
                )
            
            # 如果没有指定top_k，使用所有文档
            if top_k is None:
                top_k = len(documents)
            
            # 准备请求数据
            request_data = {
                "model": self.model_name,
                "query": query,
                "documents": documents,
                "top_k": min(top_k, len(documents)),
                "normalize_scores": normalize_scores
            }
            
            # 发送重排序请求
            client = await self._get_client()
            response = await client.post(
                f"{self.api_base}/rerank",
                json=request_data
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # 解析响应
                reranked_docs = []
                scores = []
                indices = []
                
                for item in result.get("results", []):
                    if "document" in item and "relevance_score" in item and "index" in item:
                        reranked_docs.append(item["document"]["text"])
                        scores.append(item["relevance_score"])
                        indices.append(item["index"])
                
                processing_time = (asyncio.get_event_loop().time() - start_time) * 1000
                
                # 更新统计
                self.stats["successful_requests"] += 1
                self.stats["total_time"] += processing_time
                self.stats["avg_response_time"] = (
                    self.stats["total_time"] / self.stats["successful_requests"]
                )
                
                logger.info(f"重排序完成: {len(documents)}个文档 -> {len(reranked_docs)}个结果, {processing_time:.2f}ms")
                
                return RerankResponse(
                    reranked_documents=reranked_docs,
                    scores=scores,
                    indices=indices,
                    processing_time_ms=processing_time,
                    model_used=self.model_name
                )
            else:
                error_msg = f"重排序请求失败: HTTP {response.status_code}"
                logger.error(error_msg)
                self.stats["failed_requests"] += 1
                
                # 返回原始文档作为fallback
                return RerankResponse(
                    reranked_documents=documents[:top_k],
                    scores=[1.0] * min(top_k, len(documents)),
                    indices=list(range(min(top_k, len(documents)))),
                    processing_time_ms=(asyncio.get_event_loop().time() - start_time) * 1000,
                    model_used=self.model_name
                )
                
        except Exception as e:
            logger.error(f"重排序服务异常: {e}")
            self.stats["failed_requests"] += 1
            
            # 返回原始文档作为fallback
            return RerankResponse(
                reranked_documents=documents[:top_k] if top_k else documents,
                scores=[1.0] * min(top_k or len(documents), len(documents)),
                indices=list(range(min(top_k or len(documents), len(documents)))),
                processing_time_ms=(asyncio.get_event_loop().time() - start_time) * 1000,
                model_used=self.model_name
            )
    
    async def batch_rerank(
        self,
        queries: List[str],
        documents_list: List[List[str]],
        top_k: Optional[int] = None,
        normalize_scores: bool = True
    ) -> List[RerankResponse]:
        """
        批量重排序
        
        Args:
            queries: 查询列表
            documents_list: 文档列表的列表
            top_k: 返回的文档数量
            normalize_scores: 是否标准化分数
            
        Returns:
            List[RerankResponse]: 重排序结果列表
        """
        if len(queries) != len(documents_list):
            raise ValueError("查询数量和文档列表数量不匹配")
        
        # 并发执行重排序
        tasks = [
            self.rerank_documents(query, docs, top_k, normalize_scores)
            for query, docs in zip(queries, documents_list)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理异常结果
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"批量重排序第{i}个任务失败: {result}")
                # 返回fallback结果
                docs = documents_list[i]
                processed_results.append(RerankResponse(
                    reranked_documents=docs[:top_k] if top_k else docs,
                    scores=[1.0] * min(top_k or len(docs), len(docs)),
                    indices=list(range(min(top_k or len(docs), len(docs)))),
                    processing_time_ms=0.0,
                    model_used=self.model_name
                ))
            else:
                processed_results.append(result)
        
        return processed_results
    
    def get_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        return {
            **self.stats,
            "success_rate": (
                self.stats["successful_requests"] / max(1, self.stats["total_requests"])
            ) * 100
        }
    
    def reset_stats(self):
        """重置统计"""
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "total_time": 0.0,
            "avg_response_time": 0.0
        }


# 全局重排序服务实例
reranking_service = RerankingService()
