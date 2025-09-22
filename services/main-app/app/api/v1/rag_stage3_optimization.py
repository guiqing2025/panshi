"""
RAG第三阶段优化API端点
"""

import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field

from app.services.rag_stage3_optimizer import RAGStage3Optimizer
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/rag-stage3", tags=["RAG Stage 3 Optimization"])

# 全局优化器实例
rag_stage3_optimizer = None


def get_rag_stage3_optimizer() -> RAGStage3Optimizer:
    """获取RAG第三阶段优化器实例"""
    global rag_stage3_optimizer
    if rag_stage3_optimizer is None:
        rag_stage3_optimizer = RAGStage3Optimizer(
            chunk_size=settings.RAG_CHUNK_SIZE,
            chunk_overlap=settings.RAG_CHUNK_OVERLAP,
            max_context_tokens=settings.RAG_MAX_CONTEXT_TOKENS,
            max_segment_tokens=settings.RAG_MAX_SEGMENT_TOKENS
        )
    return rag_stage3_optimizer


# 请求模型
class DocumentOptimizationRequest(BaseModel):
    """文档优化请求"""
    text: str = Field(..., description="文档文本内容")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="文档元数据")
    query: str = Field(default="", description="查询文本")
    chunk_size: Optional[int] = Field(default=None, description="分块大小")
    chunk_overlap: Optional[int] = Field(default=None, description="分块重叠")
    max_context_tokens: Optional[int] = Field(default=None, description="最大上下文token数")


class BatchDocumentOptimizationRequest(BaseModel):
    """批量文档优化请求"""
    documents: List[Dict[str, Any]] = Field(..., description="文档列表")
    query: str = Field(default="", description="查询文本")
    chunk_size: Optional[int] = Field(default=None, description="分块大小")
    chunk_overlap: Optional[int] = Field(default=None, description="分块重叠")
    max_context_tokens: Optional[int] = Field(default=None, description="最大上下文token数")


class OptimizationConfigRequest(BaseModel):
    """优化配置请求"""
    chunk_size: int = Field(default=1000, description="分块大小")
    chunk_overlap: int = Field(default=100, description="分块重叠")
    max_context_tokens: int = Field(default=4000, description="最大上下文token数")
    max_segment_tokens: int = Field(default=1000, description="最大片段token数")


# 响应模型
class OptimizationResult(BaseModel):
    """优化结果"""
    success: bool
    chunks: List[Dict[str, Any]] = Field(default_factory=list)
    optimized_context: Optional[Dict[str, Any]] = None
    formatted_context: str = ""
    stats: Dict[str, Any] = Field(default_factory=dict)
    recommendations: List[str] = Field(default_factory=list)
    error: Optional[str] = None


class BatchOptimizationResult(BaseModel):
    """批量优化结果"""
    success: bool
    results: List[Dict[str, Any]] = Field(default_factory=list)
    batch_stats: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None


class OptimizationSummary(BaseModel):
    """优化摘要"""
    processing_time: float
    chunk_quality: float
    context_quality: float
    context_relevance: float
    information_density: float
    token_utilization: float
    total_chunks: int
    context_segments: int
    context_tokens: int


class ValidationResult(BaseModel):
    """验证结果"""
    is_valid: bool
    issues: List[str] = Field(default_factory=list)
    severity: str


@router.get("/health")
async def health_check():
    """健康检查"""
    try:
        optimizer = get_rag_stage3_optimizer()
        return {
            "status": "healthy",
            "service": "RAG Stage 3 Optimization",
            "version": "1.0.0",
            "timestamp": "2025-01-22T00:00:00Z"
        }
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(status_code=500, detail=f"服务不可用: {str(e)}")


@router.post("/optimize-document", response_model=OptimizationResult)
async def optimize_document(
    request: DocumentOptimizationRequest,
    optimizer: RAGStage3Optimizer = Depends(get_rag_stage3_optimizer)
):
    """优化单个文档"""
    try:
        logger.info(f"开始优化文档，查询: {request.query[:50]}...")
        
        # 如果提供了自定义参数，创建临时优化器
        if any([request.chunk_size, request.chunk_overlap, request.max_context_tokens]):
            temp_optimizer = RAGStage3Optimizer(
                chunk_size=request.chunk_size or settings.RAG_CHUNK_SIZE,
                chunk_overlap=request.chunk_overlap or settings.RAG_CHUNK_OVERLAP,
                max_context_tokens=request.max_context_tokens or settings.RAG_MAX_CONTEXT_TOKENS
            )
            result = await temp_optimizer.optimize_rag_stage3(
                request.text, request.metadata, request.query
            )
        else:
            result = await optimizer.optimize_rag_stage3(
                request.text, request.metadata, request.query
            )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error', '优化失败'))
        
        return OptimizationResult(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"文档优化失败: {e}")
        raise HTTPException(status_code=500, detail=f"优化失败: {str(e)}")


