"""
实时监控API接口
提供合规系统的实时监控和告警功能
"""

import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from fastapi.responses import JSONResponse

from app.services.real_time_monitoring import (
    real_time_monitoring_service,
    AlertLevel,
    AlertType,
    MonitoringAlert
)
from app.core.auth import get_current_active_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/monitoring", tags=["real-time-monitoring"])


@router.get("/health")
async def health_check():
    """实时监控服务健康检查"""
    try:
        return {
            "status": "healthy",
            "service": "real_time_monitoring",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start")
async def start_monitoring(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    启动实时监控
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        dict: 启动结果
    """
    try:
        await real_time_monitoring_service.start_monitoring()
        
        logger.info(f"实时监控已启动: user_id={current_user['id']}")
        return {
            "success": True,
            "message": "实时监控已启动",
            "started_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"启动实时监控失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"启动监控失败: {str(e)}")


@router.post("/stop")
async def stop_monitoring(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    停止实时监控
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        dict: 停止结果
    """
    try:
        await real_time_monitoring_service.stop_monitoring()
        
        logger.info(f"实时监控已停止: user_id={current_user['id']}")
        return {
            "success": True,
            "message": "实时监控已停止",
            "stopped_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"停止实时监控失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"停止监控失败: {str(e)}")


@router.get("/status")
async def get_monitoring_status(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取监控状态
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        dict: 监控状态
    """
    try:
        status = await real_time_monitoring_service.get_monitoring_status()
        return status
        
    except Exception as e:
        logger.error(f"获取监控状态失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取状态失败: {str(e)}")


@router.get("/metrics")
async def get_current_metrics(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取当前监控指标
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        dict: 当前指标
    """
    try:
        metrics = await real_time_monitoring_service.get_current_metrics()
        
        return {
            "timestamp": metrics.timestamp.isoformat(),
            "total_analyses": metrics.total_analyses,
            "high_risk_count": metrics.high_risk_count,
            "compliance_rate": metrics.compliance_rate,
            "average_risk_score": metrics.average_risk_score,
            "active_alerts": metrics.active_alerts,
            "system_health": metrics.system_health,
            "response_time": metrics.response_time,
            "error_rate": metrics.error_rate
        }
        
    except Exception as e:
        logger.error(f"获取监控指标失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取指标失败: {str(e)}")


@router.get("/alerts")
async def get_alerts(
    level: Optional[AlertLevel] = Query(None, description="告警级别过滤"),
    type: Optional[AlertType] = Query(None, description="告警类型过滤"),
    is_resolved: Optional[bool] = Query(None, description="是否已解决过滤"),
    limit: int = Query(100, ge=1, le=1000, description="返回数量限制"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取告警列表
    
    Args:
        level: 告警级别过滤
        type: 告警类型过滤
        is_resolved: 是否已解决过滤
        limit: 返回数量限制
        current_user: 当前用户信息
        
    Returns:
        List[Dict]: 告警列表
    """
    try:
        alerts = await real_time_monitoring_service.get_alerts(
            level=level,
            type=type,
            is_resolved=is_resolved,
            limit=limit
        )
        
        return [
            {
                "id": alert.id,
                "type": alert.type.value,
                "level": alert.level.value,
                "title": alert.title,
                "message": alert.message,
                "timestamp": alert.timestamp.isoformat(),
                "user_id": str(alert.user_id) if alert.user_id else None,
                "analysis_id": str(alert.analysis_id) if alert.analysis_id else None,
                "is_resolved": alert.is_resolved,
                "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None,
                "metadata": alert.metadata
            }
            for alert in alerts
        ]
        
    except Exception as e:
        logger.error(f"获取告警列表失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取告警失败: {str(e)}")


@router.put("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: str,
    resolution_notes: str = "",
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    解决告警
    
    Args:
        alert_id: 告警ID
        resolution_notes: 解决说明
        current_user: 当前用户信息
        
    Returns:
        dict: 解决结果
    """
    try:
        success = await real_time_monitoring_service.resolve_alert(
            alert_id=alert_id,
            resolution_notes=resolution_notes
        )
        
        if not success:
            raise HTTPException(status_code=404, detail="告警不存在")
        
        logger.info(f"告警已解决: alert_id={alert_id}, user_id={current_user['id']}")
        return {
            "success": True,
            "message": "告警已解决",
            "resolved_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"解决告警失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"解决告警失败: {str(e)}")


@router.put("/thresholds")
async def update_alert_thresholds(
    thresholds: Dict[str, float],
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    更新告警阈值
    
    Args:
        thresholds: 新的阈值配置
        current_user: 当前用户信息
        
    Returns:
        dict: 更新结果
    """
    try:
        await real_time_monitoring_service.update_alert_thresholds(thresholds)
        
        logger.info(f"告警阈值已更新: {thresholds}, user_id={current_user['id']}")
        return {
            "success": True,
            "message": "告警阈值已更新",
            "updated_at": datetime.utcnow().isoformat(),
            "thresholds": thresholds
        }
        
    except Exception as e:
        logger.error(f"更新告警阈值失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"更新阈值失败: {str(e)}")


@router.get("/dashboard")
async def get_monitoring_dashboard(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取监控仪表盘数据
    
    Args:
        current_user: 当前用户信息
        
    Returns:
        dict: 仪表盘数据
    """
    try:
        # 获取当前指标
        metrics = await real_time_monitoring_service.get_current_metrics()
        
        # 获取活跃告警
        active_alerts = await real_time_monitoring_service.get_alerts(
            is_resolved=False,
            limit=10
        )
        
        # 获取告警统计
        all_alerts = await real_time_monitoring_service.get_alerts(limit=1000)
        alert_stats = {
            "total": len(all_alerts),
            "active": len(active_alerts),
            "resolved": len([a for a in all_alerts if a.is_resolved]),
            "by_level": {
                level.value: len([a for a in active_alerts if a.level == level])
                for level in AlertLevel
            },
            "by_type": {
                type.value: len([a for a in active_alerts if a.type == type])
                for type in AlertType
            }
        }
        
        # 获取系统健康状态
        system_health = "healthy"
        if metrics.error_rate > 0.1:
            system_health = "degraded"
        elif metrics.response_time > 10:
            system_health = "slow"
        elif len(active_alerts) > 5:
            system_health = "warning"
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "system_health": system_health,
            "metrics": {
                "total_analyses": metrics.total_analyses,
                "high_risk_count": metrics.high_risk_count,
                "compliance_rate": metrics.compliance_rate,
                "average_risk_score": metrics.average_risk_score,
                "response_time": metrics.response_time,
                "error_rate": metrics.error_rate
            },
            "alerts": {
                "summary": alert_stats,
                "recent": [
                    {
                        "id": alert.id,
                        "type": alert.type.value,
                        "level": alert.level.value,
                        "title": alert.title,
                        "message": alert.message,
                        "timestamp": alert.timestamp.isoformat(),
                        "is_resolved": alert.is_resolved
                    }
                    for alert in active_alerts[:5]
                ]
            },
            "recommendations": await _generate_recommendations(metrics, active_alerts)
        }
        
    except Exception as e:
        logger.error(f"获取监控仪表盘失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取仪表盘失败: {str(e)}")


async def _generate_recommendations(metrics, active_alerts) -> List[Dict[str, str]]:
    """生成监控建议"""
    recommendations = []
    
    if metrics.compliance_rate < 0.8:
        recommendations.append({
            "type": "compliance",
            "priority": "high",
            "title": "合规率过低",
            "description": f"当前合规率为 {metrics.compliance_rate:.1%}，建议检查合规规则和流程"
        })
    
    if metrics.average_risk_score > 7.0:
        recommendations.append({
            "type": "risk",
            "priority": "medium",
            "title": "平均风险评分过高",
            "description": f"当前平均风险评分为 {metrics.average_risk_score:.1f}，建议加强风险控制措施"
        })
    
    if metrics.response_time > 5.0:
        recommendations.append({
            "type": "performance",
            "priority": "medium",
            "title": "响应时间过长",
            "description": f"当前响应时间为 {metrics.response_time:.1f}秒，建议优化系统性能"
        })
    
    if len(active_alerts) > 3:
        recommendations.append({
            "type": "alerts",
            "priority": "high",
            "title": "活跃告警过多",
            "description": f"当前有 {len(active_alerts)} 个活跃告警，建议及时处理"
        })
    
    return recommendations


@router.get("/export/alerts")
async def export_alerts(
    format: str = Query("json", description="导出格式"),
    level: Optional[AlertLevel] = Query(None, description="告警级别过滤"),
    type: Optional[AlertType] = Query(None, description="告警类型过滤"),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    导出告警数据
    
    Args:
        format: 导出格式
        level: 告警级别过滤
        type: 告警类型过滤
        current_user: 当前用户信息
        
    Returns:
        JSONResponse: 导出的数据
    """
    try:
        alerts = await real_time_monitoring_service.get_alerts(
            level=level,
            type=type,
            limit=1000
        )
        
        if format == "csv":
            # 生成CSV格式
            csv_data = "ID,Type,Level,Title,Message,Timestamp,User ID,Analysis ID,Resolved,Resolved At\n"
            for alert in alerts:
                csv_data += f"{alert.id},{alert.type.value},{alert.level.value},{alert.title},{alert.message},{alert.timestamp.isoformat()},{alert.user_id},{alert.analysis_id},{alert.is_resolved},{alert.resolved_at}\n"
            
            return JSONResponse(
                content={"data": csv_data},
                headers={"Content-Type": "text/csv"}
            )
        else:
            # 返回JSON格式
            return [
                {
                    "id": alert.id,
                    "type": alert.type.value,
                    "level": alert.level.value,
                    "title": alert.title,
                    "message": alert.message,
                    "timestamp": alert.timestamp.isoformat(),
                    "user_id": str(alert.user_id) if alert.user_id else None,
                    "analysis_id": str(alert.analysis_id) if alert.analysis_id else None,
                    "is_resolved": alert.is_resolved,
                    "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None,
                    "metadata": alert.metadata
                }
                for alert in alerts
            ]
        
    except Exception as e:
        logger.error(f"导出告警数据失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"导出数据失败: {str(e)}")
