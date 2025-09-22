"""
重排序监控服务
实现重排序服务的健康监控、性能监控和告警管理
"""

import logging
import asyncio
import json
from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel
from datetime import datetime, timedelta
from enum import Enum
from app.core.config import settings

logger = logging.getLogger(__name__)


class AlertLevel(str, Enum):
    """告警级别"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    """告警状态"""
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class Alert(BaseModel):
    """告警模型"""
    id: str
    level: AlertLevel
    status: AlertStatus
    message: str
    details: Dict[str, Any]
    created_at: datetime
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    acknowledged_by: Optional[str] = None


class HealthStatus(BaseModel):
    """健康状态模型"""
    service_name: str
    status: str  # "healthy", "degraded", "unhealthy"
    response_time_ms: float
    error_rate: float
    last_check: datetime
    details: Dict[str, Any]


class PerformanceMetrics(BaseModel):
    """性能指标模型"""
    timestamp: datetime
    response_time_ms: float
    throughput_per_second: float
    error_count: int
    success_count: int
    active_connections: int
    memory_usage_mb: float
    cpu_usage_percent: float


class RerankingMonitor:
    """重排序监控服务"""
    
    def __init__(self):
        self.alerts: List[Alert] = []
        self.health_history: List[HealthStatus] = []
        self.performance_history: List[PerformanceMetrics] = []
        
        # 监控配置
        self.monitoring_config = {
            "response_time_threshold_ms": 5000,
            "error_rate_threshold": 0.1,
            "memory_threshold_mb": 1000,
            "cpu_threshold_percent": 80,
            "check_interval_seconds": 30
        }
        
        # 告警规则
        self.alert_rules = {
            "high_response_time": {
                "threshold": 5000,
                "level": AlertLevel.HIGH,
                "message": "响应时间过高"
            },
            "high_error_rate": {
                "threshold": 0.1,
                "level": AlertLevel.HIGH,
                "message": "错误率过高"
            },
            "service_down": {
                "threshold": 0,
                "level": AlertLevel.CRITICAL,
                "message": "服务不可用"
            },
            "memory_usage_high": {
                "threshold": 1000,
                "level": AlertLevel.MEDIUM,
                "message": "内存使用率过高"
            },
            "cpu_usage_high": {
                "threshold": 80,
                "level": AlertLevel.MEDIUM,
                "message": "CPU使用率过高"
            }
        }
        
        self._monitoring_task = None
        self._is_monitoring = False
    
    async def start_monitoring(self):
        """开始监控"""
        if self._is_monitoring:
            logger.warning("监控已在运行中")
            return
        
        self._is_monitoring = True
        self._monitoring_task = asyncio.create_task(self._monitoring_loop())
        logger.info("重排序监控服务已启动")
    
    async def stop_monitoring(self):
        """停止监控"""
        if not self._is_monitoring:
            return
        
        self._is_monitoring = False
        if self._monitoring_task:
            self._monitoring_task.cancel()
            try:
                await self._monitoring_task
            except asyncio.CancelledError:
                pass
        
        logger.info("重排序监控服务已停止")
    
    async def _monitoring_loop(self):
        """监控循环"""
        while self._is_monitoring:
            try:
                await self._perform_health_check()
                await self._collect_performance_metrics()
                await self._check_alert_conditions()
                
                await asyncio.sleep(self.monitoring_config["check_interval_seconds"])
                
            except Exception as e:
                logger.error(f"监控循环异常: {e}")
                await asyncio.sleep(5)  # 异常时短暂等待
    
    async def _perform_health_check(self):
        """执行健康检查"""
        try:
            # 这里应该调用重排序服务的健康检查API
            # 为了演示，我们模拟健康检查
            start_time = asyncio.get_event_loop().time()
            
            # 模拟API调用
            await asyncio.sleep(0.1)
            
            response_time = (asyncio.get_event_loop().time() - start_time) * 1000
            
            # 模拟健康状态
            health_status = HealthStatus(
                service_name="reranking-service",
                status="healthy",
                response_time_ms=response_time,
                error_rate=0.0,
                last_check=datetime.now(),
                details={
                    "model_available": True,
                    "api_accessible": True,
                    "memory_usage": 512.5,
                    "cpu_usage": 25.3
                }
            )
            
            self.health_history.append(health_status)
            
            # 保持历史记录在合理范围内
            if len(self.health_history) > 100:
                self.health_history = self.health_history[-50:]
            
            logger.debug(f"健康检查完成: {health_status.status}, 响应时间: {response_time:.2f}ms")
            
        except Exception as e:
            logger.error(f"健康检查失败: {e}")
            
            # 记录不健康状态
            health_status = HealthStatus(
                service_name="reranking-service",
                status="unhealthy",
                response_time_ms=0.0,
                error_rate=1.0,
                last_check=datetime.now(),
                details={"error": str(e)}
            )
            
            self.health_history.append(health_status)
    
    async def _collect_performance_metrics(self):
        """收集性能指标"""
        try:
            # 模拟性能指标收集
            metrics = PerformanceMetrics(
                timestamp=datetime.now(),
                response_time_ms=1500.0,
                throughput_per_second=10.5,
                error_count=2,
                success_count=98,
                active_connections=5,
                memory_usage_mb=512.5,
                cpu_usage_percent=25.3
            )
            
            self.performance_history.append(metrics)
            
            # 保持历史记录在合理范围内
            if len(self.performance_history) > 200:
                self.performance_history = self.performance_history[-100:]
            
            logger.debug(f"性能指标收集完成: 响应时间={metrics.response_time_ms}ms, 吞吐量={metrics.throughput_per_second}/s")
            
        except Exception as e:
            logger.error(f"性能指标收集失败: {e}")
    
    async def _check_alert_conditions(self):
        """检查告警条件"""
        if not self.health_history or not self.performance_history:
            return
        
        latest_health = self.health_history[-1]
        latest_performance = self.performance_history[-1]
        
        # 检查响应时间告警
        if latest_health.response_time_ms > self.alert_rules["high_response_time"]["threshold"]:
            await self._create_alert(
                level=self.alert_rules["high_response_time"]["level"],
                message=self.alert_rules["high_response_time"]["message"],
                details={
                    "response_time_ms": latest_health.response_time_ms,
                    "threshold_ms": self.alert_rules["high_response_time"]["threshold"]
                }
            )
        
        # 检查错误率告警
        if latest_health.error_rate > self.alert_rules["high_error_rate"]["threshold"]:
            await self._create_alert(
                level=self.alert_rules["high_error_rate"]["level"],
                message=self.alert_rules["high_error_rate"]["message"],
                details={
                    "error_rate": latest_health.error_rate,
                    "threshold": self.alert_rules["high_error_rate"]["threshold"]
                }
            )
        
        # 检查服务状态告警
        if latest_health.status == "unhealthy":
            await self._create_alert(
                level=self.alert_rules["service_down"]["level"],
                message=self.alert_rules["service_down"]["message"],
                details={
                    "status": latest_health.status,
                    "error_details": latest_health.details
                }
            )
        
        # 检查内存使用告警
        if latest_performance.memory_usage_mb > self.alert_rules["memory_usage_high"]["threshold"]:
            await self._create_alert(
                level=self.alert_rules["memory_usage_high"]["level"],
                message=self.alert_rules["memory_usage_high"]["message"],
                details={
                    "memory_usage_mb": latest_performance.memory_usage_mb,
                    "threshold_mb": self.alert_rules["memory_usage_high"]["threshold"]
                }
            )
        
        # 检查CPU使用告警
        if latest_performance.cpu_usage_percent > self.alert_rules["cpu_usage_high"]["threshold"]:
            await self._create_alert(
                level=self.alert_rules["cpu_usage_high"]["level"],
                message=self.alert_rules["cpu_usage_high"]["message"],
                details={
                    "cpu_usage_percent": latest_performance.cpu_usage_percent,
                    "threshold_percent": self.alert_rules["cpu_usage_high"]["threshold"]
                }
            )
    
    async def _create_alert(
        self,
        level: AlertLevel,
        message: str,
        details: Dict[str, Any]
    ):
        """创建告警"""
        alert_id = f"alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.alerts)}"
        
        # 检查是否已存在相同的活跃告警
        existing_alert = None
        for alert in self.alerts:
            if (alert.status == AlertStatus.ACTIVE and 
                alert.level == level and 
                alert.message == message):
                existing_alert = alert
                break
        
        if existing_alert:
            logger.debug(f"告警已存在，跳过创建: {message}")
            return
        
        alert = Alert(
            id=alert_id,
            level=level,
            status=AlertStatus.ACTIVE,
            message=message,
            details=details,
            created_at=datetime.now()
        )
        
        self.alerts.append(alert)
        
        # 保持告警历史在合理范围内
        if len(self.alerts) > 500:
            self.alerts = self.alerts[-250:]
        
        logger.warning(f"创建告警: {level.value} - {message}")
    
    async def acknowledge_alert(self, alert_id: str, acknowledged_by: str):
        """确认告警"""
        for alert in self.alerts:
            if alert.id == alert_id and alert.status == AlertStatus.ACTIVE:
                alert.status = AlertStatus.ACKNOWLEDGED
                alert.acknowledged_at = datetime.now()
                alert.acknowledged_by = acknowledged_by
                logger.info(f"告警已确认: {alert_id} by {acknowledged_by}")
                return True
        
        return False
    
    async def resolve_alert(self, alert_id: str):
        """解决告警"""
        for alert in self.alerts:
            if alert.id == alert_id and alert.status in [AlertStatus.ACTIVE, AlertStatus.ACKNOWLEDGED]:
                alert.status = AlertStatus.RESOLVED
                alert.resolved_at = datetime.now()
                logger.info(f"告警已解决: {alert_id}")
                return True
        
        return False
    
    def get_health_status(self) -> Optional[HealthStatus]:
        """获取当前健康状态"""
        if not self.health_history:
            return None
        return self.health_history[-1]
    
    def get_performance_metrics(self, hours: int = 1) -> List[PerformanceMetrics]:
        """获取性能指标"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        return [
            m for m in self.performance_history 
            if m.timestamp >= cutoff_time
        ]
    
    def get_active_alerts(self) -> List[Alert]:
        """获取活跃告警"""
        return [alert for alert in self.alerts if alert.status == AlertStatus.ACTIVE]
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """获取告警摘要"""
        active_alerts = self.get_active_alerts()
        
        summary = {
            "total_alerts": len(self.alerts),
            "active_alerts": len(active_alerts),
            "acknowledged_alerts": len([a for a in self.alerts if a.status == AlertStatus.ACKNOWLEDGED]),
            "resolved_alerts": len([a for a in self.alerts if a.status == AlertStatus.RESOLVED]),
            "alerts_by_level": {}
        }
        
        # 按级别统计活跃告警
        for level in AlertLevel:
            count = len([a for a in active_alerts if a.level == level])
            summary["alerts_by_level"][level.value] = count
        
        return summary
    
    def get_monitoring_dashboard_data(self) -> Dict[str, Any]:
        """获取监控仪表盘数据"""
        health_status = self.get_health_status()
        performance_metrics = self.get_performance_metrics(hours=24)
        alert_summary = self.get_alert_summary()
        
        # 计算性能趋势
        if len(performance_metrics) >= 2:
            avg_response_time = sum(m.response_time_ms for m in performance_metrics) / len(performance_metrics)
            avg_throughput = sum(m.throughput_per_second for m in performance_metrics) / len(performance_metrics)
            total_errors = sum(m.error_count for m in performance_metrics)
            total_success = sum(m.success_count for m in performance_metrics)
            error_rate = total_errors / (total_errors + total_success) if (total_errors + total_success) > 0 else 0
        else:
            avg_response_time = 0.0
            avg_throughput = 0.0
            error_rate = 0.0
        
        return {
            "health_status": health_status.dict() if health_status else None,
            "performance_summary": {
                "avg_response_time_ms": avg_response_time,
                "avg_throughput_per_second": avg_throughput,
                "error_rate": error_rate,
                "total_metrics": len(performance_metrics)
            },
            "alert_summary": alert_summary,
            "monitoring_config": self.monitoring_config,
            "last_updated": datetime.now().isoformat()
        }
    
    def export_monitoring_data(self, filepath: str):
        """导出监控数据"""
        data = {
            "health_history": [
                {
                    "service_name": h.service_name,
                    "status": h.status,
                    "response_time_ms": h.response_time_ms,
                    "error_rate": h.error_rate,
                    "last_check": h.last_check.isoformat(),
                    "details": h.details
                }
                for h in self.health_history
            ],
            "performance_history": [
                {
                    "timestamp": m.timestamp.isoformat(),
                    "response_time_ms": m.response_time_ms,
                    "throughput_per_second": m.throughput_per_second,
                    "error_count": m.error_count,
                    "success_count": m.success_count,
                    "active_connections": m.active_connections,
                    "memory_usage_mb": m.memory_usage_mb,
                    "cpu_usage_percent": m.cpu_usage_percent
                }
                for m in self.performance_history
            ],
            "alerts": [
                {
                    "id": a.id,
                    "level": a.level.value,
                    "status": a.status.value,
                    "message": a.message,
                    "details": a.details,
                    "created_at": a.created_at.isoformat(),
                    "acknowledged_at": a.acknowledged_at.isoformat() if a.acknowledged_at else None,
                    "resolved_at": a.resolved_at.isoformat() if a.resolved_at else None,
                    "acknowledged_by": a.acknowledged_by
                }
                for a in self.alerts
            ]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"监控数据已导出到: {filepath}")


# 全局重排序监控实例
reranking_monitor = RerankingMonitor()