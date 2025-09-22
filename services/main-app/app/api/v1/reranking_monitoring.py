"""
重排序服务监控API端点
"""

import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field

from app.services.reranking_monitor import reranking_monitor
from app.core.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reranking-monitoring", tags=["reranking-monitoring"])


class MonitoringConfigRequest(BaseModel):
    """监控配置请求"""
    enabled: bool = Field(..., description="是否启用监控")
    check_interval: int = Field(..., description="检查间隔（秒）")
    alert_thresholds: Dict[str, Any] = Field(..., description="告警阈值")


@router.get("/health")
async def get_health_status(current_user: dict = Depends(get_current_user)):
    """获取重排序服务健康状态"""
    try:
        health_status = await reranking_monitor.get_health_status()
        return {
            "service": "reranking-monitoring",
            "health": health_status
        }
    except Exception as e:
        logger.error(f"获取健康状态失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取健康状态失败: {str(e)}")


@router.get("/performance")
async def get_performance_summary(current_user: dict = Depends(get_current_user)):
    """获取重排序服务性能摘要"""
    try:
        performance_summary = await reranking_monitor.get_performance_summary()
        return {
            "service": "reranking-monitoring",
            "performance": performance_summary
        }
    except Exception as e:
        logger.error(f"获取性能摘要失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取性能摘要失败: {str(e)}")


@router.get("/alerts")
async def get_alerts(
    unresolved_only: bool = Query(default=True, description="仅显示未解决的告警"),
    current_user: dict = Depends(get_current_user)
):
    """获取告警列表"""
    try:
        alerts = await reranking_monitor.get_alerts(unresolved_only=unresolved_only)
        return {
            "service": "reranking-monitoring",
            "alerts": alerts,
            "total_count": len(alerts)
        }
    except Exception as e:
        logger.error(f"获取告警列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取告警列表失败: {str(e)}")


@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: str,
    current_user: dict = Depends(get_current_user)
):
    """解决告警"""
    try:
        success = await reranking_monitor.resolve_alert(alert_id)
        
        if success:
            logger.info(f"用户 {current_user.get('email', 'unknown')} 解决了告警: {alert_id}")
            return {
                "status": "success",
                "message": f"告警 {alert_id} 已解决"
            }
        else:
            return {
                "status": "not_found",
                "message": f"告警 {alert_id} 不存在或已解决"
            }
    except Exception as e:
        logger.error(f"解决告警失败: {e}")
        raise HTTPException(status_code=500, detail=f"解决告警失败: {str(e)}")


@router.get("/dashboard")
async def get_monitoring_dashboard(current_user: dict = Depends(get_current_user)):
    """获取监控仪表盘数据"""
    try:
        dashboard_data = await reranking_monitor.get_monitoring_dashboard_data()
        return {
            "service": "reranking-monitoring",
            "dashboard": dashboard_data
        }
    except Exception as e:
        logger.error(f"获取监控仪表盘数据失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取监控仪表盘数据失败: {str(e)}")


@router.post("/start")
async def start_monitoring(current_user: dict = Depends(get_current_user)):
    """启动重排序服务监控"""
    try:
        await reranking_monitor.start_monitoring()
        logger.info(f"用户 {current_user.get('email', 'unknown')} 启动了重排序服务监控")
        
        return {
            "status": "success",
            "message": "重排序服务监控已启动"
        }
    except Exception as e:
        logger.error(f"启动监控失败: {e}")
        raise HTTPException(status_code=500, detail=f"启动监控失败: {str(e)}")


@router.post("/stop")
async def stop_monitoring(current_user: dict = Depends(get_current_user)):
    """停止重排序服务监控"""
    try:
        await reranking_monitor.stop_monitoring()
        logger.info(f"用户 {current_user.get('email', 'unknown')} 停止了重排序服务监控")
        
        return {
            "status": "success",
            "message": "重排序服务监控已停止"
        }
    except Exception as e:
        logger.error(f"停止监控失败: {e}")
        raise HTTPException(status_code=500, detail=f"停止监控失败: {str(e)}")


