"""
Embedding service for managing text embeddings
优化为使用本地Embedding服务 (端口 8010)
"""

import logging
from typing import List, Optional, Dict, Any
import requests
from app.core.config import settings
from app.core.rag_config import rag_config

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for managing embedding operations - 使用本地Embedding服务"""
    
    def __init__(self):
        self._initialized = False
        # 使用RAG配置中的Embedding服务地址（默认8010）
        self.api_base = rag_config.embedding_api_base
        self.api_key = rag_config.embedding_api_key
        self.model = rag_config.embedding_model
    
    async def initialize(self):
        """Initialize the embedding service"""
        if not self._initialized:
            # 验证服务是否可用
            try:
                headers = {"Authorization": f"Bearer {self.api_key}"}
                response = requests.get(
                    f"{self.api_base}/models",
                    headers=headers,
                    timeout=5
                )
                if response.status_code == 200:
                    logger.info(f"Embedding服务初始化成功: {self.api_base} (模型: {self.model})")
                    self._initialized = True
                else:
                    logger.warning(f"Embedding服务响应异常: {response.status_code}")
                    self._initialized = True  # 仍然标记为已初始化，允许后续重试
            except Exception as e:
                logger.warning(f"Embedding服务健康检查失败: {e}，但将继续初始化")
                self._initialized = True
    
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts - 使用本地Embedding服务"""
        try:
<<<<<<< HEAD
            headers = {"Authorization": "Bearer 123456", "Content-Type": "application/json"}
            response = requests.post(
                f"{self.api_base}/embeddings",
                json={"input": texts, "model": "Qwen3-Embedding-8B"},
                headers=headers
=======
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            response = requests.post(
                f"{self.api_base}/embeddings",
                json={"input": texts, "model": self.model},
                headers=headers,
                timeout=30
>>>>>>> archive
            )
            if response.status_code == 200:
                data = response.json()
                return [item["embedding"] for item in data["data"]]
            else:
                logger.error(f"Embedding service error: {response.status_code} - {response.text}")
                return []
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            return []
    
    async def embed_query(self, text: str) -> Optional[List[float]]:
        """Generate embedding for a single query"""
        embeddings = await self.embed_texts([text])
        return embeddings[0] if embeddings else None
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get embedding service statistics"""
        try:
            # Use models endpoint to check if service is healthy
<<<<<<< HEAD
            headers = {"Authorization": "Bearer 123456"}
            response = requests.get(f"{self.api_base}/models", headers=headers)
=======
            headers = {"Authorization": f"Bearer {self.api_key}"}
            response = requests.get(
                f"{self.api_base}/models",
                headers=headers,
                timeout=5
            )
>>>>>>> archive
            if response.status_code == 200:
                return {"status": "healthy", "models": response.json()}
            else:
                return {"status": "error", "code": response.status_code}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    async def health_check(self) -> Dict[str, Any]:
        """Health check for the embedding service"""
        return await self.get_stats()
    
    async def close(self):
        """Close the embedding service"""
        logger.info("Closing embedding service")
        self._initialized = False


# Singleton instance
embedding_service = EmbeddingService()