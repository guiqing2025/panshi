"""
增强审计日志API
提供全面的审计追踪和合规监控功能
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field

from app.core.logging import get_logger
from app.core.security import get_current_active_user
from app.services.enhanced_audit_service import (
    compliance_audit_service,
    ComplianceAuditEventType
)

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/enhanced-audit", tags=["Enhanced Audit"])


# 请求模型
class ComplianceAnalysisAuditRequest(BaseModel):
    """合规分析审计请求"""
    analysis_id: str = Field(..., description="分析ID")
    document_id: Optional[str] = Field(None, description="文档ID")
    sensitivity_level: Optional[str] = Field(None, description="数据敏感级别")
    analysis_result: Optional[Dict[str, Any]] = Field(None, description="分析结果")
    error_message: Optional[str] = Field(None, description="错误信息")


class SensitiveDataAuditRequest(BaseModel):
    """敏感数据审计请求"""
    data_id: str = Field(..., description="数据ID")
    sensitivity_level: str = Field(..., description="敏感级别")
    operation_details: Optional[Dict[str, Any]] = Field(None, description="操作详情")


class SecurityEventAuditRequest(BaseModel):
    """安全事件审计请求"""
    security_details: Dict[str, Any] = Field(..., description="安全详情")
    threat_level: str = Field(default="medium", description="威胁级别")


class UserBehaviorAuditRequest(BaseModel):
    """用户行为审计请求"""
    behavior_details: Dict[str, Any] = Field(..., description="行为详情")


class AuditExportRequest(BaseModel):
    """审计导出请求"""
    start_date: Optional[str] = Field(None, description="开始日期")
    end_date: Optional[str] = Field(None, description="结束日期")
    event_types: Optional[List[str]] = Field(None, description="事件类型")
    user_id: Optional[str] = Field(None, description="用户ID")
    format: str = Field(default="json", description="导出格式")


# 响应模型
class AuditEventResponse(BaseModel):
    """审计事件响应"""
    audit_id: str
    event_type: str
    user_id: str
    timestamp: str
    severity: str
    status: str


class AuditSummaryResponse(BaseModel):
    """审计摘要响应"""
    total_events: int
    compliance_analysis_events: int
    sensitive_data_events: int
    security_events: int
    user_behavior_events: int
    high_severity_events: int
    suspicious_patterns: int
    date_range: Dict[str, Optional[str]]
    generated_at: str


class AuditExportResponse(BaseModel):
    """审计导出响应"""
    export_id: str
    start_date: Optional[str]
    end_date: Optional[str]
    event_types: Optional[List[str]]
    user_id: Optional[str]
    format: str
    exported_at: str
    file_path: str


class AuditHealthResponse(BaseModel):
    """审计健康检查响应"""
    status: str
    audit_service_enabled: bool
    event_types_count: int
    security_patterns_count: int
    timestamp: str


@router.get("/health", response_model=AuditHealthResponse)
async def audit_health_check():
    """审计服务健康检查"""
    try:
        return AuditHealthResponse(
            status="healthy",
            audit_service_enabled=True,
            event_types_count=len(ComplianceAuditEventType),
            security_patterns_count=len(compliance_audit_service.security_patterns),
            timestamp=datetime.utcnow().isoformat()
        )
    except Exception as e:
        logger.error(f"审计服务健康检查失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"审计服务健康检查失败: {str(e)}"
        )


@router.post("/log-compliance-analysis", response_model=AuditEventResponse)
async def log_compliance_analysis_event(
    request: ComplianceAnalysisAuditRequest,
    event_type: str = Query(..., description="事件类型"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """记录合规分析审计事件"""
    try:
        # 验证事件类型
        try:
            audit_event_type = ComplianceAuditEventType(event_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的事件类型: {event_type}"
            )
        
        # 记录审计事件
        audit_id = await compliance_audit_service.log_compliance_analysis_event(
            event_type=audit_event_type,
            user_id=current_user["id"],
            analysis_id=request.analysis_id,
            document_id=request.document_id,
            sensitivity_level=request.sensitivity_level,
            analysis_result=request.analysis_result,
            error_message=request.error_message
        )
        
        return AuditEventResponse(
            audit_id=audit_id,
            event_type=event_type,
            user_id=current_user["id"],
            timestamp=datetime.utcnow().isoformat(),
            severity="medium",
            status="success"
        )
        
    except Exception as e:
        logger.error(f"记录合规分析审计事件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"记录合规分析审计事件失败: {str(e)}"
        )


@router.post("/log-sensitive-data", response_model=AuditEventResponse)
async def log_sensitive_data_event(
    request: SensitiveDataAuditRequest,
    event_type: str = Query(..., description="事件类型"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """记录敏感数据审计事件"""
    try:
        # 验证事件类型
        try:
            audit_event_type = ComplianceAuditEventType(event_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的事件类型: {event_type}"
            )
        
        # 记录审计事件
        audit_id = await compliance_audit_service.log_sensitive_data_event(
            event_type=audit_event_type,
            user_id=current_user["id"],
            data_id=request.data_id,
            sensitivity_level=request.sensitivity_level,
            operation_details=request.operation_details
        )
        
        return AuditEventResponse(
            audit_id=audit_id,
            event_type=event_type,
            user_id=current_user["id"],
            timestamp=datetime.utcnow().isoformat(),
            severity="medium",
            status="success"
        )
        
    except Exception as e:
        logger.error(f"记录敏感数据审计事件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"记录敏感数据审计事件失败: {str(e)}"
        )


@router.post("/log-security-event", response_model=AuditEventResponse)
async def log_security_event(
    request: SecurityEventAuditRequest,
    event_type: str = Query(..., description="事件类型"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """记录安全事件"""
    try:
        # 验证事件类型
        try:
            audit_event_type = ComplianceAuditEventType(event_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的事件类型: {event_type}"
            )
        
        # 记录审计事件
        audit_id = await compliance_audit_service.log_security_event(
            event_type=audit_event_type,
            user_id=current_user["id"],
            security_details=request.security_details,
            threat_level=request.threat_level
        )
        
        return AuditEventResponse(
            audit_id=audit_id,
            event_type=event_type,
            user_id=current_user["id"],
            timestamp=datetime.utcnow().isoformat(),
            severity="high",
            status="success"
        )
        
    except Exception as e:
        logger.error(f"记录安全事件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"记录安全事件失败: {str(e)}"
        )


@router.post("/log-user-behavior", response_model=AuditEventResponse)
async def log_user_behavior_event(
    request: UserBehaviorAuditRequest,
    event_type: str = Query(..., description="事件类型"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """记录用户行为事件"""
    try:
        # 验证事件类型
        try:
            audit_event_type = ComplianceAuditEventType(event_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的事件类型: {event_type}"
            )
        
        # 记录审计事件
        audit_id = await compliance_audit_service.log_user_behavior_event(
            event_type=audit_event_type,
            user_id=current_user["id"],
            behavior_details=request.behavior_details
        )
        
        return AuditEventResponse(
            audit_id=audit_id,
            event_type=event_type,
            user_id=current_user["id"],
            timestamp=datetime.utcnow().isoformat(),
            severity="low",
            status="success"
        )
        
    except Exception as e:
        logger.error(f"记录用户行为事件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"记录用户行为事件失败: {str(e)}"
        )


@router.get("/summary", response_model=AuditSummaryResponse)
async def get_audit_summary(
    start_date: Optional[str] = Query(None, description="开始日期"),
    end_date: Optional[str] = Query(None, description="结束日期"),
    user_id: Optional[str] = Query(None, description="用户ID"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取审计摘要"""
    try:
        # 解析日期
        start_dt = None
        end_dt = None
        
        if start_date:
            start_dt = datetime.fromisoformat(start_date)
        if end_date:
            end_dt = datetime.fromisoformat(end_date)
        
        # 获取审计摘要
        summary = await compliance_audit_service.get_compliance_audit_summary(
            start_date=start_dt,
            end_date=end_dt,
            user_id=user_id
        )
        
        return AuditSummaryResponse(**summary)
        
    except Exception as e:
        logger.error(f"获取审计摘要失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取审计摘要失败: {str(e)}"
        )