@router.post("/config")
async def update_monitoring_config(
    request: MonitoringConfigRequest,
    current_user: dict = Depends(get_current_user)
):
    """更新监控配置"""
    try:
        # 验证配置参数
        if request.check_interval < 10:
            raise HTTPException(status_code=400, detail="检查间隔不能少于10秒")
        
        # 更新配置
        reranking_monitor.monitoring_enabled = request.enabled
        reranking_monitor.check_interval = request.check_interval
        reranking_monitor.alert_thresholds.update(request.alert_thresholds)
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 更新了监控配置")
        
        return {
            "status": "success",
            "message": "监控配置已更新",
            "new_config": {
                "enabled": reranking_monitor.monitoring_enabled,
                "check_interval": reranking_monitor.check_interval,
                "alert_thresholds": reranking_monitor.alert_thresholds
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新监控配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"更新监控配置失败: {str(e)}")


@router.get("/config")
async def get_monitoring_config(current_user: dict = Depends(get_current_user)):
    """获取监控配置"""
    try:
        return {
            "service": "reranking-monitoring",
            "config": {
                "enabled": reranking_monitor.monitoring_enabled,
                "check_interval": reranking_monitor.check_interval,
                "alert_thresholds": reranking_monitor.alert_thresholds
            }
        }
    except Exception as e:
        logger.error(f"获取监控配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取监控配置失败: {str(e)}")


@router.get("/stats")
async def get_monitoring_stats(current_user: dict = Depends(get_current_user)):
    """获取监控统计信息"""
    try:
        stats = reranking_monitor.get_stats()
        return {
            "service": "reranking-monitoring",
            "stats": stats
        }
    except Exception as e:
        logger.error(f"获取监控统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取监控统计失败: {str(e)}")


@router.post("/test")
async def test_monitoring(
    current_user: dict = Depends(get_current_user)
):
    """测试监控功能"""
    try:
        # 执行一次健康检查
        await reranking_monitor._perform_health_check()
        
        # 更新性能指标
        await reranking_monitor._update_performance_metrics()
        
        # 获取测试结果
        health_status = await reranking_monitor.get_health_status()
        performance_summary = await reranking_monitor.get_performance_summary()
        
        logger.info(f"用户 {current_user.get('email', 'unknown')} 测试了监控功能")
        
        return {
            "status": "success",
            "message": "监控功能测试完成",
            "test_results": {
                "health_status": health_status,
                "performance_summary": performance_summary,
                "monitoring_stats": reranking_monitor.get_stats()
            }
        }
    except Exception as e:
        logger.error(f"测试监控功能失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试监控功能失败: {str(e)}")


@router.get("/history/health")
async def get_health_history(
    hours: int = Query(default=24, description="获取最近几小时的数据"),
    current_user: dict = Depends(get_current_user)
):
    """获取健康状态历史"""
    try:
        if hours <= 0 or hours > 168:  # 最多7天
            raise HTTPException(status_code=400, detail="时间范围必须在1-168小时之间")
        
        # 计算时间范围
        import time
        current_time = time.time()
        cutoff_time = current_time - (hours * 3600)
        
        # 过滤历史数据
        filtered_history = [
            {
                "timestamp": h.timestamp,
                "status": h.status,
                "response_time_ms": h.response_time_ms,
                "model_available": h.model_available,
                "api_accessible": h.api_accessible,
                "error_message": h.error_message
            }
            for h in reranking_monitor.health_history
            if h.timestamp > cutoff_time
        ]
        
        return {
            "service": "reranking-monitoring",
            "health_history": filtered_history,
            "time_range_hours": hours,
            "total_records": len(filtered_history)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取健康状态历史失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取健康状态历史失败: {str(e)}")


@router.get("/history/performance")
async def get_performance_history(
    hours: int = Query(default=24, description="获取最近几小时的数据"),
    current_user: dict = Depends(get_current_user)
):
    """获取性能指标历史"""
    try:
        if hours <= 0 or hours > 168:  # 最多7天
            raise HTTPException(status_code=400, detail="时间范围必须在1-168小时之间")
        
        # 计算时间范围
        import time
        current_time = time.time()
        cutoff_time = current_time - (hours * 3600)
        
        # 过滤历史数据
        filtered_history = [
            {
                "timestamp": p.timestamp,
                "total_requests": p.total_requests,
                "successful_requests": p.successful_requests,
                "failed_requests": p.failed_requests,
                "avg_response_time_ms": p.avg_response_time_ms,
                "success_rate": p.success_rate,
                "throughput_per_minute": p.throughput_per_minute
            }
            for p in reranking_monitor.performance_history
            if p.timestamp > cutoff_time
        ]
        
        return {
            "service": "reranking-monitoring",
            "performance_history": filtered_history,
            "time_range_hours": hours,
            "total_records": len(filtered_history)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取性能指标历史失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取性能指标历史失败: {str(e)}")
