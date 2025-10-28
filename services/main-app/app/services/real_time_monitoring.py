"""
实时监控服务
提供合规系统的实时监控和告警功能
"""

import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
from uuid import UUID
import json
from dataclasses import dataclass
from enum import Enum

from app.services.compliance_service import compliance_analysis_service
from app.core.config import settings

logger = logging.getLogger(__name__)


class AlertLevel(Enum):
    """告警级别"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertType(Enum):
    """告警类型"""
    COMPLIANCE_VIOLATION = "compliance_violation"
    RISK_THRESHOLD = "risk_threshold"
    SYSTEM_ERROR = "system_error"
    DATA_ANOMALY = "data_anomaly"
    PERFORMANCE_ISSUE = "performance_issue"


@dataclass
class MonitoringAlert:
    """监控告警"""
    id: str
    type: AlertType
    level: AlertLevel
    title: str
    message: str
    timestamp: datetime
    user_id: Optional[UUID] = None
    analysis_id: Optional[UUID] = None
    is_resolved: bool = False
    resolved_at: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class MonitoringMetrics:
    """监控指标"""
    timestamp: datetime
    total_analyses: int
    high_risk_count: int
    compliance_rate: float
    average_risk_score: float
    active_alerts: int
    system_health: str
    response_time: float
    error_rate: float


class RealTimeMonitoringService:
    """实时监控服务"""
    
    def __init__(self):
        self.is_monitoring = False
        self.monitoring_task = None
        self.alerts: List[MonitoringAlert] = []
        self.metrics_history: List[MonitoringMetrics] = []
        self.alert_callbacks: List[Callable] = []
        self.monitoring_interval = 30  # 监控间隔（秒）
        self.alert_thresholds = {
            "high_risk_rate": 0.3,  # 高风险比例阈值
            "compliance_rate": 0.8,  # 合规率阈值
            "average_risk_score": 7.0,  # 平均风险评分阈值
            "response_time": 5.0,  # 响应时间阈值（秒）
            "error_rate": 0.1  # 错误率阈值
        }
    
    async def start_monitoring(self):
        """启动实时监控"""
        if self.is_monitoring:
            logger.warning("监控服务已在运行")
            return
        
        try:
            self.is_monitoring = True
            self.monitoring_task = asyncio.create_task(self._monitoring_loop())
            logger.info("实时监控服务已启动")
            
        except Exception as e:
            logger.error(f"启动监控服务失败: {e}", exc_info=True)
            self.is_monitoring = False
            raise
    
    async def stop_monitoring(self):
        """停止实时监控"""
        if not self.is_monitoring:
            logger.warning("监控服务未运行")
            return
        
        try:
            self.is_monitoring = False
            if self.monitoring_task:
                self.monitoring_task.cancel()
                try:
                    await self.monitoring_task
                except asyncio.CancelledError:
                    pass
            logger.info("实时监控服务已停止")
            
        except Exception as e:
            logger.error(f"停止监控服务失败: {e}", exc_info=True)
            raise
    
    async def _monitoring_loop(self):
        """监控循环"""
        while self.is_monitoring:
            try:
                # 收集监控指标
                metrics = await self._collect_metrics()
                self.metrics_history.append(metrics)
                
                # 检查告警条件
                await self._check_alerts(metrics)
                
                # 清理历史数据（保留最近24小时）
                await self._cleanup_history()
                
                # 等待下次监控
                await asyncio.sleep(self.monitoring_interval)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"监控循环异常: {e}", exc_info=True)
                await asyncio.sleep(self.monitoring_interval)
    
    async def _collect_metrics(self) -> MonitoringMetrics:
        """收集监控指标"""
        try:
            # 获取最近1小时的分析数据
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=1)
            
            # 这里应该从数据库获取实际数据
            # 暂时使用模拟数据
            total_analyses = 100
            high_risk_count = 15
            compliance_rate = 0.85
            average_risk_score = 6.2
            active_alerts = len([a for a in self.alerts if not a.is_resolved])
            system_health = "healthy"
            response_time = 2.5
            error_rate = 0.05
            
            metrics = MonitoringMetrics(
                timestamp=datetime.utcnow(),
                total_analyses=total_analyses,
                high_risk_count=high_risk_count,
                compliance_rate=compliance_rate,
                average_risk_score=average_risk_score,
                active_alerts=active_alerts,
                system_health=system_health,
                response_time=response_time,
                error_rate=error_rate
            )
            
            return metrics
            
        except Exception as e:
            logger.error(f"收集监控指标失败: {e}", exc_info=True)
            # 返回默认指标
            return MonitoringMetrics(
                timestamp=datetime.utcnow(),
                total_analyses=0,
                high_risk_count=0,
                compliance_rate=0.0,
                average_risk_score=0.0,
                active_alerts=0,
                system_health="unknown",
                response_time=0.0,
                error_rate=0.0
            )
    
    async def _check_alerts(self, metrics: MonitoringMetrics):
        """检查告警条件"""
        try:
            # 检查高风险比例
            if metrics.total_analyses > 0:
                high_risk_rate = metrics.high_risk_count / metrics.total_analyses
                if high_risk_rate > self.alert_thresholds["high_risk_rate"]:
                    await self._create_alert(
                        type=AlertType.RISK_THRESHOLD,
                        level=AlertLevel.HIGH,
                        title="高风险比例过高",
                        message=f"高风险分析比例达到 {high_risk_rate:.2%}，超过阈值 {self.alert_thresholds['high_risk_rate']:.2%}",
                        metadata={"high_risk_rate": high_risk_rate, "threshold": self.alert_thresholds["high_risk_rate"]}
                    )
            
            # 检查合规率
            if metrics.compliance_rate < self.alert_thresholds["compliance_rate"]:
                await self._create_alert(
                    type=AlertType.COMPLIANCE_VIOLATION,
                    level=AlertLevel.MEDIUM,
                    title="合规率过低",
                    message=f"合规率降至 {metrics.compliance_rate:.2%}，低于阈值 {self.alert_thresholds['compliance_rate']:.2%}",
                    metadata={"compliance_rate": metrics.compliance_rate, "threshold": self.alert_thresholds["compliance_rate"]}
                )
            
            # 检查平均风险评分
            if metrics.average_risk_score > self.alert_thresholds["average_risk_score"]:
                await self._create_alert(
                    type=AlertType.RISK_THRESHOLD,
                    level=AlertLevel.MEDIUM,
                    title="平均风险评分过高",
                    message=f"平均风险评分达到 {metrics.average_risk_score:.2f}，超过阈值 {self.alert_thresholds['average_risk_score']:.2f}",
                    metadata={"average_risk_score": metrics.average_risk_score, "threshold": self.alert_thresholds["average_risk_score"]}
                )
            
            # 检查响应时间
            if metrics.response_time > self.alert_thresholds["response_time"]:
                await self._create_alert(
                    type=AlertType.PERFORMANCE_ISSUE,
                    level=AlertLevel.MEDIUM,
                    title="响应时间过长",
                    message=f"系统响应时间达到 {metrics.response_time:.2f}秒，超过阈值 {self.alert_thresholds['response_time']:.2f}秒",
                    metadata={"response_time": metrics.response_time, "threshold": self.alert_thresholds["response_time"]}
                )
            
            # 检查错误率
            if metrics.error_rate > self.alert_thresholds["error_rate"]:
                await self._create_alert(
                    type=AlertType.SYSTEM_ERROR,
                    level=AlertLevel.HIGH,
                    title="系统错误率过高",
                    message=f"系统错误率达到 {metrics.error_rate:.2%}，超过阈值 {self.alert_thresholds['error_rate']:.2%}",
                    metadata={"error_rate": metrics.error_rate, "threshold": self.alert_thresholds["error_rate"]}
                )
            
        except Exception as e:
            logger.error(f"检查告警条件失败: {e}", exc_info=True)
    
    async def _create_alert(
        self,
        type: AlertType,
        level: AlertLevel,
        title: str,
        message: str,
        user_id: Optional[UUID] = None,
        analysis_id: Optional[UUID] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """创建告警"""
        try:
            alert = MonitoringAlert(
                id=str(UUID.uuid4()),
                type=type,
                level=level,
                title=title,
                message=message,
                timestamp=datetime.utcnow(),
                user_id=user_id,
                analysis_id=analysis_id,
                metadata=metadata
            )
            
            self.alerts.append(alert)
            
            # 触发告警回调
            for callback in self.alert_callbacks:
                try:
                    await callback(alert)
                except Exception as e:
                    logger.error(f"告警回调执行失败: {e}", exc_info=True)
            
            logger.info(f"创建告警: {alert.id} - {title}")
            
        except Exception as e:
            logger.error(f"创建告警失败: {e}", exc_info=True)
    
    async def _cleanup_history(self):
        """清理历史数据"""
        try:
            # 清理24小时前的指标历史
            cutoff_time = datetime.utcnow() - timedelta(hours=24)
            self.metrics_history = [
                m for m in self.metrics_history 
                if m.timestamp > cutoff_time
            ]
            
            # 清理已解决的告警（保留7天）
            cutoff_time = datetime.utcnow() - timedelta(days=7)
            self.alerts = [
                a for a in self.alerts 
                if not a.is_resolved or a.timestamp > cutoff_time
            ]
            
        except Exception as e:
            logger.error(f"清理历史数据失败: {e}", exc_info=True)
    
    def add_alert_callback(self, callback: Callable):
        """添加告警回调"""
        self.alert_callbacks.append(callback)
    
    def remove_alert_callback(self, callback: Callable):
        """移除告警回调"""
        if callback in self.alert_callbacks:
            self.alert_callbacks.remove(callback)
    
    async def get_current_metrics(self) -> MonitoringMetrics:
        """获取当前监控指标"""
        if not self.metrics_history:
            return await self._collect_metrics()
        return self.metrics_history[-1]
    
    async def get_alerts(
        self,
        level: Optional[AlertLevel] = None,
        type: Optional[AlertType] = None,
        is_resolved: Optional[bool] = None,
        limit: int = 100
    ) -> List[MonitoringAlert]:
        """获取告警列表"""
        alerts = self.alerts
        
        if level:
            alerts = [a for a in alerts if a.level == level]
        
        if type:
            alerts = [a for a in alerts if a.type == type]
        
        if is_resolved is not None:
            alerts = [a for a in alerts if a.is_resolved == is_resolved]
        
        return alerts[-limit:]
    
    async def resolve_alert(self, alert_id: str, resolution_notes: str = ""):
        """解决告警"""
        try:
            for alert in self.alerts:
                if alert.id == alert_id:
                    alert.is_resolved = True
                    alert.resolved_at = datetime.utcnow()
                    if resolution_notes:
                        alert.metadata = alert.metadata or {}
                        alert.metadata["resolution_notes"] = resolution_notes
                    logger.info(f"告警已解决: {alert_id}")
                    return True
            return False
            
        except Exception as e:
            logger.error(f"解决告警失败: {e}", exc_info=True)
            return False
    
    async def update_alert_thresholds(self, thresholds: Dict[str, float]):
        """更新告警阈值"""
        try:
            self.alert_thresholds.update(thresholds)
            logger.info(f"告警阈值已更新: {thresholds}")
            
        except Exception as e:
            logger.error(f"更新告警阈值失败: {e}", exc_info=True)
            raise
    
    async def get_monitoring_status(self) -> Dict[str, Any]:
        """获取监控状态"""
        try:
            current_metrics = await self.get_current_metrics()
            active_alerts = await self.get_alerts(is_resolved=False)
            
            return {
                "is_monitoring": self.is_monitoring,
                "monitoring_interval": self.monitoring_interval,
                "current_metrics": {
                    "timestamp": current_metrics.timestamp.isoformat(),
                    "total_analyses": current_metrics.total_analyses,
                    "high_risk_count": current_metrics.high_risk_count,
                    "compliance_rate": current_metrics.compliance_rate,
                    "average_risk_score": current_metrics.average_risk_score,
                    "active_alerts": current_metrics.active_alerts,
                    "system_health": current_metrics.system_health,
                    "response_time": current_metrics.response_time,
                    "error_rate": current_metrics.error_rate
                },
                "alert_summary": {
                    "total_alerts": len(self.alerts),
                    "active_alerts": len(active_alerts),
                    "resolved_alerts": len([a for a in self.alerts if a.is_resolved]),
                    "alerts_by_level": {
                        level.value: len([a for a in active_alerts if a.level == level])
                        for level in AlertLevel
                    }
                },
                "alert_thresholds": self.alert_thresholds
            }
            
        except Exception as e:
            logger.error(f"获取监控状态失败: {e}", exc_info=True)
            raise


# 创建全局实例
real_time_monitoring_service = RealTimeMonitoringService()
