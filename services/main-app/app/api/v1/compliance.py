"""
数据合规审计系统API接口
提供合规分析、风险评估、敏感信息检测等API端点
"""

import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from fastapi.responses import JSONResponse, StreamingResponse
import json

from app.models.compliance import (
    ComplianceAnalysis, ComplianceAnalysisCreate, ComplianceAnalysisUpdate,
    ComplianceAnalysisRequest, ComplianceAnalysisResponse,
    ComplianceRule, ComplianceRuleCreate, ComplianceRuleUpdate,
    ComplianceReport, ComplianceReportCreate,
    ComplianceReportRequest, ComplianceReportResponse,
    RiskAlert, RiskAlertCreate, RiskAlertUpdate,
    RiskAlertRequest, RiskAlertResponse,
    ComplianceStatistics,
    RiskLevel, ComplianceStatus, AnalysisType, IndustryType
)
from app.services.compliance_service import (
    compliance_analysis_service,
    compliance_rule_service,
    risk_alert_service
)
from app.core.auth import get_current_active_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/compliance", tags=["compliance"])


@router.get("/health")
async def health_check():
    """合规分析服务健康检查"""
    try:
        return {
            "status": "healthy",
            "service": "compliance_analysis",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# 合规分析相关接口

@router.post("/analyze", response_model=ComplianceAnalysisResponse)
async def analyze_document_compliance(
    request: ComplianceAnalysisRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    分析文档合规性
    
    Args:
        request: 合规分析请求
        current_user: 当前用户信息
        
    Returns:
        ComplianceAnalysisResponse: 合规分析结果
    """
    try:
        # 验证请求参数
        if not request.document_id and not request.document_content:
            raise HTTPException(status_code=400, detail="必须提供文档ID或文档内容")
        
        logger.info(f"开始文档合规性分析: document_id={request.document_id}, user_id={current_user['id']}")
        
        # 执行合规分析
        analysis = await compliance_analysis_service.analyze_document(
            document_id=request.document_id,
            document_content=request.document_content,
            user_id=UUID(current_user["id"]),
            analysis_type=request.analysis_type,
            industry_type=request.industry_type,
            custom_rules=request.custom_rules
        )
        
        # 构建响应
        response = ComplianceAnalysisResponse(
            analysis_id=analysis.id,
            risk_score=analysis.risk_score,
            risk_level=analysis.risk_level,
            compliance_status=analysis.compliance_status,
            violations=analysis.violations or [],
            recommendations=analysis.recommendations or [],
            sensitive_data=analysis.sensitive_data or [],
            analysis_summary=analysis.analysis_summary or "",
            created_at=analysis.created_at
        )
        
        logger.info(f"文档合规性分析完成: analysis_id={analysis.id}, risk_score={analysis.risk_score}")
        return response
        
    except Exception as e:
        logger.error(f"文档合规性分析失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"合规分析失败: {str(e)}")


@router.get("/analysis/{analysis_id}", response_model=ComplianceAnalysis)
async def get_analysis_by_id(
    analysis_id: UUID,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    根据ID获取合规分析结果
    
    Args:
        analysis_id: 分析ID
        current_user: 当前用户信息
        
    Returns:
        ComplianceAnalysis: 合规分析结果
    """
    try:
        analysis = await compliance_analysis_service.get_analysis_by_id(analysis_id)
        
        if not analysis:
            raise HTTPException(status_code=404, detail="分析结果不存在")
        
        return analysis
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取分析结果失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取分析结果失败: {str(e)}")


@router.get("/analysis", response_model=List[ComplianceAnalysis])
async def get_user_analyses(
    limit: int = Query(50, ge=1, le=100, description="返回结果数量限制"),
    offset: int = Query(0, ge=0, description="跳过的结果数量"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取用户的分析历史
    
    Args:
        limit: 返回结果数量限制
        offset: 跳过的结果数量
        current_user: 当前用户信息
        
    Returns:
        List[ComplianceAnalysis]: 分析历史列表
    """
    try:
        analyses = await compliance_analysis_service.get_user_analyses(
            user_id=UUID(current_user["id"]),
            limit=limit,
            offset=offset
        )
        
        return analyses
        
    except Exception as e:
        logger.error(f"获取用户分析历史失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取分析历史失败: {str(e)}")


@router.get("/statistics", response_model=ComplianceStatistics)
async def get_compliance_statistics(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取合规统计信息
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        ComplianceStatistics: 合规统计信息
    """
    try:
        statistics = await compliance_analysis_service.get_compliance_statistics(
            user_id=UUID(current_user["id"])
        )
        
        return statistics
        
    except Exception as e:
        logger.error(f"获取合规统计信息失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


# 合规规则相关接口

@router.post("/rules", response_model=ComplianceRule)
async def create_compliance_rule(
    rule_data: ComplianceRuleCreate,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    创建合规规则
    
    Args:
        rule_data: 合规规则数据
        current_user: 当前用户信息
        
    Returns:
        ComplianceRule: 创建的合规规则
    """
    try:
        rule = await compliance_rule_service.create_rule(rule_data)
        logger.info(f"创建合规规则成功: rule_id={rule.id}, rule_name={rule.rule_name}")
        return rule
        
    except Exception as e:
        logger.error(f"创建合规规则失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"创建规则失败: {str(e)}")


@router.get("/rules", response_model=List[ComplianceRule])
async def get_compliance_rules(
    industry_type: Optional[IndustryType] = Query(None, description="行业类型过滤"),
    is_active: Optional[bool] = Query(None, description="是否激活过滤"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取合规规则列表
    
    Args:
        industry_type: 行业类型过滤
        is_active: 是否激活过滤
        current_user: 当前用户信息
        
    Returns:
        List[ComplianceRule]: 合规规则列表
    """
    try:
        rules = await compliance_rule_service.get_rules(
            industry_type=industry_type,
            is_active=is_active
        )
        
        return rules
        
    except Exception as e:
        logger.error(f"获取合规规则失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取规则失败: {str(e)}")


@router.put("/rules/{rule_id}", response_model=ComplianceRule)
async def update_compliance_rule(
    rule_id: UUID,
    rule_data: ComplianceRuleUpdate,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    更新合规规则
    
    Args:
        rule_id: 规则ID
        rule_data: 更新数据
        current_user: 当前用户信息
        
    Returns:
        ComplianceRule: 更新后的合规规则
    """
    try:
        rule = await compliance_rule_service.update_rule(rule_id, rule_data)
        
        if not rule:
            raise HTTPException(status_code=404, detail="规则不存在")
        
        logger.info(f"更新合规规则成功: rule_id={rule.id}, rule_name={rule.rule_name}")
        return rule
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新合规规则失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"更新规则失败: {str(e)}")


@router.delete("/rules/{rule_id}")
async def delete_compliance_rule(
    rule_id: UUID,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    删除合规规则
    
    Args:
        rule_id: 规则ID
        current_user: 当前用户信息
        
    Returns:
        dict: 删除结果
    """
    try:
        result = await compliance_rule_service.delete_rule(rule_id)
        
        if not result:
            raise HTTPException(status_code=404, detail="规则不存在")
        
        logger.info(f"删除合规规则成功: rule_id={rule_id}")
        return {"success": True, "message": "规则删除成功"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除合规规则失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"删除规则失败: {str(e)}")


# 合规报告相关接口

@router.post("/reports", response_model=ComplianceReportResponse)
async def create_compliance_report(
    request: ComplianceReportRequest,
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    创建合规报告
    
    Args:
        request: 报告请求
        background_tasks: 后台任务
        current_user: 当前用户信息
        
    Returns:
        ComplianceReportResponse: 报告创建结果
    """
    try:
        # 这里应该实现报告生成逻辑
        # 暂时返回模拟数据
        report_id = UUID("12345678-1234-5678-9012-123456789012")
        
        response = ComplianceReportResponse(
            report_id=report_id,
            file_path=f"/reports/compliance_report_{report_id}.{request.format}",
            download_url=f"https://example.com/reports/{report_id}.{request.format}",
            created_at=datetime.utcnow()
        )
        
        logger.info(f"创建合规报告成功: report_id={report_id}")
        return response
        
    except Exception as e:
        logger.error(f"创建合规报告失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"创建报告失败: {str(e)}")


@router.get("/reports/{report_id}/download")
async def download_compliance_report(
    report_id: UUID,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    下载合规报告
    
    Args:
        report_id: 报告ID
        current_user: 当前用户信息
        
    Returns:
        StreamingResponse: 报告文件流
    """
    try:
        # 这里应该实现文件下载逻辑
        # 暂时返回模拟响应
        content = b"Mock report content"
        
        return StreamingResponse(
            iter([content]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=report_{report_id}.pdf"}
        )
        
    except Exception as e:
        logger.error(f"下载合规报告失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"下载报告失败: {str(e)}")


# 风险告警相关接口

@router.post("/alerts", response_model=RiskAlertResponse)
async def create_risk_alert(
    request: RiskAlertRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    创建风险告警
    
    Args:
        request: 告警请求
        current_user: 当前用户信息
        
    Returns:
        RiskAlertResponse: 告警创建结果
    """
    try:
        alert_data = RiskAlertCreate(**request.dict())
        alert = await risk_alert_service.create_alert(alert_data)
        
        response = RiskAlertResponse(
            alert_id=alert.id,
            is_resolved=alert.is_resolved,
            created_at=alert.created_at
        )
        
        logger.info(f"创建风险告警成功: alert_id={alert.id}, title={alert.title}")
        return response
        
    except Exception as e:
        logger.error(f"创建风险告警失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"创建告警失败: {str(e)}")


@router.get("/alerts", response_model=List[RiskAlert])
async def get_user_alerts(
    is_resolved: Optional[bool] = Query(None, description="是否已解决过滤"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取用户风险告警
    
    Args:
        is_resolved: 是否已解决过滤
        current_user: 当前用户信息
        
    Returns:
        List[RiskAlert]: 告警列表
    """
    try:
        alerts = await risk_alert_service.get_user_alerts(
            user_id=UUID(current_user["id"]),
            is_resolved=is_resolved
        )
        
        return alerts
        
    except Exception as e:
        logger.error(f"获取用户告警失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取告警失败: {str(e)}")


@router.put("/alerts/{alert_id}/resolve")
async def resolve_risk_alert(
    alert_id: UUID,
    resolution_notes: str,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    解决风险告警
    
    Args:
        alert_id: 告警ID
        resolution_notes: 解决说明
        current_user: 当前用户信息
        
    Returns:
        dict: 解决结果
    """
    try:
        alert = await risk_alert_service.resolve_alert(alert_id, resolution_notes)
        
        if not alert:
            raise HTTPException(status_code=404, detail="告警不存在")
        
        logger.info(f"解决风险告警成功: alert_id={alert_id}")
        return {"success": True, "message": "告警已解决"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"解决风险告警失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"解决告警失败: {str(e)}")


# 批量操作接口

@router.post("/analyze/batch")
async def batch_analyze_documents(
    document_ids: List[UUID],
    analysis_type: AnalysisType = AnalysisType.COMPREHENSIVE,
    industry_type: Optional[IndustryType] = None,
    background_tasks: BackgroundTasks = None,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    批量分析文档合规性
    
    Args:
        document_ids: 文档ID列表
        analysis_type: 分析类型
        industry_type: 行业类型
        background_tasks: 后台任务
        current_user: 当前用户信息
        
    Returns:
        dict: 批量分析结果
    """
    try:
        # 这里应该实现批量分析逻辑
        # 暂时返回模拟数据
        results = []
        
        for doc_id in document_ids:
            results.append({
                "document_id": str(doc_id),
                "status": "pending",
                "analysis_id": None
            })
        
        logger.info(f"批量分析文档启动: document_count={len(document_ids)}")
        return {
            "success": True,
            "message": f"已启动{len(document_ids)}个文档的批量分析",
            "results": results
        }
        
    except Exception as e:
        logger.error(f"批量分析文档失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"批量分析失败: {str(e)}")


@router.get("/analyze/batch/{batch_id}/status")
async def get_batch_analysis_status(
    batch_id: str,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取批量分析状态
    
    Args:
        batch_id: 批量分析ID
        current_user: 当前用户信息
        
    Returns:
        dict: 批量分析状态
    """
    try:
        # 这里应该实现批量分析状态查询逻辑
        # 暂时返回模拟数据
        return {
            "batch_id": batch_id,
            "status": "processing",
            "total": 10,
            "completed": 5,
            "failed": 0,
            "progress": 50.0
        }
        
    except Exception as e:
        logger.error(f"获取批量分析状态失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取状态失败: {str(e)}")


# 导出接口

@router.get("/export/statistics")
async def export_compliance_statistics(
    format: str = Query("json", description="导出格式"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    导出合规统计信息
    
    Args:
        format: 导出格式
        current_user: 当前用户信息
        
    Returns:
        StreamingResponse: 导出文件流
    """
    try:
        # 获取统计信息
        statistics = await compliance_analysis_service.get_compliance_statistics(
            user_id=UUID(current_user["id"])
        )
        
        if format == "csv":
            # 生成CSV格式
            csv_content = f"指标,值\n"
            csv_content += f"总分析数,{statistics.total_analyses}\n"
            csv_content += f"合规分析数,{statistics.compliant_analyses}\n"
            csv_content += f"不合规分析数,{statistics.non_compliant_analyses}\n"
            csv_content += f"高风险分析数,{statistics.high_risk_analyses}\n"
            csv_content += f"平均风险评分,{statistics.average_risk_score}\n"
            
            return StreamingResponse(
                iter([csv_content.encode()]),
                media_type="text/csv",
                headers={"Content-Disposition": "attachment; filename=compliance_statistics.csv"}
            )
        
        else:
            # 返回JSON格式
            return JSONResponse(content=statistics.dict())
        
    except Exception as e:
        logger.error(f"导出合规统计信息失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"导出统计信息失败: {str(e)}")


# 实时监控接口

@router.get("/monitoring/status")
async def get_compliance_monitoring_status(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取合规监控状态
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        dict: 监控状态
    """
    try:
        # 这里应该实现实时监控状态查询逻辑
        # 暂时返回模拟数据
        return {
            "monitoring_enabled": True,
            "last_scan": datetime.utcnow().isoformat(),
            "active_alerts": 3,
            "risk_level": "medium",
            "compliance_score": 75.5
        }
        
    except Exception as e:
        logger.error(f"获取合规监控状态失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取监控状态失败: {str(e)}")


@router.post("/monitoring/start")
async def start_compliance_monitoring(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    启动合规监控
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        dict: 启动结果
    """
    try:
        # 这里应该实现启动监控逻辑
        logger.info(f"启动合规监控: user_id={current_user['id']}")
        return {
            "success": True,
            "message": "合规监控已启动",
            "monitoring_id": "monitoring_123456"
        }
        
    except Exception as e:
        logger.error(f"启动合规监控失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"启动监控失败: {str(e)}")


@router.post("/monitoring/stop")
async def stop_compliance_monitoring(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    停止合规监控
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        dict: 停止结果
    """
    try:
        # 这里应该实现停止监控逻辑
        logger.info(f"停止合规监控: user_id={current_user['id']}")
        return {
            "success": True,
            "message": "合规监控已停止"
        }
        
    except Exception as e:
        logger.error(f"停止合规监控失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"停止监控失败: {str(e)}")
