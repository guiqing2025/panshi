"""
访问控制API
提供基于角色的访问控制功能
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status, Request
from pydantic import BaseModel, Field

from app.core.logging import get_logger
from app.core.security import get_current_active_user
from app.services.role_based_access_control import (
    rbac_service, 
    Role, 
    Permission, 
    Resource, 
    Action
)

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/access-control", tags=["Access Control"])


# 请求模型
class PermissionCheckRequest(BaseModel):
    """权限检查请求"""
    resource: str = Field(..., description="资源名称")
    action: str = Field(..., description="操作类型")
    data_sensitivity: Optional[str] = Field(None, description="数据敏感级别")


class RolePermissionRequest(BaseModel):
    """角色权限请求"""
    role: str = Field(..., description="角色名称")
    permission: str = Field(..., description="权限名称")


class UserAccessRequest(BaseModel):
    """用户访问请求"""
    user_roles: List[str] = Field(..., description="用户角色列表")
    resource: str = Field(..., description="资源名称")
    action: str = Field(..., description="操作类型")
    data_sensitivity: Optional[str] = Field(None, description="数据敏感级别")


# 响应模型
class PermissionCheckResponse(BaseModel):
    """权限检查响应"""
    has_permission: bool
    user_roles: List[str]
    resource: str
    action: str
    data_sensitivity: Optional[str]
    allowed_roles: List[str]
    sensitivity_allowed_roles: List[str]
    validation_timestamp: str


class UserPermissionsResponse(BaseModel):
    """用户权限响应"""
    user_roles: List[str]
    permissions: List[str]
    role_permissions: Dict[str, List[str]]
    timestamp: str


class RolePermissionsResponse(BaseModel):
    """角色权限响应"""
    role: str
    permissions: List[str]
    timestamp: str


class ResourceAccessResponse(BaseModel):
    """资源访问响应"""
    resource: str
    action: str
    allowed_roles: List[str]
    timestamp: str


class AccessControlHealthResponse(BaseModel):
    """访问控制健康检查响应"""
    status: str
    roles_count: int
    permissions_count: int
    resources_count: int
    actions_count: int
    timestamp: str


@router.get("/health", response_model=AccessControlHealthResponse)
async def access_control_health_check():
    """访问控制健康检查"""
    try:
        return AccessControlHealthResponse(
            status="healthy",
            roles_count=len(Role),
            permissions_count=len(Permission),
            resources_count=len(Resource),
            actions_count=len(Action),
            timestamp=datetime.utcnow().isoformat()
        )
    except Exception as e:
        logger.error(f"访问控制健康检查失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"访问控制健康检查失败: {str(e)}"
        )


@router.post("/check-permission", response_model=PermissionCheckResponse)
async def check_user_permission(
    request: PermissionCheckRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """检查用户权限"""
    try:
        # 验证资源
        try:
            resource = Resource(request.resource)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的资源: {request.resource}"
            )
        
        # 验证操作
        try:
            action = Action(request.action)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的操作: {request.action}"
            )
        
        # 获取用户角色（这里应该从数据库获取，简化实现）
        user_roles = [Role.COMPLIANCE_ANALYST]  # 默认角色
        
        # 检查权限
        has_permission = await rbac_service.check_permission(
            user_id=current_user["id"],
            user_roles=user_roles,
            resource=resource,
            action=action,
            data_sensitivity=request.data_sensitivity
        )
        
        # 获取详细信息
        validation_info = await rbac_service.validate_user_access(
            user_id=current_user["id"],
            user_roles=user_roles,
            resource=resource,
            action=action,
            data_sensitivity=request.data_sensitivity
        )
        
        return PermissionCheckResponse(
            has_permission=has_permission,
            user_roles=validation_info.get("user_roles", []),
            resource=validation_info.get("resource", ""),
            action=validation_info.get("action", ""),
            data_sensitivity=validation_info.get("data_sensitivity"),
            allowed_roles=validation_info.get("allowed_roles", []),
            sensitivity_allowed_roles=validation_info.get("sensitivity_allowed_roles", []),
            validation_timestamp=validation_info.get("validation_timestamp", "")
        )
        
    except Exception as e:
        logger.error(f"权限检查失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"权限检查失败: {str(e)}"
        )


@router.get("/user-permissions", response_model=UserPermissionsResponse)
async def get_user_permissions(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取用户权限"""
    try:
        # 获取用户角色（这里应该从数据库获取，简化实现）
        user_roles = [Role.COMPLIANCE_ANALYST]  # 默认角色
        
        # 获取用户权限
        user_permissions = await rbac_service.get_user_permissions(user_roles)
        
        # 获取角色权限映射
        role_permissions = {}
        for role in user_roles:
            role_perms = await rbac_service.get_role_permissions(role)
            role_permissions[role.value] = [perm.value for perm in role_perms]
        
        return UserPermissionsResponse(
            user_roles=[role.value for role in user_roles],
            permissions=[perm.value for perm in user_permissions],
            role_permissions=role_permissions,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"获取用户权限失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户权限失败: {str(e)}"
        )


