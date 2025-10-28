"""
基于角色的访问控制系统
为系统提供细粒度的权限控制
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from uuid import UUID, uuid4
from enum import Enum

from app.core.logging import get_logger
from app.services.audit_service_enhanced import AuditServiceEnhanced, AuditEventType, AuditSeverity, AuditStatus

logger = get_logger(__name__)


class Role(Enum):
    """用户角色枚举"""
    ADMIN = "admin"  # 系统管理员
    COMPLIANCE_MANAGER = "compliance_manager"  # 合规经理
    COMPLIANCE_ANALYST = "compliance_analyst"  # 合规分析师
    SENIOR_ANALYST = "senior_analyst"  # 高级分析师
    AUDITOR = "auditor"  # 审计员
    VIEWER = "viewer"  # 查看者
    GUEST = "guest"  # 访客


class Permission(Enum):
    """权限枚举"""
    # 合规分析权限
    COMPLIANCE_ANALYZE = "compliance:analyze"  # 合规分析
    COMPLIANCE_READ = "compliance:read"  # 查看合规报告
    COMPLIANCE_EXPORT = "compliance:export"  # 导出合规报告
    COMPLIANCE_DELETE = "compliance:delete"  # 删除合规报告
    
    # 敏感数据权限
    SENSITIVE_DATA_READ = "sensitive_data:read"  # 查看敏感数据
    SENSITIVE_DATA_ANALYZE = "sensitive_data:analyze"  # 分析敏感数据
    SENSITIVE_DATA_ENCRYPT = "sensitive_data:encrypt"  # 加密敏感数据
    SENSITIVE_DATA_DECRYPT = "sensitive_data:decrypt"  # 解密敏感数据
    
    # 审计日志权限
    AUDIT_READ = "audit:read"  # 查看审计日志
    AUDIT_EXPORT = "audit:export"  # 导出审计日志
    AUDIT_DELETE = "audit:delete"  # 删除审计日志
    
    # 系统管理权限
    SYSTEM_ADMIN = "system:admin"  # 系统管理
    USER_MANAGE = "user:manage"  # 用户管理
    ROLE_MANAGE = "role:manage"  # 角色管理
    PERMISSION_MANAGE = "permission:manage"  # 权限管理


class Resource(Enum):
    """资源枚举"""
    COMPLIANCE_ANALYSIS = "compliance_analysis"  # 合规分析
    SENSITIVE_DATA = "sensitive_data"  # 敏感数据
    AUDIT_LOGS = "audit_logs"  # 审计日志
    USER_MANAGEMENT = "user_management"  # 用户管理
    SYSTEM_CONFIG = "system_config"  # 系统配置


class Action(Enum):
    """操作枚举"""
    CREATE = "create"  # 创建
    READ = "read"  # 读取
    UPDATE = "update"  # 更新
    DELETE = "delete"  # 删除
    EXPORT = "export"  # 导出
    ANALYZE = "analyze"  # 分析
    ENCRYPT = "encrypt"  # 加密
    DECRYPT = "decrypt"  # 解密


class RoleBasedAccessControl:
    """基于角色的访问控制系统"""
    
    def __init__(self):
        self.audit_service = AuditServiceEnhanced()
        
        # 初始化角色权限映射
        self._init_role_permissions()
        
        # 初始化资源权限映射
        self._init_resource_permissions()
        
        # 初始化数据敏感级别权限
        self._init_sensitivity_permissions()
    
    def _init_role_permissions(self):
        """初始化角色权限映射"""
        self.role_permissions = {
            Role.ADMIN: {
                Permission.COMPLIANCE_ANALYZE,
                Permission.COMPLIANCE_READ,
                Permission.COMPLIANCE_EXPORT,
                Permission.COMPLIANCE_DELETE,
                Permission.SENSITIVE_DATA_READ,
                Permission.SENSITIVE_DATA_ANALYZE,
                Permission.SENSITIVE_DATA_ENCRYPT,
                Permission.SENSITIVE_DATA_DECRYPT,
                Permission.AUDIT_READ,
                Permission.AUDIT_EXPORT,
                Permission.AUDIT_DELETE,
                Permission.SYSTEM_ADMIN,
                Permission.USER_MANAGE,
                Permission.ROLE_MANAGE,
                Permission.PERMISSION_MANAGE
            },
            Role.COMPLIANCE_MANAGER: {
                Permission.COMPLIANCE_ANALYZE,
                Permission.COMPLIANCE_READ,
                Permission.COMPLIANCE_EXPORT,
                Permission.SENSITIVE_DATA_READ,
                Permission.SENSITIVE_DATA_ANALYZE,
                Permission.SENSITIVE_DATA_ENCRYPT,
                Permission.SENSITIVE_DATA_DECRYPT,
                Permission.AUDIT_READ,
                Permission.AUDIT_EXPORT,
                Permission.USER_MANAGE
            },
            Role.SENIOR_ANALYST: {
                Permission.COMPLIANCE_ANALYZE,
                Permission.COMPLIANCE_READ,
                Permission.COMPLIANCE_EXPORT,
                Permission.SENSITIVE_DATA_READ,
                Permission.SENSITIVE_DATA_ANALYZE,
                Permission.SENSITIVE_DATA_ENCRYPT,
                Permission.SENSITIVE_DATA_DECRYPT,
                Permission.AUDIT_READ
            },
            Role.COMPLIANCE_ANALYST: {
                Permission.COMPLIANCE_ANALYZE,
                Permission.COMPLIANCE_READ,
                Permission.COMPLIANCE_EXPORT,
                Permission.SENSITIVE_DATA_READ,
                Permission.SENSITIVE_DATA_ANALYZE,
                Permission.AUDIT_READ
            },
            Role.AUDITOR: {
                Permission.COMPLIANCE_READ,
                Permission.AUDIT_READ,
                Permission.AUDIT_EXPORT
            },
            Role.VIEWER: {
                Permission.COMPLIANCE_READ,
                Permission.AUDIT_READ
            },
            Role.GUEST: {
                Permission.COMPLIANCE_READ
            }
        }
    
    def _init_resource_permissions(self):
        """初始化资源权限映射"""
        self.resource_permissions = {
            Resource.COMPLIANCE_ANALYSIS: {
                Action.CREATE: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST],
                Action.READ: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST, Role.AUDITOR, Role.VIEWER, Role.GUEST],
                Action.UPDATE: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST],
                Action.DELETE: [Role.ADMIN, Role.COMPLIANCE_MANAGER],
                Action.EXPORT: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST, Role.AUDITOR]
            },
            Resource.SENSITIVE_DATA: {
                Action.READ: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST],
                Action.ANALYZE: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST],
                Action.ENCRYPT: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST],
                Action.DECRYPT: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST]
            },
            Resource.AUDIT_LOGS: {
                Action.READ: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST, Role.AUDITOR, Role.VIEWER],
                Action.EXPORT: [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.AUDITOR],
                Action.DELETE: [Role.ADMIN]
            },
            Resource.USER_MANAGEMENT: {
                Action.CREATE: [Role.ADMIN, Role.COMPLIANCE_MANAGER],
                Action.READ: [Role.ADMIN, Role.COMPLIANCE_MANAGER],
                Action.UPDATE: [Role.ADMIN, Role.COMPLIANCE_MANAGER],
                Action.DELETE: [Role.ADMIN]
            },
            Resource.SYSTEM_CONFIG: {
                Action.READ: [Role.ADMIN],
                Action.UPDATE: [Role.ADMIN]
            }
        }
    
    def _init_sensitivity_permissions(self):
        """初始化数据敏感级别权限"""
        self.sensitivity_permissions = {
            "public": [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST, Role.AUDITOR, Role.VIEWER, Role.GUEST],
            "internal": [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST, Role.AUDITOR, Role.VIEWER],
            "confidential": [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST, Role.COMPLIANCE_ANALYST, Role.AUDITOR],
            "secret": [Role.ADMIN, Role.COMPLIANCE_MANAGER, Role.SENIOR_ANALYST],
            "top_secret": [Role.ADMIN, Role.COMPLIANCE_MANAGER]
        }
    
    async def check_permission(self, 
                             user_id: str, 
                             user_roles: List[Role], 
                             resource: Resource, 
                             action: Action,
                             data_sensitivity: Optional[str] = None) -> bool:
        """检查用户权限"""
        try:
            # 1. 检查资源权限
            if resource not in self.resource_permissions:
                logger.warning(f"未知资源: {resource}")
                return False
            
            if action not in self.resource_permissions[resource]:
                logger.warning(f"资源 {resource} 不支持操作 {action}")
                return False
            
            allowed_roles = self.resource_permissions[resource][action]
            
            # 2. 检查用户角色是否在允许的角色列表中
            if not any(role in allowed_roles for role in user_roles):
                logger.warning(f"用户角色 {user_roles} 没有权限访问资源 {resource} 执行操作 {action}")
                return False
            
            # 3. 检查数据敏感级别权限
            if data_sensitivity:
                if data_sensitivity not in self.sensitivity_permissions:
                    logger.warning(f"未知数据敏感级别: {data_sensitivity}")
                    return False
                
                sensitivity_allowed_roles = self.sensitivity_permissions[data_sensitivity]
                if not any(role in sensitivity_allowed_roles for role in user_roles):
                    logger.warning(f"用户角色 {user_roles} 没有权限访问 {data_sensitivity} 级别的数据")
                    return False
            
            # 4. 记录权限检查
            await self.audit_service.log_audit_event(
                event_type=AuditEventType.ACCESS_CHECK,
                user_id=user_id,
                details={
                    "user_roles": [role.value for role in user_roles],
                    "resource": resource.value,
                    "action": action.value,
                    "data_sensitivity": data_sensitivity,
                    "access_granted": True
                },
                severity=AuditSeverity.LOW,
                status=AuditStatus.SUCCESS
            )
            
            return True
            
        except Exception as e:
            logger.error(f"权限检查失败: {e}")
            await self.audit_service.log_audit_event(
                event_type=AuditEventType.ACCESS_CHECK,
                user_id=user_id,
                details={
                    "user_roles": [role.value for role in user_roles],
                    "resource": resource.value,
                    "action": action.value,
                    "error": str(e),
                    "access_granted": False
                },
                severity=AuditSeverity.HIGH,
                status=AuditStatus.FAILURE
            )
            return False
    
    async def get_user_permissions(self, user_roles: List[Role]) -> Set[Permission]:
        """获取用户权限列表"""
        permissions = set()
        
        for role in user_roles:
            if role in self.role_permissions:
                permissions.update(self.role_permissions[role])
        
        return permissions
    
    async def get_role_permissions(self, role: Role) -> Set[Permission]:
        """获取角色权限列表"""
        return self.role_permissions.get(role, set())
    
    async def add_role_permission(self, role: Role, permission: Permission) -> bool:
        """为角色添加权限"""
        try:
            if role not in self.role_permissions:
                self.role_permissions[role] = set()
            
            self.role_permissions[role].add(permission)
            
            # 记录权限变更
            await self.audit_service.log_audit_event(
                event_type=AuditEventType.PERMISSION_CHANGED,
                user_id="system",
                details={
                    "role": role.value,
                    "permission": permission.value,
                    "action": "add"
                },
                severity=AuditSeverity.MEDIUM,
                status=AuditStatus.SUCCESS
            )
            
            return True
            
        except Exception as e:
            logger.error(f"添加角色权限失败: {e}")
            return False
    
    async def remove_role_permission(self, role: Role, permission: Permission) -> bool:
        """移除角色权限"""
        try:
            if role in self.role_permissions:
                self.role_permissions[role].discard(permission)
            
            # 记录权限变更
            await self.audit_service.log_audit_event(
                event_type=AuditEventType.PERMISSION_CHANGED,
                user_id="system",
                details={
                    "role": role.value,
                    "permission": permission.value,
                    "action": "remove"
                },
                severity=AuditSeverity.MEDIUM,
                status=AuditStatus.SUCCESS
            )
            
            return True
            
        except Exception as e:
            logger.error(f"移除角色权限失败: {e}")
            return False
    
    async def get_resource_access_roles(self, resource: Resource, action: Action) -> List[Role]:
        """获取资源操作允许的角色列表"""
        if resource in self.resource_permissions and action in self.resource_permissions[resource]:
            return self.resource_permissions[resource][action]
        return []
    
    async def get_sensitivity_access_roles(self, sensitivity_level: str) -> List[Role]:
        """获取数据敏感级别允许的角色列表"""
        return self.sensitivity_permissions.get(sensitivity_level, [])
    
    async def validate_user_access(self, 
                                 user_id: str, 
                                 user_roles: List[Role], 
                                 resource: Resource, 
                                 action: Action,
                                 data_sensitivity: Optional[str] = None) -> Dict[str, Any]:
        """验证用户访问权限并返回详细信息"""
        try:
            # 检查权限
            has_permission = await self.check_permission(
                user_id=user_id,
                user_roles=user_roles,
                resource=resource,
                action=action,
                data_sensitivity=data_sensitivity
            )
            
            # 获取用户权限列表
            user_permissions = await self.get_user_permissions(user_roles)
            
            # 获取资源允许的角色
            allowed_roles = await self.get_resource_access_roles(resource, action)
            
            # 获取数据敏感级别允许的角色
            sensitivity_allowed_roles = []
            if data_sensitivity:
                sensitivity_allowed_roles = await self.get_sensitivity_access_roles(data_sensitivity)
            
            return {
                "has_permission": has_permission,
                "user_roles": [role.value for role in user_roles],
                "user_permissions": [perm.value for perm in user_permissions],
                "resource": resource.value,
                "action": action.value,
                "data_sensitivity": data_sensitivity,
                "allowed_roles": [role.value for role in allowed_roles],
                "sensitivity_allowed_roles": [role.value for role in sensitivity_allowed_roles],
                "validation_timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"用户访问验证失败: {e}")
            return {
                "has_permission": False,
                "error": str(e),
                "validation_timestamp": datetime.utcnow().isoformat()
            }


# 创建全局实例
rbac_service = RoleBasedAccessControl()
