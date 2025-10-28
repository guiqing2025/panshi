"""
增强的审计日志服务
为系统提供全面的审计追踪功能
"""

import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from uuid import UUID, uuid4
from enum import Enum

from app.core.logging import get_logger
from app.services.audit_service_enhanced import AuditServiceEnhanced, AuditEventType, AuditSeverity, AuditStatus
from app.services.role_based_access_control import Role, Resource, Action

logger = get_logger(__name__)


class ComplianceAuditEventType(Enum):
    """合规审计事件类型"""
    # 合规分析事件
    COMPLIANCE_ANALYSIS_STARTED = "compliance_analysis_started"
    COMPLIANCE_ANALYSIS_COMPLETED = "compliance_analysis_completed"
    COMPLIANCE_ANALYSIS_FAILED = "compliance_analysis_failed"
    
    # 敏感数据处理事件
    SENSITIVE_DATA_ACCESSED = "sensitive_data_accessed"
    SENSITIVE_DATA_ENCRYPTED = "sensitive_data_encrypted"
    SENSITIVE_DATA_DECRYPTED = "sensitive_data_decrypted"
    SENSITIVE_DATA_CLASSIFIED = "sensitive_data_classified"
    
    # 安全事件
    SECURITY_VIOLATION = "security_violation"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    PERMISSION_DENIED = "permission_denied"
    SECURITY_BREACH = "security_breach"
    
    # 合规报告事件
    COMPLIANCE_REPORT_GENERATED = "compliance_report_generated"
    COMPLIANCE_REPORT_EXPORTED = "compliance_report_exported"
    COMPLIANCE_REPORT_DELETED = "compliance_report_deleted"
    
    # 用户行为事件
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_PERMISSION_CHANGED = "user_permission_changed"
    USER_ROLE_CHANGED = "user_role_changed"
    
    # 系统事件
    SYSTEM_CONFIG_CHANGED = "system_config_changed"
    SECURITY_POLICY_UPDATED = "security_policy_updated"
    ENCRYPTION_KEY_ROTATED = "encryption_key_rotated"


