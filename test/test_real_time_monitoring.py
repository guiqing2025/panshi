"""
实时监控功能测试
测试实时监控服务的各种功能，包括数据收集、状态监控、性能指标等
"""

import pytest
import os
import json
import time
import threading
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 导入被测试的模块
import sys
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.real_time_monitoring import RealTimeMonitoringService
from app.models.compliance import ComplianceAnalysis, ComplianceRule, SensitiveDataDetection
from app.database import get_db
from app.main import app

class TestRealTimeMonitoring:
    """实时监控功能测试类"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """测试前准备"""
        self.monitoring_service = RealTimeMonitoringService()
        self.test_metrics = self._create_test_metrics()
    
    def _create_test_metrics(self):
        """创建测试指标数据"""
        return {
            "compliance_rate": 85.5,
            "risk_score": 3.2,
            "violation_count": 5,
            "sensitive_data_count": 12,
            "analysis_count": 25,
            "processing_time": 1.5,
            "system_load": 0.75,
            "memory_usage": 0.68,
            "cpu_usage": 0.45,
            "disk_usage": 0.32
        }
    
    def test_metrics_collection(self):
        """测试指标收集功能"""
        try:
            # 测试指标收集
            metrics = self.monitoring_service.collect_metrics()
            
            # 验证返回的指标
            assert isinstance(metrics, dict), "指标应该是字典类型"
            assert "timestamp" in metrics, "指标中缺少时间戳"
            assert "compliance_rate" in metrics, "指标中缺少合规率"
            assert "risk_score" in metrics, "指标中缺少风险评分"
            assert "violation_count" in metrics, "指标中缺少违规次数"
            
            # 验证指标值范围
            assert 0 <= metrics["compliance_rate"] <= 100, "合规率应在0-100之间"
            assert 0 <= metrics["risk_score"] <= 10, "风险评分应在0-10之间"
            assert metrics["violation_count"] >= 0, "违规次数应大于等于0"
            
            print("✅ 指标收集测试通过")
            
        except Exception as e:
            pytest.fail(f"指标收集测试失败: {str(e)}")
    
    def test_monitoring_status(self):
        """测试监控状态管理"""
        try:
            # 测试启动监控
            self.monitoring_service.start_monitoring()
            status = self.monitoring_service.get_monitoring_status()
            
            assert status["is_running"] == True, "监控状态应该为运行中"
            assert "start_time" in status, "状态中缺少启动时间"
            assert "uptime" in status, "状态中缺少运行时间"
            
            # 测试停止监控
            self.monitoring_service.stop_monitoring()
            status = self.monitoring_service.get_monitoring_status()
            
            assert status["is_running"] == False, "监控状态应该为停止"
            
            print("✅ 监控状态管理测试通过")
            
        except Exception as e:
            pytest.fail(f"监控状态管理测试失败: {str(e)}")
    
    def test_threshold_monitoring(self):
        """测试阈值监控功能"""
        try:
            # 设置测试阈值
            thresholds = {
                "compliance_rate": {"warning": 80, "critical": 70},
                "risk_score": {"warning": 5, "critical": 7},
                "violation_count": {"warning": 10, "critical": 20}
            }
            
            self.monitoring_service.set_thresholds(thresholds)
            
            # 测试正常值
            normal_metrics = {
                "compliance_rate": 85,
                "risk_score": 3,
                "violation_count": 5
            }
            
            alerts = self.monitoring_service.check_thresholds(normal_metrics)
            assert len(alerts) == 0, "正常指标不应产生告警"
            
            # 测试警告值
            warning_metrics = {
                "compliance_rate": 75,
                "risk_score": 6,
                "violation_count": 15
            }
            
            alerts = self.monitoring_service.check_thresholds(warning_metrics)
            assert len(alerts) > 0, "警告值应产生告警"
            
            # 测试严重值
            critical_metrics = {
                "compliance_rate": 65,
                "risk_score": 8,
                "violation_count": 25
            }
            
            alerts = self.monitoring_service.check_thresholds(critical_metrics)
            critical_alerts = [alert for alert in alerts if alert["level"] == "critical"]
            assert len(critical_alerts) > 0, "严重值应产生严重告警"
            
            print("✅ 阈值监控测试通过")
            
        except Exception as e:
            pytest.fail(f"阈值监控测试失败: {str(e)}")
    
    def test_real_time_data_push(self):
        """测试实时数据推送功能"""
        try:
            # 模拟WebSocket连接
            mock_websocket = Mock()
            
            # 启动实时数据推送
            self.monitoring_service.start_monitoring()
            
            # 模拟数据推送
            for i in range(5):
                metrics = self.monitoring_service.collect_metrics()
                self.monitoring_service.push_data(metrics, mock_websocket)
                time.sleep(0.1)  # 模拟实时推送间隔
            
            # 验证数据推送
            assert mock_websocket.send_text.called, "WebSocket数据推送未被调用"
            assert mock_websocket.send_text.call_count >= 5, "数据推送次数不足"
            
            self.monitoring_service.stop_monitoring()
            
            print("✅ 实时数据推送测试通过")
            
        except Exception as e:
            pytest.fail(f"实时数据推送测试失败: {str(e)}")
    
    def test_historical_data_storage(self):
        """测试历史数据存储功能"""
        try:
            # 生成测试历史数据
            historical_data = []
            for i in range(10):
                data = {
                    "timestamp": datetime.now() - timedelta(minutes=i),
                    "compliance_rate": 85 + i,
                    "risk_score": 3.2 - i * 0.1,
                    "violation_count": 5 - i
                }
                historical_data.append(data)
            
            # 存储历史数据
            self.monitoring_service.store_historical_data(historical_data)
            
            # 查询历史数据
            stored_data = self.monitoring_service.get_historical_data(
                start_time=datetime.now() - timedelta(hours=1),
                end_time=datetime.now()
            )
            
            assert len(stored_data) > 0, "历史数据存储失败"
            assert len(stored_data) <= 10, "历史数据数量不正确"
            
            print("✅ 历史数据存储测试通过")
            
        except Exception as e:
            pytest.fail(f"历史数据存储测试失败: {str(e)}")
    
    def test_performance_monitoring(self):
        """测试性能监控功能"""
        try:
            # 测试系统性能指标
            performance_metrics = self.monitoring_service.get_performance_metrics()
            
            # 验证性能指标
            assert "cpu_usage" in performance_metrics, "缺少CPU使用率"
            assert "memory_usage" in performance_metrics, "缺少内存使用率"
            assert "disk_usage" in performance_metrics, "缺少磁盘使用率"
            assert "system_load" in performance_metrics, "缺少系统负载"
            
            # 验证指标值范围
            assert 0 <= performance_metrics["cpu_usage"] <= 1, "CPU使用率应在0-1之间"
            assert 0 <= performance_metrics["memory_usage"] <= 1, "内存使用率应在0-1之间"
            assert 0 <= performance_metrics["disk_usage"] <= 1, "磁盘使用率应在0-1之间"
            
            print("✅ 性能监控测试通过")
            
        except Exception as e:
            pytest.fail(f"性能监控测试失败: {str(e)}")
    
    def test_monitoring_alerts(self):
        """测试监控告警功能"""
        try:
            # 设置告警规则
            alert_rules = [
                {
                    "name": "合规率过低",
                    "condition": "compliance_rate < 80",
                    "level": "warning"
                },
                {
                    "name": "风险评分过高",
                    "condition": "risk_score > 7",
                    "level": "critical"
                }
            ]
            
            self.monitoring_service.set_alert_rules(alert_rules)
            
            # 测试触发告警的条件
            alert_metrics = {
                "compliance_rate": 75,
                "risk_score": 8,
                "violation_count": 15
            }
            
            alerts = self.monitoring_service.check_alerts(alert_metrics)
            
            assert len(alerts) > 0, "应该产生告警"
            
            # 验证告警内容
            warning_alerts = [alert for alert in alerts if alert["level"] == "warning"]
            critical_alerts = [alert for alert in alerts if alert["level"] == "critical"]
            
            assert len(warning_alerts) > 0, "应该产生警告告警"
            assert len(critical_alerts) > 0, "应该产生严重告警"
            
            print("✅ 监控告警测试通过")
            
        except Exception as e:
            pytest.fail(f"监控告警测试失败: {str(e)}")
    
    def test_monitoring_dashboard_data(self):
        """测试监控仪表板数据"""
        try:
            # 获取仪表板数据
            dashboard_data = self.monitoring_service.get_dashboard_data()
            
            # 验证仪表板数据结构
            assert "current_metrics" in dashboard_data, "缺少当前指标"
            assert "historical_trends" in dashboard_data, "缺少历史趋势"
            assert "alerts" in dashboard_data, "缺少告警信息"
            assert "system_status" in dashboard_data, "缺少系统状态"
            
            # 验证当前指标
            current_metrics = dashboard_data["current_metrics"]
            assert "compliance_rate" in current_metrics, "当前指标缺少合规率"
            assert "risk_score" in current_metrics, "当前指标缺少风险评分"
            
            # 验证历史趋势
            historical_trends = dashboard_data["historical_trends"]
            assert isinstance(historical_trends, list), "历史趋势应该是列表"
            
            print("✅ 监控仪表板数据测试通过")
            
        except Exception as e:
            pytest.fail(f"监控仪表板数据测试失败: {str(e)}")
    
    def test_monitoring_error_handling(self):
        """测试监控错误处理"""
        try:
            # 测试无效指标处理
            invalid_metrics = {
                "compliance_rate": -10,  # 无效值
                "risk_score": 15,  # 超出范围
                "violation_count": "invalid"  # 错误类型
            }
            
            # 应该能够处理无效指标而不崩溃
            alerts = self.monitoring_service.check_thresholds(invalid_metrics)
            assert isinstance(alerts, list), "应该返回告警列表"
            
            # 测试监控服务异常处理
            with patch.object(self.monitoring_service, 'collect_metrics', side_effect=Exception("模拟错误")):
                try:
                    self.monitoring_service.collect_metrics()
                except Exception:
                    pass  # 预期会抛出异常
            
            print("✅ 监控错误处理测试通过")
            
        except Exception as e:
            pytest.fail(f"监控错误处理测试失败: {str(e)}")
    
    def test_monitoring_performance(self):
        """测试监控性能"""
        try:
            import time
            
            # 测试指标收集性能
            start_time = time.time()
            
            for i in range(10):
                metrics = self.monitoring_service.collect_metrics()
                assert isinstance(metrics, dict), "指标收集失败"
            
            collection_time = time.time() - start_time
            
            # 性能断言（10次指标收集应在1秒内完成）
            assert collection_time < 1.0, f"指标收集性能过慢: {collection_time:.2f}秒"
            
            # 测试告警检查性能
            start_time = time.time()
            
            test_metrics = self.test_metrics
            for i in range(10):
                alerts = self.monitoring_service.check_thresholds(test_metrics)
                assert isinstance(alerts, list), "告警检查失败"
            
            alert_time = time.time() - start_time
            
            # 性能断言（10次告警检查应在0.5秒内完成）
            assert alert_time < 0.5, f"告警检查性能过慢: {alert_time:.2f}秒"
            
            print(f"✅ 监控性能测试通过 - 指标收集: {collection_time:.3f}s, 告警检查: {alert_time:.3f}s")
            
        except Exception as e:
            pytest.fail(f"监控性能测试失败: {str(e)}")


class TestRealTimeMonitoringAPI:
    """实时监控API测试类"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """测试前准备"""
        self.client = TestClient(app)
    
    def test_get_monitoring_status_api(self):
        """测试获取监控状态API"""
        try:
            response = self.client.get("/api/v1/monitoring/status")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "is_running" in result, "响应中缺少is_running字段"
            assert "start_time" in result, "响应中缺少start_time字段"
            assert "uptime" in result, "响应中缺少uptime字段"
            
            print("✅ 获取监控状态API测试通过")
            
        except Exception as e:
            pytest.fail(f"获取监控状态API测试失败: {str(e)}")
    
    def test_get_current_metrics_api(self):
        """测试获取当前指标API"""
        try:
            response = self.client.get("/api/v1/monitoring/metrics/current")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "timestamp" in result, "响应中缺少timestamp字段"
            assert "compliance_rate" in result, "响应中缺少compliance_rate字段"
            assert "risk_score" in result, "响应中缺少risk_score字段"
            assert "violation_count" in result, "响应中缺少violation_count字段"
            
            print("✅ 获取当前指标API测试通过")
            
        except Exception as e:
            pytest.fail(f"获取当前指标API测试失败: {str(e)}")
    
    def test_get_historical_metrics_api(self):
        """测试获取历史指标API"""
        try:
            # 测试获取最近1小时的数据
            response = self.client.get("/api/v1/monitoring/metrics/historical?hours=1")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "data" in result, "响应中缺少data字段"
            assert "count" in result, "响应中缺少count字段"
            assert isinstance(result["data"], list), "data字段应该是列表"
            
            print("✅ 获取历史指标API测试通过")
            
        except Exception as e:
            pytest.fail(f"获取历史指标API测试失败: {str(e)}")
    
    def test_get_alerts_api(self):
        """测试获取告警API"""
        try:
            response = self.client.get("/api/v1/monitoring/alerts")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "alerts" in result, "响应中缺少alerts字段"
            assert "count" in result, "响应中缺少count字段"
            assert isinstance(result["alerts"], list), "alerts字段应该是列表"
            
            print("✅ 获取告警API测试通过")
            
        except Exception as e:
            pytest.fail(f"获取告警API测试失败: {str(e)}")
    
    def test_start_monitoring_api(self):
        """测试启动监控API"""
        try:
            response = self.client.post("/api/v1/monitoring/start")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "status" in result, "响应中缺少status字段"
            assert "message" in result, "响应中缺少message字段"
            
            print("✅ 启动监控API测试通过")
            
        except Exception as e:
            pytest.fail(f"启动监控API测试失败: {str(e)}")
    
    def test_stop_monitoring_api(self):
        """测试停止监控API"""
        try:
            response = self.client.post("/api/v1/monitoring/stop")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "status" in result, "响应中缺少status字段"
            assert "message" in result, "响应中缺少message字段"
            
            print("✅ 停止监控API测试通过")
            
        except Exception as e:
            pytest.fail(f"停止监控API测试失败: {str(e)}")
    
    def test_set_thresholds_api(self):
        """测试设置阈值API"""
        try:
            thresholds = {
                "compliance_rate": {"warning": 80, "critical": 70},
                "risk_score": {"warning": 5, "critical": 7},
                "violation_count": {"warning": 10, "critical": 20}
            }
            
            response = self.client.post("/api/v1/monitoring/thresholds", json=thresholds)
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "status" in result, "响应中缺少status字段"
            assert "message" in result, "响应中缺少message字段"
            
            print("✅ 设置阈值API测试通过")
            
        except Exception as e:
            pytest.fail(f"设置阈值API测试失败: {str(e)}")
    
    def test_get_dashboard_data_api(self):
        """测试获取仪表板数据API"""
        try:
            response = self.client.get("/api/v1/monitoring/dashboard")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "current_metrics" in result, "响应中缺少current_metrics字段"
            assert "historical_trends" in result, "响应中缺少historical_trends字段"
            assert "alerts" in result, "响应中缺少alerts字段"
            assert "system_status" in result, "响应中缺少system_status字段"
            
            print("✅ 获取仪表板数据API测试通过")
            
        except Exception as e:
            pytest.fail(f"获取仪表板数据API测试失败: {str(e)}")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "--tb=short"])