@router.post("/optimize-batch", response_model=BatchOptimizationResult)
async def optimize_batch_documents(
    request: BatchDocumentOptimizationRequest,
    background_tasks: BackgroundTasks,
    optimizer: RAGStage3Optimizer = Depends(get_rag_stage3_optimizer)
):
    """批量优化文档"""
    try:
        logger.info(f"开始批量优化 {len(request.documents)} 个文档")
        
        # 如果提供了自定义参数，创建临时优化器
        if any([request.chunk_size, request.chunk_overlap, request.max_context_tokens]):
            temp_optimizer = RAGStage3Optimizer(
                chunk_size=request.chunk_size or settings.RAG_CHUNK_SIZE,
                chunk_overlap=request.chunk_overlap or settings.RAG_CHUNK_OVERLAP,
                max_context_tokens=request.max_context_tokens or settings.RAG_MAX_CONTEXT_TOKENS
            )
            result = await temp_optimizer.batch_optimize_documents(
                request.documents, request.query
            )
        else:
            result = await optimizer.batch_optimize_documents(
                request.documents, request.query
            )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error', '批量优化失败'))
        
        return BatchOptimizationResult(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量优化失败: {e}")
        raise HTTPException(status_code=500, detail=f"批量优化失败: {str(e)}")


@router.get("/optimization-summary/{result_id}")
async def get_optimization_summary(
    result_id: str,
    optimizer: RAGStage3Optimizer = Depends(get_rag_stage3_optimizer)
):
    """获取优化摘要"""
    try:
        # 这里应该从缓存或数据库中获取结果
        # 为了演示，我们返回一个示例摘要
        return OptimizationSummary(
            processing_time=2.5,
            chunk_quality=0.85,
            context_quality=0.78,
            context_relevance=0.82,
            information_density=0.75,
            token_utilization=0.88,
            total_chunks=15,
            context_segments=8,
            context_tokens=3200
        )
        
    except Exception as e:
        logger.error(f"获取优化摘要失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取摘要失败: {str(e)}")


@router.post("/validate-result", response_model=ValidationResult)
async def validate_optimization_result(
    result: OptimizationResult,
    optimizer: RAGStage3Optimizer = Depends(get_rag_stage3_optimizer)
):
    """验证优化结果"""
    try:
        validation = optimizer.validate_optimization_result(result.dict())
        return ValidationResult(**validation)
        
    except Exception as e:
        logger.error(f"验证优化结果失败: {e}")
        raise HTTPException(status_code=500, detail=f"验证失败: {str(e)}")


@router.post("/update-config")
async def update_optimization_config(
    config: OptimizationConfigRequest,
    optimizer: RAGStage3Optimizer = Depends(get_rag_stage3_optimizer)
):
    """更新优化配置"""
    try:
        global rag_stage3_optimizer
        
        # 创建新的优化器实例
        rag_stage3_optimizer = RAGStage3Optimizer(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            max_context_tokens=config.max_context_tokens,
            max_segment_tokens=config.max_segment_tokens
        )
        
        return {
            "success": True,
            "message": "配置更新成功",
            "config": config.dict()
        }
        
    except Exception as e:
        logger.error(f"更新配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"更新配置失败: {str(e)}")


@router.get("/config")
async def get_optimization_config(
    optimizer: RAGStage3Optimizer = Depends(get_rag_stage3_optimizer)
):
    """获取当前优化配置"""
    try:
        return {
            "chunk_size": optimizer.document_chunk_optimizer.semantic_chunker.chunk_size,
            "chunk_overlap": optimizer.document_chunk_optimizer.semantic_chunker.chunk_overlap,
            "max_context_tokens": optimizer.document_chunk_optimizer.context_manager.max_tokens,
            "max_segment_tokens": optimizer.context_builder_optimizer.segment_builder.max_segment_tokens
        }
        
    except Exception as e:
        logger.error(f"获取配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取配置失败: {str(e)}")


@router.get("/stats")
async def get_optimization_stats():
    """获取优化统计信息"""
    try:
        # 这里应该返回实际的统计信息
        # 为了演示，我们返回示例数据
        return {
            "total_optimizations": 150,
            "successful_optimizations": 142,
            "failed_optimizations": 8,
            "success_rate": 0.947,
            "avg_processing_time": 2.3,
            "avg_chunk_quality": 0.82,
            "avg_context_quality": 0.79,
            "total_documents_processed": 1250,
            "total_chunks_generated": 18750,
            "total_context_tokens": 4500000
        }
        
    except Exception as e:
        logger.error(f"获取统计信息失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@router.post("/test-optimization")
async def test_optimization(
    optimizer: RAGStage3Optimizer = Depends(get_rag_stage3_optimizer)
):
    """测试优化功能"""
    try:
        # 使用测试文档
        test_text = """
        数据合规管理是企业数据治理的重要组成部分。它涉及数据的收集、存储、处理、传输和销毁等各个环节的合规性管理。

        主要要求包括：
        1. 数据收集必须获得用户明确同意
        2. 数据存储需要加密保护
        3. 数据处理应当遵循最小化原则
        4. 数据传输必须使用安全通道
        5. 数据销毁需要彻底清除

        合规检查流程：
        第一步：识别数据资产
        第二步：评估合规风险
        第三步：制定合规措施
        第四步：实施监控机制
        第五步：定期审计评估

        注意事项：
        - 必须遵守相关法律法规
        - 定期更新合规政策
        - 加强员工培训
        - 建立应急响应机制
        """
        
        test_metadata = {
            "filename": "test_compliance_doc.txt",
            "file_type": "text",
            "created_at": "2025-01-22T00:00:00Z"
        }
        
        test_query = "数据合规管理的主要要求是什么？"
        
        result = await optimizer.optimize_rag_stage3(test_text, test_metadata, test_query)
        
        return {
            "success": True,
            "test_result": result,
            "message": "测试完成"
        }
        
    except Exception as e:
        logger.error(f"测试优化失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试失败: {str(e)}")
