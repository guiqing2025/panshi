"""
风险告警功能测试
测试风险告警服务的各种功能，包括告警规则、告警触发、告警处理、告警通知等
"""

import pytest
import os
import json
import time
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

class TestRiskAlerts:
    """风险告警功能测试类"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """测试前准备"""
        self.monitoring_service = RealTimeMonitoringService()
        self.test_alert_rules = self._create_test_alert_rules()
        self.test_metrics = self._create_test_metrics()
    
    def _create_test_alert_rules(self):
        """创建测试告警规则"""
        return [
            {
                "id": "rule_001",
                "name": "合规率过低",
                "description": "当合规率低于80%时触发告警",
                "condition": "compliance_rate < 80",
                "level": "warning",
                "enabled": True,
                "notification_channels": ["email", "webhook"]
            },
            {
                "id": "rule_002",
                "name": "风险评分过高",
                "description": "当风险评分超过7时触发严重告警",
                "condition": "risk_score > 7",
                "level": "critical",
                "enabled": True,
                "notification_channels": ["email", "sms", "webhook"]
            },
            {
                "id": "rule_003",
                "name": "违规次数过多",
                "description": "当违规次数超过20时触发告警",
                "condition": "violation_count > 20",
                "level": "warning",
                "enabled": True,
                "notification_channels": ["email"]
            },
            {
                "id": "rule_004",
                "name": "系统负载过高",
                "description": "当系统负载超过90%时触发告警",
                "condition": "system_load > 0.9",
                "level": "critical",
                "enabled": True,
                "notification_channels": ["email", "sms"]
            }
        ]
    
    def _create_test_metrics(self):
        """创建测试指标数据"""
        return {
            "compliance_rate": 75.5,
            "risk_score": 8.2,
            "violation_count": 25,
            "system_load": 0.95,
            "memory_usage": 0.85,
            "cpu_usage": 0.90,
            "disk_usage": 0.75,
            "timestamp": datetime.now()
        }
    
    def test_alert_rule_creation(self):
        """测试告警规则创建"""
        try:
            # 创建告警规则
            for rule in self.test_alert_rules:
                result = self.monitoring_service.create_alert_rule(rule)
                assert result["success"] == True, f"告警规则创建失败: {rule['name']}"
                assert "rule_id" in result, "返回结果中缺少rule_id"
            
            print("✅ 告警规则创建测试通过")
            
        except Exception as e:
            pytest.fail(f"告警规则创建测试失败: {str(e)}")
    
    def test_alert_rule_evaluation(self):
        """测试告警规则评估"""
        try:
            # 设置告警规则
            for rule in self.test_alert_rules:
                self.monitoring_service.create_alert_rule(rule)
            
            # 测试规则评估
            alerts = self.monitoring_service.evaluate_alert_rules(self.test_metrics)
            
            # 验证告警结果
            assert isinstance(alerts, list), "告警结果应该是列表"
            assert len(alerts) > 0, "应该产生告警"
            
            # 验证告警内容
            for alert in alerts:
                assert "rule_id" in alert, "告警中缺少rule_id"
                assert "rule_name" in alert, "告警中缺少rule_name"
                assert "level" in alert, "告警中缺少level"
                assert "message" in alert, "告警中缺少message"
                assert "timestamp" in alert, "告警中缺少timestamp"
                assert alert["level"] in ["warning", "critical"], "告警级别无效"
            
            print(f"✅ 告警规则评估测试通过 - 产生了 {len(alerts)} 个告警")
            
        except Exception as e:
            pytest.fail(f"告警规则评估测试失败: {str(e)}")
    
    def test_alert_triggering_conditions(self):
        """测试告警触发条件"""
        try:
            # 设置告警规则
            for rule in self.test_alert_rules:
                self.monitoring_service.create_alert_rule(rule)
            
            # 测试不同级别的告警触发
            test_cases = [
                {
                    "name": "合规率告警",
                    "metrics": {"compliance_rate": 75, "risk_score": 3, "violation_count": 5, "system_load": 0.5},
                    "expected_levels": ["warning"]
                },
                {
                    "name": "风险评分告警",
                    "metrics": {"compliance_rate": 85, "risk_score": 8, "violation_count": 5, "system_load": 0.5},
                    "expected_levels": ["critical"]
                },
                {
                    "name": "违规次数告警",
                    "metrics": {"compliance_rate": 85, "risk_score": 3, "violation_count": 25, "system_load": 0.5},
                    "expected_levels": ["warning"]
                },
                {
                    "name": "系统负载告警",
                    "metrics": {"compliance_rate": 85, "risk_score": 3, "violation_count": 5, "system_load": 0.95},
                    "expected_levels": ["critical"]
                }
            ]
            
            for test_case in test_cases:
                alerts = self.monitoring_service.evaluate_alert_rules(test_case["metrics"])
                
                # 验证告警级别
                alert_levels = [alert["level"] for alert in alerts]
                for expected_level in test_case["expected_levels"]:
                    assert expected_level in alert_levels, f"{test_case['name']} 未触发 {expected_level} 级别告警"
                
                print(f"✅ {test_case['name']} 测试通过")
            
        except Exception as e:
            pytest.fail(f"告警触发条件测试失败: {str(e)}")
    
    def test_alert_notification(self):
        """测试告警通知功能"""
        try:
            # 模拟通知渠道
            mock_email_service = Mock()
            mock_sms_service = Mock()
            mock_webhook_service = Mock()
            
            # 设置告警规则
            for rule in self.test_alert_rules:
                self.monitoring_service.create_alert_rule(rule)
            
            # 触发告警
            alerts = self.monitoring_service.evaluate_alert_rules(self.test_metrics)
            
            # 发送通知
            for alert in alerts:
                notification_result = self.monitoring_service.send_alert_notification(
                    alert, 
                    email_service=mock_email_service,
                    sms_service=mock_sms_service,
                    webhook_service=mock_webhook_service
                )
                
                assert notification_result["success"] == True, "告警通知发送失败"
                assert "notification_id" in notification_result, "通知结果中缺少notification_id"
            
            print("✅ 告警通知测试通过")
            
        except Exception as e:
            pytest.fail(f"告警通知测试失败: {str(e)}")
    
    def test_alert_acknowledgment(self):
        """测试告警确认功能"""
        try:
            # 设置告警规则
            for rule in self.test_alert_rules:
                self.monitoring_service.create_alert_rule(rule)
            
            # 触发告警
            alerts = self.monitoring_service.evaluate_alert_rules(self.test_metrics)
            
            # 确认告警
            for alert in alerts:
                acknowledgment_result = self.monitoring_service.acknowledge_alert(
                    alert["rule_id"],
                    user_id="test_user",
                    comment="测试确认"
                )
                
                assert acknowledgment_result["success"] == True, "告警确认失败"
                assert "acknowledgment_id" in acknowledgment_result, "确认结果中缺少acknowledgment_id"
            
            print("✅ 告警确认测试通过")
            
        except Exception as e:
            pytest.fail(f"告警确认测试失败: {str(e)}")
    
    def test_alert_resolution(self):
        """测试告警解决功能"""
        try:
            # 设置告警规则
            for rule in self.test_alert_rules:
                self.monitoring_service.create_alert_rule(rule)
            
            # 触发告警
            alerts = self.monitoring_service.evaluate_alert_rules(self.test_metrics)
            
            # 解决告警
            for alert in alerts:
                resolution_result = self.monitoring_service.resolve_alert(
                    alert["rule_id"],
                    user_id="test_user",
                    resolution_comment="问题已解决"
                )
                
                assert resolution_result["success"] == True, "告警解决失败"
                assert "resolution_id" in resolution_result, "解决结果中缺少resolution_id"
            
            print("✅ 告警解决测试通过")
            
        except Exception as e:
            pytest.fail(f"告警解决测试失败: {str(e)}")
    
    def test_alert_history(self):
        """测试告警历史记录"""
        try:
            # 设置告警规则
            for rule in self.test_alert_rules:
                self.monitoring_service.create_alert_rule(rule)
            
            # 触发多个告警
            for i in range(5):
                test_metrics = self.test_metrics.copy()
                test_metrics["compliance_rate"] = 70 + i
                alerts = self.monitoring_service.evaluate_alert_rules(test_metrics)
                
                # 记录告警历史
                for alert in alerts:
                    self.monitoring_service.record_alert_history(alert)
            
            # 查询告警历史
            history = self.monitoring_service.get_alert_history(
                start_time=datetime.now() - timedelta(hours=1),
                end_time=datetime.now()
            )
            
            assert len(history) > 0, "告警历史记录为空"
            assert len(history) >= 5, "告警历史记录数量不足"
            
            # 验证历史记录结构
            for record in history:
                assert "alert_id" in record, "历史记录中缺少alert_id"
                assert "rule_id" in record, "历史记录中缺少rule_id"
                assert "level" in record, "历史记录中缺少level"
                assert "timestamp" in record, "历史记录中缺少timestamp"
            
            print(f"✅ 告警历史测试通过 - 记录了 {len(history)} 条历史")
            
        except Exception as e:
            pytest.fail(f"告警历史测试失败: {str(e)}")
    
    def test_alert_statistics(self):
        """测试告警统计功能"""
        try:
            # 设置告警规则
            for rule in self.test_alert_rules:
                self.monitoring_service.create_alert_rule(rule)
            
            # 生成测试告警数据
            for i in range(10):
                test_metrics = self.test_metrics.copy()
                test_metrics["compliance_rate"] = 60 + i * 2
                test_metrics["risk_score"] = 5 + i * 0.3
                alerts = self.monitoring_service.evaluate_alert_rules(test_metrics)
                
                for alert in alerts:
                    self.monitoring_service.record_alert_history(alert)
            
            # 获取告警统计
            statistics = self.monitoring_service.get_alert_statistics(
                start_time=datetime.now() - timedelta(hours=1),
                end_time=datetime.now()
            )
            
            # 验证统计结果
            assert "total_alerts" in statistics, "统计中缺少total_alerts"
            assert "warning_count" in statistics, "统计中缺少warning_count"
            assert "critical_count" in statistics, "统计中缺少critical_count"
            assert "resolved_count" in statistics, "统计中缺少resolved_count"
            assert "unresolved_count" in statistics, "统计中缺少unresolved_count"
            
            # 验证统计数值
            assert statistics["total_alerts"] > 0, "总告警数应为正数"
            assert statistics["warning_count"] >= 0, "警告告警数应大于等于0"
            assert statistics["critical_count"] >= 0, "严重告警数应大于等于0"
            
            print(f"✅ 告警统计测试通过 - 总告警: {statistics['total_alerts']}, 警告: {statistics['warning_count']}, 严重: {statistics['critical_count']}")
            
        except Exception as e:
            pytest.fail(f"告警统计测试失败: {str(e)}")
    
    def test_alert_rule_management(self):
        """测试告警规则管理"""
        try:
            # 创建告警规则
            rule_ids = []
            for rule in self.test_alert_rules:
                result = self.monitoring_service.create_alert_rule(rule)
                rule_ids.append(result["rule_id"])
            
            # 测试获取所有规则
            all_rules = self.monitoring_service.get_alert_rules()
            assert len(all_rules) == len(self.test_alert_rules), "规则数量不匹配"
            
            # 测试更新规则
            updated_rule = self.test_alert_rules[0].copy()
            updated_rule["name"] = "更新后的规则"
            updated_rule["rule_id"] = rule_ids[0]
            
            update_result = self.monitoring_service.update_alert_rule(updated_rule)
            assert update_result["success"] == True, "规则更新失败"
            
            # 测试禁用规则
            disable_result = self.monitoring_service.disable_alert_rule(rule_ids[0])
            assert disable_result["success"] == True, "规则禁用失败"
            
            # 测试启用规则
            enable_result = self.monitoring_service.enable_alert_rule(rule_ids[0])
            assert enable_result["success"] == True, "规则启用失败"
            
            # 测试删除规则
            delete_result = self.monitoring_service.delete_alert_rule(rule_ids[-1])
            assert delete_result["success"] == True, "规则删除失败"
            
            print("✅ 告警规则管理测试通过")
            
        except Exception as e:
            pytest.fail(f"告警规则管理测试失败: {str(e)}")
    
    def test_alert_escalation(self):
        """测试告警升级功能"""
        try:
            # 设置升级规则
            escalation_rules = [
                {
                    "level": "warning",
                    "escalation_time": 300,  # 5分钟
                    "escalation_level": "critical"
                },
                {
                    "level": "critical",
                    "escalation_time": 600,  # 10分钟
                    "escalation_level": "emergency"
                }
            ]
            
            self.monitoring_service.set_escalation_rules(escalation_rules)
            
            # 创建测试告警
            test_alert = {
                "rule_id": "test_rule",
                "rule_name": "测试规则",
                "level": "warning",
                "message": "测试告警",
                "timestamp": datetime.now() - timedelta(minutes=6)  # 6分钟前
            }
            
            # 检查升级
            escalated_alerts = self.monitoring_service.check_alert_escalation([test_alert])
            
            assert len(escalated_alerts) > 0, "应该产生升级告警"
            
            for escalated_alert in escalated_alerts:
                assert escalated_alert["level"] == "critical", "告警应该升级为严重级别"
                assert "escalation_reason" in escalated_alert, "升级告警中缺少升级原因"
            
            print("✅ 告警升级测试通过")
            
        except Exception as e:
            pytest.fail(f"告警升级测试失败: {str(e)}")
    
    def test_alert_performance(self):
        """测试告警性能"""
        try:
            import time
            
            # 设置告警规则
            for rule in self.test_alert_rules:
                self.monitoring_service.create_alert_rule(rule)
            
            # 测试告警评估性能
            start_time = time.time()
            
            for i in range(100):
                test_metrics = self.test_metrics.copy()
                test_metrics["compliance_rate"] = 70 + (i % 30)
                alerts = self.monitoring_service.evaluate_alert_rules(test_metrics)
                assert isinstance(alerts, list), "告警评估失败"
            
            evaluation_time = time.time() - start_time
            
            # 性能断言（100次告警评估应在2秒内完成）
            assert evaluation_time < 2.0, f"告警评估性能过慢: {evaluation_time:.2f}秒"
            
            # 测试告警历史记录性能
            start_time = time.time()
            
            for i in range(50):
                test_alert = {
                    "rule_id": f"test_rule_{i}",
                    "rule_name": f"测试规则{i}",
                    "level": "warning",
                    "message": f"测试告警{i}",
                    "timestamp": datetime.now()
                }
                self.monitoring_service.record_alert_history(test_alert)
            
            history_time = time.time() - start_time
            
            # 性能断言（50次历史记录应在1秒内完成）
            assert history_time < 1.0, f"告警历史记录性能过慢: {history_time:.2f}秒"
            
            print(f"✅ 告警性能测试通过 - 评估: {evaluation_time:.3f}s, 历史记录: {history_time:.3f}s")
            
        except Exception as e:
            pytest.fail(f"告警性能测试失败: {str(e)}")


class TestRiskAlertsAPI:
    """风险告警API测试类"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """测试前准备"""
        self.client = TestClient(app)
        self.test_alert_rule = {
            "name": "API测试规则",
            "description": "API测试用告警规则",
            "condition": "compliance_rate < 80",
            "level": "warning",
            "enabled": True,
            "notification_channels": ["email"]
        }
    
    def test_create_alert_rule_api(self):
        """测试创建告警规则API"""
        try:
            response = self.client.post(
                "/api/v1/monitoring/alert-rules",
                json=self.test_alert_rule
            )
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "success" in result, "响应中缺少success字段"
            assert "rule_id" in result, "响应中缺少rule_id字段"
            assert result["success"] == True, "告警规则创建失败"
            
            print("✅ 创建告警规则API测试通过")
            
        except Exception as e:
            pytest.fail(f"创建告警规则API测试失败: {str(e)}")
    
    def test_get_alert_rules_api(self):
        """测试获取告警规则API"""
        try:
            response = self.client.get("/api/v1/monitoring/alert-rules")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "rules" in result, "响应中缺少rules字段"
            assert isinstance(result["rules"], list), "rules字段应该是列表"
            
            print("✅ 获取告警规则API测试通过")
            
        except Exception as e:
            pytest.fail(f"获取告警规则API测试失败: {str(e)}")
    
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
    
    def test_acknowledge_alert_api(self):
        """测试确认告警API"""
        try:
            # 首先创建一个告警
            alert_data = {
                "rule_id": "test_rule",
                "rule_name": "测试规则",
                "level": "warning",
                "message": "测试告警"
            }
            
            # 确认告警
            response = self.client.post(
                "/api/v1/monitoring/alerts/acknowledge",
                json={
                    "alert_id": "test_alert",
                    "user_id": "test_user",
                    "comment": "测试确认"
                }
            )
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "success" in result, "响应中缺少success字段"
            assert result["success"] == True, "告警确认失败"
            
            print("✅ 确认告警API测试通过")
            
        except Exception as e:
            pytest.fail(f"确认告警API测试失败: {str(e)}")
    
    def test_resolve_alert_api(self):
        """测试解决告警API"""
        try:
            response = self.client.post(
                "/api/v1/monitoring/alerts/resolve",
                json={
                    "alert_id": "test_alert",
                    "user_id": "test_user",
                    "resolution_comment": "问题已解决"
                }
            )
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "success" in result, "响应中缺少success字段"
            assert result["success"] == True, "告警解决失败"
            
            print("✅ 解决告警API测试通过")
            
        except Exception as e:
            pytest.fail(f"解决告警API测试失败: {str(e)}")
    
    def test_get_alert_statistics_api(self):
        """测试获取告警统计API"""
        try:
            response = self.client.get("/api/v1/monitoring/alerts/statistics")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "total_alerts" in result, "响应中缺少total_alerts字段"
            assert "warning_count" in result, "响应中缺少warning_count字段"
            assert "critical_count" in result, "响应中缺少critical_count字段"
            assert "resolved_count" in result, "响应中缺少resolved_count字段"
            
            print("✅ 获取告警统计API测试通过")
            
        except Exception as e:
            pytest.fail(f"获取告警统计API测试失败: {str(e)}")
    
    def test_get_alert_history_api(self):
        """测试获取告警历史API"""
        try:
            response = self.client.get("/api/v1/monitoring/alerts/history")
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "history" in result, "响应中缺少history字段"
            assert "count" in result, "响应中缺少count字段"
            assert isinstance(result["history"], list), "history字段应该是列表"
            
            print("✅ 获取告警历史API测试通过")
            
        except Exception as e:
            pytest.fail(f"获取告警历史API测试失败: {str(e)}")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "--tb=short"])