@router.get("/role-permissions/{role_name}", response_model=RolePermissionsResponse)
async def get_role_permissions(
    role_name: str,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取角色权限"""
    try:
        # 验证角色
        try:
            role = Role(role_name)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的角色: {role_name}"
            )
        
        # 获取角色权限
        role_permissions = await rbac_service.get_role_permissions(role)
        
        return RolePermissionsResponse(
            role=role.value,
            permissions=[perm.value for perm in role_permissions],
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"获取角色权限失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取角色权限失败: {str(e)}"
        )


@router.get("/resource-access/{resource_name}/{action_name}", response_model=ResourceAccessResponse)
async def get_resource_access(
    resource_name: str,
    action_name: str,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取资源访问权限"""
    try:
        # 验证资源
        try:
            resource = Resource(resource_name)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的资源: {resource_name}"
            )
        
        # 验证操作
        try:
            action = Action(action_name)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的操作: {action_name}"
            )
        
        # 获取资源访问角色
        allowed_roles = await rbac_service.get_resource_access_roles(resource, action)
        
        return ResourceAccessResponse(
            resource=resource.value,
            action=action.value,
            allowed_roles=[role.value for role in allowed_roles],
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"获取资源访问权限失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取资源访问权限失败: {str(e)}"
        )


@router.post("/add-role-permission")
async def add_role_permission(
    request: RolePermissionRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """为角色添加权限"""
    try:
        # 验证角色
        try:
            role = Role(request.role)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的角色: {request.role}"
            )
        
        # 验证权限
        try:
            permission = Permission(request.permission)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的权限: {request.permission}"
            )
        
        # 添加权限
        success = await rbac_service.add_role_permission(role, permission)
        
        if success:
            return {
                "message": f"成功为角色 {role.value} 添加权限 {permission.value}",
                "role": role.value,
                "permission": permission.value,
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="添加角色权限失败"
            )
        
    except Exception as e:
        logger.error(f"添加角色权限失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"添加角色权限失败: {str(e)}"
        )


@router.post("/remove-role-permission")
async def remove_role_permission(
    request: RolePermissionRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """移除角色权限"""
    try:
        # 验证角色
        try:
            role = Role(request.role)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的角色: {request.role}"
            )
        
        # 验证权限
        try:
            permission = Permission(request.permission)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的权限: {request.permission}"
            )
        
        # 移除权限
        success = await rbac_service.remove_role_permission(role, permission)
        
        if success:
            return {
                "message": f"成功从角色 {role.value} 移除权限 {permission.value}",
                "role": role.value,
                "permission": permission.value,
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="移除角色权限失败"
            )
        
    except Exception as e:
        logger.error(f"移除角色权限失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"移除角色权限失败: {str(e)}"
        )


@router.get("/sensitivity-roles/{sensitivity_level}")
async def get_sensitivity_roles(
    sensitivity_level: str,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取数据敏感级别允许的角色"""
    try:
        # 获取敏感级别允许的角色
        allowed_roles = await rbac_service.get_sensitivity_access_roles(sensitivity_level)
        
        return {
            "sensitivity_level": sensitivity_level,
            "allowed_roles": [role.value for role in allowed_roles],
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"获取敏感级别角色失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取敏感级别角色失败: {str(e)}"
        )


@router.get("/available-roles")
async def get_available_roles(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取可用角色列表"""
    try:
        return {
            "roles": [role.value for role in Role],
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"获取可用角色失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取可用角色失败: {str(e)}"
        )


@router.get("/available-permissions")
async def get_available_permissions(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取可用权限列表"""
    try:
        return {
            "permissions": [perm.value for perm in Permission],
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"获取可用权限失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取可用权限失败: {str(e)}"
        )


@router.get("/available-resources")
async def get_available_resources(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取可用资源列表"""
    try:
        return {
            "resources": [resource.value for resource in Resource],
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"获取可用资源失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取可用资源失败: {str(e)}"
        )


@router.get("/available-actions")
async def get_available_actions(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取可用操作列表"""
    try:
        return {
            "actions": [action.value for action in Action],
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"获取可用操作失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取可用操作失败: {str(e)}"
        )