class ComplianceAuditService:
    """增强的合规审计服务"""
    
    def __init__(self):
        self.audit_service = AuditServiceEnhanced()
        
        # 初始化审计规则
        self._init_audit_rules()
        
        # 初始化安全事件检测
        self._init_security_event_detection()
    
    def _init_audit_rules(self):
        """初始化审计规则"""
        self.audit_rules = {
            # 高风险操作审计规则
            "high_risk_operations": [
                "sensitive_data_decrypted",
                "compliance_report_deleted",
                "user_permission_changed",
                "encryption_key_rotated"
            ],
            
            # 需要详细审计的操作
            "detailed_audit_operations": [
                "compliance_analysis_started",
                "sensitive_data_accessed",
                "compliance_report_generated"
            ],
            
            # 实时告警事件
            "real_time_alert_events": [
                "security_violation",
                "unauthorized_access",
                "security_breach"
            ]
        }
    
    def _init_security_event_detection(self):
        """初始化安全事件检测"""
        self.security_patterns = {
            "suspicious_access": [
                "multiple_failed_attempts",
                "unusual_time_access",
                "bulk_data_access"
            ],
            "data_leakage": [
                "unauthorized_export",
                "sensitive_data_exposure",
                "insecure_transmission"
            ],
            "privilege_escalation": [
                "role_change",
                "permission_grant",
                "admin_access"
            ]
        }
    
    async def log_compliance_analysis_event(self,
                                          event_type: ComplianceAuditEventType,
                                          user_id: str,
                                          analysis_id: str,
                                          document_id: Optional[str] = None,
                                          sensitivity_level: Optional[str] = None,
                                          analysis_result: Optional[Dict[str, Any]] = None,
                                          error_message: Optional[str] = None) -> str:
        """记录合规分析审计事件"""
        try:
            # 构建审计详情
            details = {
                "analysis_id": analysis_id,
                "document_id": document_id,
                "sensitivity_level": sensitivity_level,
                "event_type": event_type.value,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # 添加分析结果（如果可用）
            if analysis_result:
                details["analysis_result"] = {
                    "compliance_score": analysis_result.get("compliance_score"),
                    "risk_level": analysis_result.get("risk_level"),
                    "violations_count": analysis_result.get("violations_count", 0)
                }
            
            # 添加错误信息（如果有）
            if error_message:
                details["error_message"] = error_message
            
            # 确定严重级别
            severity = self._determine_event_severity(event_type, sensitivity_level)
            
            # 确定状态
            status = AuditStatus.SUCCESS if not error_message else AuditStatus.FAILURE
            
            # 记录审计事件
            audit_entry = await self.audit_service.log_audit_event(
                event_type=AuditEventType.COMPLIANCE_ANALYSIS,
                user_id=user_id,
                details=details,
                severity=severity,
                status=status,
                resource_type="compliance_analysis",
                resource_id=analysis_id,
                action=event_type.value
            )
            
            # 检查是否需要实时告警
            if event_type.value in self.audit_rules["real_time_alert_events"]:
                await self._trigger_security_alert(event_type, user_id, details)
            
            logger.info(f"合规分析审计事件已记录: {event_type.value} by user {user_id}")
            return audit_entry.id
            
        except Exception as e:
            logger.error(f"记录合规分析审计事件失败: {e}")
            raise
    
    async def log_sensitive_data_event(self,
                                     event_type: ComplianceAuditEventType,
                                     user_id: str,
                                     data_id: str,
                                     sensitivity_level: str,
                                     operation_details: Optional[Dict[str, Any]] = None) -> str:
        """记录敏感数据审计事件"""
        try:
            # 构建审计详情
            details = {
                "data_id": data_id,
                "sensitivity_level": sensitivity_level,
                "event_type": event_type.value,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # 添加操作详情
            if operation_details:
                details.update(operation_details)
            
            # 确定严重级别
            severity = self._determine_event_severity(event_type, sensitivity_level)
            
            # 记录审计事件
            audit_entry = await self.audit_service.log_audit_event(
                event_type=AuditEventType.DATA_ACCESSED,
                user_id=user_id,
                details=details,
                severity=severity,
                status=AuditStatus.SUCCESS,
                resource_type="sensitive_data",
                resource_id=data_id,
                action=event_type.value
            )
            
            # 检查安全模式
            await self._check_security_patterns(event_type, user_id, details)
            
            logger.info(f"敏感数据审计事件已记录: {event_type.value} by user {user_id}")
            return audit_entry.id
            
        except Exception as e:
            logger.error(f"记录敏感数据审计事件失败: {e}")
            raise
    
    async def log_security_event(self,
                               event_type: ComplianceAuditEventType,
                               user_id: str,
                               security_details: Dict[str, Any],
                               threat_level: str = "medium") -> str:
        """记录安全事件"""
        try:
            # 构建审计详情
            details = {
                "event_type": event_type.value,
                "threat_level": threat_level,
                "timestamp": datetime.utcnow().isoformat(),
                **security_details
            }
            
            # 确定严重级别
            severity = self._determine_security_severity(threat_level)
            
            # 记录审计事件
            audit_entry = await self.audit_service.log_audit_event(
                event_type=AuditEventType.SECURITY_VIOLATION,
                user_id=user_id,
                details=details,
                severity=severity,
                status=AuditStatus.FAILURE,
                resource_type="security",
                action=event_type.value
            )
            
            # 触发安全告警
            await self._trigger_security_alert(event_type, user_id, details)
            
            logger.warning(f"安全事件已记录: {event_type.value} by user {user_id}")
            return audit_entry.id
            
        except Exception as e:
            logger.error(f"记录安全事件失败: {e}")
            raise
    
    async def log_user_behavior_event(self,
                                    event_type: ComplianceAuditEventType,
                                    user_id: str,
                                    behavior_details: Dict[str, Any]) -> str:
        """记录用户行为事件"""
        try:
            # 构建审计详情
            details = {
                "event_type": event_type.value,
                "timestamp": datetime.utcnow().isoformat(),
                **behavior_details
            }
            
            # 确定严重级别
            severity = self._determine_behavior_severity(event_type)
            
            # 记录审计事件
            audit_entry = await self.audit_service.log_audit_event(
                event_type=AuditEventType.USER_ACTION,
                user_id=user_id,
                details=details,
                severity=severity,
                status=AuditStatus.SUCCESS,
                resource_type="user_behavior",
                action=event_type.value
            )
            
            # 检查异常行为模式
            await self._check_behavior_patterns(event_type, user_id, details)
            
            logger.info(f"用户行为事件已记录: {event_type.value} by user {user_id}")
            return audit_entry.id
            
        except Exception as e:
            logger.error(f"记录用户行为事件失败: {e}")
            raise
    
    def _determine_event_severity(self, event_type: ComplianceAuditEventType, sensitivity_level: Optional[str] = None) -> AuditSeverity:
        """确定事件严重级别"""
        # 高风险事件
        if event_type in [
            ComplianceAuditEventType.SECURITY_VIOLATION,
            ComplianceAuditEventType.UNAUTHORIZED_ACCESS,
            ComplianceAuditEventType.SECURITY_BREACH
        ]:
            return AuditSeverity.HIGH
        
        # 敏感数据相关事件
        if event_type in [
            ComplianceAuditEventType.SENSITIVE_DATA_DECRYPTED,
            ComplianceAuditEventType.SENSITIVE_DATA_ACCESSED
        ]:
            if sensitivity_level in ["secret", "top_secret"]:
                return AuditSeverity.HIGH
            elif sensitivity_level in ["confidential"]:
                return AuditSeverity.MEDIUM
            else:
                return AuditSeverity.LOW
        
        # 合规分析事件
        if event_type in [
            ComplianceAuditEventType.COMPLIANCE_ANALYSIS_STARTED,
            ComplianceAuditEventType.COMPLIANCE_ANALYSIS_COMPLETED
        ]:
            return AuditSeverity.MEDIUM
        
        # 默认级别
        return AuditSeverity.LOW
    
    def _determine_security_severity(self, threat_level: str) -> AuditSeverity:
        """确定安全事件严重级别"""
        severity_mapping = {
            "critical": AuditSeverity.HIGH,
            "high": AuditSeverity.HIGH,
            "medium": AuditSeverity.MEDIUM,
            "low": AuditSeverity.LOW
        }
        return severity_mapping.get(threat_level, AuditSeverity.MEDIUM)
    
    def _determine_behavior_severity(self, event_type: ComplianceAuditEventType) -> AuditSeverity:
        """确定行为事件严重级别"""
        # 权限变更事件
        if event_type in [
            ComplianceAuditEventType.USER_PERMISSION_CHANGED,
            ComplianceAuditEventType.USER_ROLE_CHANGED
        ]:
            return AuditSeverity.MEDIUM
        
        # 登录登出事件
        if event_type in [
            ComplianceAuditEventType.USER_LOGIN,
            ComplianceAuditEventType.USER_LOGOUT
        ]:
            return AuditSeverity.LOW
        
        # 默认级别
        return AuditSeverity.LOW
    
    async def _trigger_security_alert(self, event_type: ComplianceAuditEventType, user_id: str, details: Dict[str, Any]):
        """触发安全告警"""
        try:
            # 这里应该集成到告警系统
            alert_data = {
                "event_type": event_type.value,
                "user_id": user_id,
                "timestamp": datetime.utcnow().isoformat(),
                "details": details,
                "alert_level": "high" if event_type.value in self.audit_rules["real_time_alert_events"] else "medium"
            }
            
            # 记录告警
            logger.warning(f"安全告警触发: {event_type.value} by user {user_id}")
            
            # 这里可以发送到外部告警系统
            # await self._send_external_alert(alert_data)
            
        except Exception as e:
            logger.error(f"触发安全告警失败: {e}")
    
    async def _check_security_patterns(self, event_type: ComplianceAuditEventType, user_id: str, details: Dict[str, Any]):
        """检查安全模式"""
        try:
            # 检查可疑访问模式
            if event_type == ComplianceAuditEventType.SENSITIVE_DATA_ACCESSED:
                # 检查是否在异常时间访问
                current_hour = datetime.utcnow().hour
                if current_hour < 6 or current_hour > 22:
                    await self._log_suspicious_pattern("unusual_time_access", user_id, details)
            
            # 检查批量数据访问
            # 这里可以添加更多模式检测逻辑
            
        except Exception as e:
            logger.error(f"检查安全模式失败: {e}")
    
    async def _check_behavior_patterns(self, event_type: ComplianceAuditEventType, user_id: str, details: Dict[str, Any]):
        """检查行为模式"""
        try:
            # 检查权限提升模式
            if event_type == ComplianceAuditEventType.USER_ROLE_CHANGED:
                await self._log_suspicious_pattern("privilege_escalation", user_id, details)
            
            # 检查异常登录模式
            if event_type == ComplianceAuditEventType.USER_LOGIN:
                # 这里可以添加登录模式检测逻辑
                pass
            
        except Exception as e:
            logger.error(f"检查行为模式失败: {e}")
    
    async def _log_suspicious_pattern(self, pattern_type: str, user_id: str, details: Dict[str, Any]):
        """记录可疑模式"""
        try:
            await self.audit_service.log_audit_event(
                event_type=AuditEventType.SECURITY_VIOLATION,
                user_id=user_id,
                details={
                    "pattern_type": pattern_type,
                    "suspicious_activity": True,
                    "original_details": details,
                    "timestamp": datetime.utcnow().isoformat()
                },
                severity=AuditSeverity.MEDIUM,
                status=AuditStatus.SUCCESS,
                resource_type="security_pattern",
                action="suspicious_pattern_detected"
            )
            
            logger.warning(f"可疑模式检测: {pattern_type} by user {user_id}")
            
        except Exception as e:
            logger.error(f"记录可疑模式失败: {e}")
    
    async def get_compliance_audit_summary(self, 
                                         start_date: Optional[datetime] = None,
                                         end_date: Optional[datetime] = None,
                                         user_id: Optional[str] = None) -> Dict[str, Any]:
        """获取合规审计摘要"""
        try:
            # 这里应该查询数据库获取审计摘要
            # 简化实现，返回模拟数据
            summary = {
                "total_events": 0,
                "compliance_analysis_events": 0,
                "sensitive_data_events": 0,
                "security_events": 0,
                "user_behavior_events": 0,
                "high_severity_events": 0,
                "suspicious_patterns": 0,
                "date_range": {
                    "start": start_date.isoformat() if start_date else None,
                    "end": end_date.isoformat() if end_date else None
                },
                "generated_at": datetime.utcnow().isoformat()
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"获取合规审计摘要失败: {e}")
            raise
    
    async def export_audit_logs(self, 
                              start_date: Optional[datetime] = None,
                              end_date: Optional[datetime] = None,
                              event_types: Optional[List[str]] = None,
                              user_id: Optional[str] = None,
                              format: str = "json") -> Dict[str, Any]:
        """导出审计日志"""
        try:
            # 这里应该查询数据库并导出审计日志
            # 简化实现，返回模拟数据
            export_data = {
                "export_id": str(uuid4()),
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
                "event_types": event_types,
                "user_id": user_id,
                "format": format,
                "exported_at": datetime.utcnow().isoformat(),
                "file_path": f"/tmp/audit_export_{uuid4()}.{format}"
            }
            
            return export_data
            
        except Exception as e:
            logger.error(f"导出审计日志失败: {e}")
            raise


# 创建全局实例
compliance_audit_service = ComplianceAuditService()
