"""
RAG第四阶段API端点 - 端到端流程集成
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import logging
import json

from app.services.rag_stage4_integration import (
    rag_stage4_integration_service,
    RAGStage4Config,
    RAGStage4Result,
    RAGStage4IntegrationService
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/rag-stage4", tags=["RAG Stage 4 Integration"])


class RAGStage4QueryRequest(BaseModel):
    """RAG第四阶段查询请求"""
    query: str = Field(..., description="用户查询", min_length=1, max_length=1000)
    user_id: Optional[str] = Field(None, description="用户ID")
    session_id: Optional[str] = Field(None, description="会话ID")
    stream: bool = Field(False, description="是否流式响应")
    config: Optional[Dict[str, Any]] = Field(None, description="自定义配置")


class RAGStage4ConfigRequest(BaseModel):
    """RAG第四阶段配置请求"""
    embedding_model: Optional[str] = Field(None, description="嵌入模型")
    embedding_api_base: Optional[str] = Field(None, description="嵌入API地址")
    reranking_model: Optional[str] = Field(None, description="重排序模型")
    reranking_api_base: Optional[str] = Field(None, description="重排序API地址")
    initial_k: Optional[int] = Field(None, description="初始检索文档数", ge=1, le=50)
    rerank_k: Optional[int] = Field(None, description="重排序后保留文档数", ge=1, le=20)
    similarity_threshold: Optional[float] = Field(None, description="相似度阈值", ge=0.0, le=1.0)
    max_context_tokens: Optional[int] = Field(None, description="最大上下文token数", ge=1000, le=8000)
    max_tokens: Optional[int] = Field(None, description="最大生成token数", ge=100, le=4096)
    temperature: Optional[float] = Field(None, description="生成温度", ge=0.0, le=2.0)


class RAGStage4Response(BaseModel):
    """RAG第四阶段响应"""
    success: bool
    response: str
    used_rag: bool
    processing_time: float
    stages_completed: List[str]
    metadata: Dict[str, Any]
    error: Optional[str] = None


async def get_rag_stage4_service():
    """获取RAG第四阶段服务实例"""
    return rag_stage4_integration_service


@router.post("/query", response_model=RAGStage4Response)
async def process_rag_stage4_query(
    request: RAGStage4QueryRequest,
    service: RAGStage4IntegrationService = Depends(get_rag_stage4_service)
):
    """
    处理RAG第四阶段查询 - 完整的端到端流程
    """
    try:
        logger.info(f"收到RAG第四阶段查询: {request.query[:100]}...")
        
        # 应用自定义配置
        if request.config:
            # 这里可以根据需要应用自定义配置
            pass
        
        # 处理查询
        result = await service.process_query(
            query=request.query,
            user_id=request.user_id,
            session_id=request.session_id,
            stream=request.stream
        )
        
        return RAGStage4Response(
            success=result.success,
            response=result.response,
            used_rag=result.used_rag,
            processing_time=result.processing_time,
            stages_completed=result.stages_completed,
            metadata=result.metadata,
            error=result.error
        )
        
    except Exception as e:
        logger.error(f"RAG第四阶段查询处理失败: {e}")
        raise HTTPException(status_code=500, detail=f"查询处理失败: {str(e)}")


@router.post("/query/stream")
async def process_rag_stage4_query_stream(
    request: RAGStage4QueryRequest,
    service: RAGStage4IntegrationService = Depends(get_rag_stage4_service)
):
    """
    处理RAG第四阶段查询 - 流式响应
    """
    try:
        logger.info(f"收到RAG第四阶段流式查询: {request.query[:100]}...")
        
        async def generate_stream():
            try:
                # 处理查询并生成流式响应
                result = await service.process_query(
                    query=request.query,
                    user_id=request.user_id,
                    session_id=request.session_id,
                    stream=True
                )
                
                if result.success:
                    # 发送流式响应
                    async for chunk in service._generate_streaming_response(
                        query=request.query,
                        context="",  # 这里需要从result中获取context
                        user_id=request.user_id,
                        session_id=request.session_id
                    ):
                        yield f"data: {json.dumps({'chunk': chunk})}\n\n"
                else:
                    yield f"data: {json.dumps({'error': result.error})}\n\n"
                    
            except Exception as e:
                logger.error(f"流式响应生成失败: {e}")
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/event-stream"
            }
        )
        
    except Exception as e:
        logger.error(f"RAG第四阶段流式查询处理失败: {e}")
        raise HTTPException(status_code=500, detail=f"流式查询处理失败: {str(e)}")


@router.get("/health")
async def rag_stage4_health_check(
    service: RAGStage4IntegrationService = Depends(get_rag_stage4_service)
):
    """
    RAG第四阶段健康检查
    """
    try:
        health_status = await service.health_check()
        return health_status
        
    except Exception as e:
        logger.error(f"RAG第四阶段健康检查失败: {e}")
        raise HTTPException(status_code=500, detail=f"健康检查失败: {str(e)}")


@router.get("/stats")
async def get_rag_stage4_stats(
    service: RAGStage4IntegrationService = Depends(get_rag_stage4_service)
):
    """
    获取RAG第四阶段性能统计
    """
    try:
        stats = await service.get_performance_stats()
        return stats
        
    except Exception as e:
        logger.error(f"获取RAG第四阶段统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取统计失败: {str(e)}")


@router.post("/config")
async def update_rag_stage4_config(
    request: RAGStage4ConfigRequest,
    service: RAGStage4IntegrationService = Depends(get_rag_stage4_service)
):
    """
    更新RAG第四阶段配置
    """
    try:
        # 创建新配置
        new_config = RAGStage4Config()
        
        # 应用更新的配置
        if request.embedding_model:
            new_config.embedding_model = request.embedding_model
        if request.embedding_api_base:
            new_config.embedding_api_base = request.embedding_api_base
        if request.reranking_model:
            new_config.reranking_model = request.reranking_model
        if request.reranking_api_base:
            new_config.reranking_api_base = request.reranking_api_base
        if request.initial_k:
            new_config.initial_k = request.initial_k
        if request.rerank_k:
            new_config.rerank_k = request.rerank_k
        if request.similarity_threshold:
            new_config.similarity_threshold = request.similarity_threshold
        if request.max_context_tokens:
            new_config.max_context_tokens = request.max_context_tokens
        if request.max_tokens:
            new_config.max_tokens = request.max_tokens
        if request.temperature:
            new_config.temperature = request.temperature
        
        # 更新服务配置
        service.config = new_config
        
        return {
            "success": True,
            "message": "配置更新成功",
            "config": {
                "embedding_model": new_config.embedding_model,
                "reranking_model": new_config.reranking_model,
                "initial_k": new_config.initial_k,
                "rerank_k": new_config.rerank_k,
                "similarity_threshold": new_config.similarity_threshold,
                "max_context_tokens": new_config.max_context_tokens,
                "max_tokens": new_config.max_tokens,
                "temperature": new_config.temperature
            }
        }
        
    except Exception as e:
        logger.error(f"更新RAG第四阶段配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"配置更新失败: {str(e)}")


@router.get("/config")
async def get_rag_stage4_config(
    service: RAGStage4IntegrationService = Depends(get_rag_stage4_service)
):
    """
    获取RAG第四阶段当前配置
    """
    try:
        config = service.config
        return {
            "embedding_model": config.embedding_model,
            "embedding_api_base": config.embedding_api_base,
            "reranking_model": config.reranking_model,
            "reranking_api_base": config.reranking_api_base,
            "initial_k": config.initial_k,
            "rerank_k": config.rerank_k,
            "similarity_threshold": config.similarity_threshold,
            "max_context_tokens": config.max_context_tokens,
            "max_tokens": config.max_tokens,
            "temperature": config.temperature
        }
        
    except Exception as e:
        logger.error(f"获取RAG第四阶段配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取配置失败: {str(e)}")


@router.post("/initialize")
async def initialize_rag_stage4(
    service: RAGStage4IntegrationService = Depends(get_rag_stage4_service)
):
    """
    初始化RAG第四阶段服务
    """
    try:
        await service.initialize()
        return {
            "success": True,
            "message": "RAG第四阶段服务初始化成功"
        }
        
    except Exception as e:
        logger.error(f"RAG第四阶段服务初始化失败: {e}")
        raise HTTPException(status_code=500, detail=f"服务初始化失败: {str(e)}")


@router.post("/test")
async def test_rag_stage4_integration(
    service: RAGStage4IntegrationService = Depends(get_rag_stage4_service)
):
    """
    测试RAG第四阶段集成功能
    """
    try:
        # 测试查询
        test_query = "什么是数据合规管理？"
        
        result = await service.process_query(
            query=test_query,
            user_id="test_user",
            session_id="test_session"
        )
        
        return {
            "success": True,
            "test_query": test_query,
            "result": {
                "success": result.success,
                "used_rag": result.used_rag,
                "processing_time": result.processing_time,
                "stages_completed": result.stages_completed,
                "response_length": len(result.response) if result.response else 0,
                "error": result.error
            }
        }
        
    except Exception as e:
        logger.error(f"RAG第四阶段集成测试失败: {e}")
        raise HTTPException(status_code=500, detail=f"集成测试失败: {str(e)}")
