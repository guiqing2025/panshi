"""
报告生成API接口
提供PDF、Excel、Word格式的合规报告生成功能
"""

import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from fastapi.responses import FileResponse, StreamingResponse
import os
import tempfile

from app.services.report_service import report_service
from app.services.compliance_service import compliance_analysis_service
from app.core.auth import get_current_active_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reports", tags=["report-generation"])


@router.get("/health")
async def health_check():
    """报告生成服务健康检查"""
    try:
        return {
            "status": "healthy",
            "service": "report_generation",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate")
async def generate_compliance_report(
    analysis_ids: List[UUID],
    format: str = Query("pdf", description="报告格式 (pdf, excel, word)"),
    template: Optional[str] = Query(None, description="报告模板"),
    custom_fields: Optional[Dict[str, Any]] = None,
    background_tasks: BackgroundTasks = None,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    生成合规报告
    
    Args:
        analysis_ids: 分析ID列表
        format: 报告格式
        template: 报告模板
        custom_fields: 自定义字段
        background_tasks: 后台任务
        current_user: 当前用户信息
        
    Returns:
        dict: 报告生成结果
    """
    try:
        logger.info(f"开始生成合规报告: analysis_count={len(analysis_ids)}, format={format}")
        
        # 获取分析数据
        analyses = []
        for analysis_id in analysis_ids:
            analysis = await compliance_analysis_service.get_analysis_by_id(analysis_id)
            if analysis:
                analyses.append(analysis)
        
        if not analyses:
            raise HTTPException(status_code=404, detail="未找到有效的分析数据")
        
        # 获取统计信息
        statistics = await compliance_analysis_service.get_compliance_statistics(
            user_id=UUID(current_user["id"])
        )
        
        # 生成报告
        result = await report_service.generate_compliance_report(
            analysis_data=analyses,
            statistics=statistics,
            format=format,
            template=template,
            custom_fields=custom_fields
        )
        
        # 添加清理任务
        if background_tasks:
            background_tasks.add_task(report_service.cleanup_temp_files)
        
        logger.info(f"合规报告生成完成: report_id={result['report_id']}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"生成合规报告失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"生成报告失败: {str(e)}")


@router.get("/templates")
async def get_report_templates(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取可用的报告模板
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        List[Dict]: 报告模板列表
    """
    try:
        templates = await report_service.get_report_templates()
        return templates
        
    except Exception as e:
        logger.error(f"获取报告模板失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取模板失败: {str(e)}")


@router.get("/download/{report_id}")
async def download_report(
    report_id: str,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    下载报告文件
    
    Args:
        report_id: 报告ID
        current_user: 当前用户信息
        
    Returns:
        FileResponse: 报告文件
    """
    try:
        # 这里应该从数据库或缓存中获取报告文件路径
        # 暂时返回模拟响应
        logger.info(f"下载报告请求: report_id={report_id}, user_id={current_user['id']}")
        
        # 创建模拟报告文件
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        temp_file.write(b"Mock report content")
        temp_file.close()
        
        return FileResponse(
            path=temp_file.name,
            filename=f"compliance_report_{report_id}.pdf",
            media_type="application/pdf"
        )
        
    except Exception as e:
        logger.error(f"下载报告失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"下载报告失败: {str(e)}")


@router.get("/status/{report_id}")
async def get_report_status(
    report_id: str,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取报告生成状态
    
    Args:
        report_id: 报告ID
        current_user: 当前用户信息
        
    Returns:
        dict: 报告状态
    """
    try:
        # 这里应该从数据库或缓存中获取报告状态
        # 暂时返回模拟数据
        return {
            "report_id": report_id,
            "status": "completed",
            "progress": 100,
            "created_at": datetime.utcnow().isoformat(),
            "download_url": f"/api/v1/reports/download/{report_id}"
        }
        
    except Exception as e:
        logger.error(f"获取报告状态失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取状态失败: {str(e)}")


@router.delete("/cleanup")
async def cleanup_reports(
    max_age_hours: int = Query(24, description="最大保留时间（小时）"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    清理过期报告文件
    
    Args:
        max_age_hours: 最大保留时间
        current_user: 当前用户信息
        
    Returns:
        dict: 清理结果
    """
    try:
        await report_service.cleanup_temp_files(max_age_hours)
        
        return {
            "success": True,
            "message": f"已清理超过{max_age_hours}小时的报告文件",
            "cleaned_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"清理报告文件失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"清理失败: {str(e)}")


@router.get("/formats")
async def get_supported_formats(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取支持的报告格式
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        List[Dict]: 支持的格式列表
    """
    try:
        formats = [
            {
                "format": "pdf",
                "name": "PDF",
                "description": "便携式文档格式，适合打印和分享",
                "mime_type": "application/pdf"
            },
            {
                "format": "excel",
                "name": "Excel",
                "description": "电子表格格式，适合数据分析",
                "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            },
            {
                "format": "word",
                "name": "Word",
                "description": "文档格式，适合编辑和协作",
                "mime_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            }
        ]
        
        return formats
        
    except Exception as e:
        logger.error(f"获取支持格式失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取格式失败: {str(e)}")