@router.post("/export", response_model=AuditExportResponse)
async def export_audit_logs(
    request: AuditExportRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """导出审计日志"""
    try:
        # 解析日期
        start_dt = None
        end_dt = None
        
        if request.start_date:
            start_dt = datetime.fromisoformat(request.start_date)
        if request.end_date:
            end_dt = datetime.fromisoformat(request.end_date)
        
        # 导出审计日志
        export_data = await compliance_audit_service.export_audit_logs(
            start_date=start_dt,
            end_date=end_dt,
            event_types=request.event_types,
            user_id=request.user_id,
            format=request.format
        )
        
        return AuditExportResponse(**export_data)
        
    except Exception as e:
        logger.error(f"导出审计日志失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"导出审计日志失败: {str(e)}"
        )


@router.get("/event-types")
async def get_available_event_types(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取可用事件类型"""
    try:
        return {
            "event_types": [event_type.value for event_type in ComplianceAuditEventType],
            "categories": {
                "compliance_analysis": [
                    ComplianceAuditEventType.COMPLIANCE_ANALYSIS_STARTED.value,
                    ComplianceAuditEventType.COMPLIANCE_ANALYSIS_COMPLETED.value,
                    ComplianceAuditEventType.COMPLIANCE_ANALYSIS_FAILED.value
                ],
                "sensitive_data": [
                    ComplianceAuditEventType.SENSITIVE_DATA_ACCESSED.value,
                    ComplianceAuditEventType.SENSITIVE_DATA_ENCRYPTED.value,
                    ComplianceAuditEventType.SENSITIVE_DATA_DECRYPTED.value,
                    ComplianceAuditEventType.SENSITIVE_DATA_CLASSIFIED.value
                ],
                "security": [
                    ComplianceAuditEventType.SECURITY_VIOLATION.value,
                    ComplianceAuditEventType.UNAUTHORIZED_ACCESS.value,
                    ComplianceAuditEventType.PERMISSION_DENIED.value,
                    ComplianceAuditEventType.SECURITY_BREACH.value
                ],
                "user_behavior": [
                    ComplianceAuditEventType.USER_LOGIN.value,
                    ComplianceAuditEventType.USER_LOGOUT.value,
                    ComplianceAuditEventType.USER_PERMISSION_CHANGED.value,
                    ComplianceAuditEventType.USER_ROLE_CHANGED.value
                ],
                "system": [
                    ComplianceAuditEventType.SYSTEM_CONFIG_CHANGED.value,
                    ComplianceAuditEventType.SECURITY_POLICY_UPDATED.value,
                    ComplianceAuditEventType.ENCRYPTION_KEY_ROTATED.value
                ]
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"获取可用事件类型失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取可用事件类型失败: {str(e)}"
        )


@router.get("/security-patterns")
async def get_security_patterns(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取安全模式"""
    try:
        return {
            "security_patterns": compliance_audit_service.security_patterns,
            "audit_rules": compliance_audit_service.audit_rules,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"获取安全模式失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取安全模式失败: {str(e)}"
        )
