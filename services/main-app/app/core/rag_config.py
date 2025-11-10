"""
RAG系统配置管理
集中管理所有RAG相关的配置
"""

from typing import Optional
from pydantic import Field
from app.core.config import settings


class RAGConfig:
    """RAG系统配置类"""
    
    # ========== Embedding配置 ==========
    embedding_api_base: str = Field(
        default="http://localhost:8010/v1",
        env="EMBEDDING_API_BASE"
    )
    embedding_api_key: str = Field(
        default="123456",
        env="EMBEDDING_API_KEY"
    )
    embedding_model: str = Field(
        default="Qwen3-Embedding-8B",
        env="EMBEDDING_MODEL"
    )
    
    # ========== Reranking配置 ==========
    reranking_api_base: str = Field(
        default="http://localhost:8012/v1",
        env="RERANKING_API_BASE"
    )
    reranking_api_key: str = Field(
        default="123456",
        env="RERANKING_API_KEY"
    )
    reranking_model: str = Field(
        default="Qwen3-Reranker-8B",
        env="RERANKING_MODEL"
    )
    
    # ========== LLM配置 ==========
    llm_api_base: str = Field(
        default="http://localhost:8001/v1",
        env="LLM_BASE_URL"
    )
    llm_api_key: str = Field(
        default="123456",
        env="LLM_API_KEY"
    )
    llm_model: str = Field(
        default="vllm",
        env="LLM_MODEL"
    )
    llm_temperature: float = Field(
        default=0.7,
        env="LLM_TEMPERATURE"
    )
    llm_max_tokens: int = Field(
        default=2048,
        env="LLM_MAX_TOKENS"
    )
    
    # ========== 检索配置 ==========
    initial_k: int = Field(
        default=20,
        description="Embedding检索的初始文档数量"
    )
    rerank_k: int = Field(
        default=5,
        description="Reranking后保留的文档数量"
    )
    similarity_threshold: float = Field(
        default=0.7,
        description="向量相似度阈值"
    )
    
    # ========== 上下文配置 ==========
    max_context_tokens: int = Field(
        default=4000,
        description="最大上下文token数"
    )
    max_segment_tokens: int = Field(
        default=1000,
        description="单个文档片段最大token数"
    )
    
    def __init__(self, **kwargs):
        """初始化配置，支持从settings和环境变量获取"""
        # 从settings获取配置
        self.embedding_api_base = kwargs.get(
            'embedding_api_base',
            getattr(settings, 'EMBEDDING_API_BASE', 'http://localhost:8010/v1')
        )
        self.embedding_api_key = kwargs.get(
            'embedding_api_key',
            getattr(settings, 'EMBEDDING_API_KEY', '123456')
        )
        self.embedding_model = kwargs.get(
            'embedding_model',
            getattr(settings, 'EMBEDDING_MODEL', 'Qwen3-Embedding-8B')
        )
        
        self.reranking_api_base = kwargs.get(
            'reranking_api_base',
            getattr(settings, 'RERANKING_API_BASE', 'http://localhost:8012/v1')
        )
        self.reranking_api_key = kwargs.get(
            'reranking_api_key',
            getattr(settings, 'RERANKING_API_KEY', '123456')
        )
        self.reranking_model = kwargs.get(
            'reranking_model',
            getattr(settings, 'RERANKING_MODEL', 'Qwen3-Reranker-8B')
        )
        
        self.llm_api_base = kwargs.get(
            'llm_api_base',
            getattr(settings, 'LLM_BASE_URL', 'http://localhost:8001/v1')
        )
        self.llm_api_key = kwargs.get(
            'llm_api_key',
            getattr(settings, 'LLM_API_KEY', '123456')
        )
        self.llm_model = kwargs.get(
            'llm_model',
            getattr(settings, 'LLM_MODEL', 'vllm')
        )
        self.llm_temperature = kwargs.get(
            'llm_temperature',
            getattr(settings, 'LLM_TEMPERATURE', 0.7)
        )
        self.llm_max_tokens = kwargs.get(
            'llm_max_tokens',
            getattr(settings, 'LLM_MAX_TOKENS', 2048)
        )
        
        # 检索配置
        self.initial_k = kwargs.get('initial_k', 20)
        self.rerank_k = kwargs.get('rerank_k', 5)
        self.similarity_threshold = kwargs.get('similarity_threshold', 0.7)
        
        # 上下文配置
        self.max_context_tokens = kwargs.get('max_context_tokens', 4000)
        self.max_segment_tokens = kwargs.get('max_segment_tokens', 1000)
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'embedding': {
                'api_base': self.embedding_api_base,
                'api_key': self.embedding_api_key,
                'model': self.embedding_model
            },
            'reranking': {
                'api_base': self.reranking_api_base,
                'api_key': self.reranking_api_key,
                'model': self.reranking_model
            },
            'llm': {
                'api_base': self.llm_api_base,
                'api_key': self.llm_api_key,
                'model': self.llm_model,
                'temperature': self.llm_temperature,
                'max_tokens': self.llm_max_tokens
            },
            'retrieval': {
                'initial_k': self.initial_k,
                'rerank_k': self.rerank_k,
                'similarity_threshold': self.similarity_threshold
            },
            'context': {
                'max_context_tokens': self.max_context_tokens,
                'max_segment_tokens': self.max_segment_tokens
            }
        }


# 全局RAG配置实例
rag_config = RAGConfig()

