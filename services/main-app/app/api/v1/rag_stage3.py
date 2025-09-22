"""
RAG第三阶段优化API端点
提供文档片段优化和上下文构建优化的REST API
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import logging

from ...services.rag_stage3_optimizer import rag_stage3_optimizer

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/rag-stage3", tags=["RAG Stage 3 Optimization"])

# 请求模型
class DocumentOptimizationRequest(BaseModel):
    """文档优化请求"""
    content: str = Field(..., description="文档内容")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="文档元数据")
    query: Optional[str] = Field(None, description="查询内容，用于相关性计算")

class BatchOptimizationRequest(BaseModel):
    """批量优化请求"""
    documents: List[Dict[str, Any]] = Field(..., description="文档列表")
    query: Optional[str] = Field(None, description="查询内容")

class OptimizationSuggestionRequest(BaseModel):
    """优化建议请求"""
    content: str = Field(..., description="文档内容")
    query: Optional[str] = Field(None, description="查询内容")

# 响应模型
class OptimizationResponse(BaseModel):
    """优化响应"""
    success: bool
    processing_time: Optional[float] = None
    error: Optional[str] = None
    data: Optional[Dict[str, Any]] = None

class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    timestamp: str
    details: Optional[Dict[str, Any]] = None

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查"""
    try:
        health_status = await rag_stage3_optimizer.health_check()
        return HealthResponse(
            status=health_status['status'],
            timestamp=health_status['timestamp'],
            details=health_status
        )
    except Exception as e:
        logger.error(f"健康检查失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"健康检查失败: {str(e)}")

@router.post("/optimize-document", response_model=OptimizationResponse)
async def optimize_document(request: DocumentOptimizationRequest):
    """优化单个文档"""
    try:
        result = await rag_stage3_optimizer.optimize_document(
            content=request.content,
            metadata=request.metadata,
            query=request.query
        )
        
        return OptimizationResponse(
            success=result.get('success', False),
            processing_time=result.get('processing_time'),
            error=result.get('error'),
            data=result
        )
        
    except Exception as e:
        logger.error(f"文档优化失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"文档优化失败: {str(e)}")

@router.post("/optimize-batch", response_model=OptimizationResponse)
async def optimize_batch(request: BatchOptimizationRequest):
    """批量优化文档"""
    try:
        result = await rag_stage3_optimizer.optimize_batch(
            documents=request.documents,
            query=request.query
        )
        
        return OptimizationResponse(
            success=result.get('success', False),
            processing_time=result.get('total_processing_time'),
            error=result.get('error'),
            data=result
        )
        
    except Exception as e:
        logger.error(f"批量优化失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"批量优化失败: {str(e)}")

@router.post("/suggestions", response_model=OptimizationResponse)
async def get_optimization_suggestions(request: OptimizationSuggestionRequest):
    """获取优化建议"""
    try:
        result = await rag_stage3_optimizer.get_optimization_suggestions(
            content=request.content,
            query=request.query
        )
        
        return OptimizationResponse(
            success=result.get('success', False),
            error=result.get('error'),
            data=result
        )
        
    except Exception as e:
        logger.error(f"获取优化建议失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取优化建议失败: {str(e)}")

@router.get("/stats")
async def get_stats():
    """获取统计信息"""
    try:
        stats = rag_stage3_optimizer.get_stats()
        return {
            "success": True,
            "stats": stats,
            "timestamp": "2025-01-22T00:00:00Z"
        }
    except Exception as e:
        logger.error(f"获取统计信息失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")

@router.post("/reset-stats")
async def reset_stats():
    """重置统计信息"""
    try:
        rag_stage3_optimizer.reset_stats()
        return {
            "success": True,
            "message": "统计信息已重置",
            "timestamp": "2025-01-22T00:00:00Z"
        }
    except Exception as e:
        logger.error(f"重置统计信息失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"重置统计信息失败: {str(e)}")

@router.get("/config")
async def get_config():
    """获取配置信息"""
    try:
        return {
            "success": True,
            "config": {
                "document_chunk_optimizer": {
                    "max_chunk_size": 1000,
                    "overlap_size": 200,
                    "min_chunk_size": 50,
                    "max_chunk_size_limit": 2000
                },
                "context_builder_optimizer": {
                    "max_segment_length": 2000,
                    "max_segments": 10,
                    "target_length": 3000,
                    "min_length": 500,
                    "similarity_threshold": 0.8
                },
                "quality_weights": {
                    "relevance": 0.3,
                    "coherence": 0.25,
                    "completeness": 0.25,
                    "diversity": 0.2
                }
            },
            "timestamp": "2025-01-22T00:00:00Z"
        }
    except Exception as e:
        logger.error(f"获取配置信息失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取配置信息失败: {str(e)}")

# 测试端点
@router.post("/test")
async def test_optimization():
    """测试优化功能"""
    try:
        test_content = """
        数据合规管理是企业数据治理的重要组成部分。企业需要建立完善的数据合规管理体系，
        确保数据处理活动符合相关法律法规要求。数据合规管理包括数据收集、存储、使用、
        传输和销毁等各个环节的合规性管理。
        
        在数据收集阶段，企业应当明确数据收集的目的和范围，获得数据主体的同意，
        并确保收集的数据是必要和相关的。在数据存储阶段，企业应当采取适当的技术
        和组织措施保护数据安全，防止数据泄露、丢失或损坏。
        
        数据使用阶段需要确保数据的使用符合收集时的目的，不得超出授权范围。
        数据传输阶段应当采用加密等安全措施，确保数据在传输过程中的安全性。
        数据销毁阶段应当采用安全的方式销毁不再需要的数据。
        """
        
        result = await rag_stage3_optimizer.optimize_document(
            content=test_content,
            metadata={"test": True, "document_type": "compliance_guide"},
            query="数据合规管理的基本要求是什么？"
        )
        
        return {
            "success": True,
            "test_result": result,
            "message": "测试完成",
            "timestamp": "2025-01-22T00:00:00Z"
        }
        
    except Exception as e:
        logger.error(f"测试失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"测试失败: {str(e)}")
