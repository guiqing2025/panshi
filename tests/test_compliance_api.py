"""
数据合规审计系统API接口测试
测试合规分析、风险评估、敏感信息检测等API端点
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from uuid import uuid4, UUID
from fastapi.testclient import TestClient
from fastapi import FastAPI

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'services', 'main-app'))

from app.api.v1.compliance import router
from app.models.compliance import (
    ComplianceAnalysisRequest,
    ComplianceAnalysisResponse,
    ComplianceRuleCreate,
    ComplianceRuleUpdate,
    ComplianceReportRequest,
    RiskAlertRequest,
    RiskLevel,
    ComplianceStatus,
    AnalysisType,
    IndustryType
)


# 创建测试应用
app = FastAPI()
app.include_router(router)

# 创建测试客户端
client = TestClient(app)


class TestComplianceAPI:
    """测试合规分析API"""
    
    @pytest.fixture
    def mock_current_user(self):
        """模拟当前用户"""
        return {
            "id": str(uuid4()),
            "username": "test_user",
            "email": "test@example.com"
        }
    
    @pytest.fixture
    def mock_auth_dependency(self, mock_current_user):
        """模拟认证依赖"""
        def mock_get_current_user():
            return mock_current_user
        return mock_get_current_user
    
    def test_health_check(self):
        """测试健康检查接口"""
        response = client.get("/compliance/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "compliance_analysis"
        assert "timestamp" in data
    
    @patch('services.main-app.app.api.v1.compliance.compliance_analysis_service')
    def test_analyze_document_compliance(self, mock_service, mock_auth_dependency):
        """测试文档合规性分析接口"""
        # 模拟服务响应
        mock_analysis = Mock()
        mock_analysis.id = uuid4()
        mock_analysis.risk_score = 75
        mock_analysis.risk_level = RiskLevel.HIGH
        mock_analysis.compliance_status = ComplianceStatus.PARTIAL_COMPLIANT
        mock_analysis.violations = [{"type": "敏感信息", "severity": "high"}]
        mock_analysis.recommendations = [{"action": "数据脱敏", "priority": "high"}]
        mock_analysis.sensitive_data = [{"type": "身份证号", "count": 2}]
        mock_analysis.analysis_summary = "发现敏感信息需要处理"
        mock_analysis.created_at = datetime.utcnow()
        
        mock_service.analyze_document = AsyncMock(return_value=mock_analysis)
        
        # 模拟认证依赖
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            request_data = {
                "document_id": str(uuid4()),
                "analysis_type": "comprehensive",
                "industry_type": "general"
            }
            
            response = client.post("/compliance/analyze", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "analysis_id" in data
            assert data["risk_score"] == 75
            assert data["risk_level"] == "high"
            assert data["compliance_status"] == "partial_compliant"
            assert len(data["violations"]) == 1
            assert len(data["recommendations"]) == 1
            assert len(data["sensitive_data"]) == 1
    
    @patch('services.main-app.app.api.v1.compliance.compliance_analysis_service')
    def test_get_analysis_by_id(self, mock_service, mock_auth_dependency):
        """测试根据ID获取分析结果接口"""
        analysis_id = uuid4()
        mock_analysis = Mock()
        mock_analysis.id = analysis_id
        mock_analysis.document_id = uuid4()
        mock_analysis.user_id = uuid4()
        mock_analysis.risk_score = 60
        mock_analysis.risk_level = RiskLevel.MEDIUM
        mock_analysis.compliance_status = ComplianceStatus.COMPLIANT
        
        mock_service.get_analysis_by_id = AsyncMock(return_value=mock_analysis)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get(f"/compliance/analysis/{analysis_id}")
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == str(analysis_id)
            assert data["risk_score"] == 60
            assert data["risk_level"] == "medium"
    
    @patch('services.main-app.app.api.v1.compliance.compliance_analysis_service')
    def test_get_analysis_by_id_not_found(self, mock_service, mock_auth_dependency):
        """测试获取不存在的分析结果"""
        analysis_id = uuid4()
        mock_service.get_analysis_by_id = AsyncMock(return_value=None)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get(f"/compliance/analysis/{analysis_id}")
            
            assert response.status_code == 404
            data = response.json()
            assert "分析结果不存在" in data["detail"]
    
    @patch('services.main-app.app.api.v1.compliance.compliance_analysis_service')
    def test_get_user_analyses(self, mock_service, mock_auth_dependency):
        """测试获取用户分析历史接口"""
        mock_analyses = [
            Mock(id=uuid4(), risk_score=70, risk_level=RiskLevel.HIGH),
            Mock(id=uuid4(), risk_score=30, risk_level=RiskLevel.LOW)
        ]
        mock_service.get_user_analyses = AsyncMock(return_value=mock_analyses)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get("/compliance/analysis?limit=10&offset=0")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["risk_score"] == 70
            assert data[1]["risk_score"] == 30
    
    @patch('services.main-app.app.api.v1.compliance.compliance_analysis_service')
    def test_get_compliance_statistics(self, mock_service, mock_auth_dependency):
        """测试获取合规统计信息接口"""
        mock_stats = Mock()
        mock_stats.total_analyses = 100
        mock_stats.compliant_analyses = 75
        mock_stats.non_compliant_analyses = 25
        mock_stats.high_risk_analyses = 10
        mock_stats.average_risk_score = 65.5
        mock_stats.risk_distribution = {"low": 60, "medium": 30, "high": 8, "critical": 2}
        mock_stats.industry_distribution = {"healthcare": 40, "financial": 30, "general": 30}
        mock_stats.violation_types = {"sensitive_data": 15, "privacy_violation": 8}
        
        mock_service.get_compliance_statistics = AsyncMock(return_value=mock_stats)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get("/compliance/statistics")
            
            assert response.status_code == 200
            data = response.json()
            assert data["total_analyses"] == 100
            assert data["compliant_analyses"] == 75
            assert data["average_risk_score"] == 65.5


class TestComplianceRuleAPI:
    """测试合规规则API"""
    
    @pytest.fixture
    def mock_current_user(self):
        """模拟当前用户"""
        return {
            "id": str(uuid4()),
            "username": "test_user",
            "email": "test@example.com"
        }
    
    @pytest.fixture
    def mock_auth_dependency(self, mock_current_user):
        """模拟认证依赖"""
        def mock_get_current_user():
            return mock_current_user
        return mock_get_current_user
    
    @patch('services.main-app.app.api.v1.compliance.compliance_rule_service')
    def test_create_compliance_rule(self, mock_service, mock_auth_dependency):
        """测试创建合规规则接口"""
        mock_rule = Mock()
        mock_rule.id = uuid4()
        mock_rule.rule_name = "测试规则"
        mock_rule.rule_type = "PII"
        mock_rule.risk_level = RiskLevel.MEDIUM
        mock_rule.industry_type = IndustryType.GENERAL
        mock_rule.is_active = True
        
        mock_service.create_rule = AsyncMock(return_value=mock_rule)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            request_data = {
                "rule_name": "测试规则",
                "rule_type": "PII",
                "field_pattern": r"^\d+$",
                "risk_level": "medium",
                "description": "测试规则描述",
                "industry_type": "general",
                "is_active": True
            }
            
            response = client.post("/compliance/rules", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert data["rule_name"] == "测试规则"
            assert data["rule_type"] == "PII"
            assert data["risk_level"] == "medium"
    
    @patch('services.main-app.app.api.v1.compliance.compliance_rule_service')
    def test_get_compliance_rules(self, mock_service, mock_auth_dependency):
        """测试获取合规规则列表接口"""
        mock_rules = [
            Mock(id=uuid4(), rule_name="规则1", rule_type="PII", risk_level=RiskLevel.HIGH),
            Mock(id=uuid4(), rule_name="规则2", rule_type="SENSITIVE", risk_level=RiskLevel.MEDIUM)
        ]
        mock_service.get_rules = AsyncMock(return_value=mock_rules)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get("/compliance/rules?industry_type=general&is_active=true")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["rule_name"] == "规则1"
            assert data[1]["rule_name"] == "规则2"
    
    @patch('services.main-app.app.api.v1.compliance.compliance_rule_service')
    def test_update_compliance_rule(self, mock_service, mock_auth_dependency):
        """测试更新合规规则接口"""
        rule_id = uuid4()
        mock_rule = Mock()
        mock_rule.id = rule_id
        mock_rule.rule_name = "更新后的规则"
        mock_rule.rule_type = "PII"
        mock_rule.risk_level = RiskLevel.LOW
        mock_rule.is_active = False
        
        mock_service.update_rule = AsyncMock(return_value=mock_rule)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            request_data = {
                "rule_name": "更新后的规则",
                "risk_level": "low",
                "is_active": False
            }
            
            response = client.put(f"/compliance/rules/{rule_id}", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert data["rule_name"] == "更新后的规则"
            assert data["risk_level"] == "low"
            assert data["is_active"] is False
    
    @patch('services.main-app.app.api.v1.compliance.compliance_rule_service')
    def test_update_compliance_rule_not_found(self, mock_service, mock_auth_dependency):
        """测试更新不存在的合规规则"""
        rule_id = uuid4()
        mock_service.update_rule = AsyncMock(return_value=None)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            request_data = {"rule_name": "不存在的规则"}
            
            response = client.put(f"/compliance/rules/{rule_id}", json=request_data)
            
            assert response.status_code == 404
            data = response.json()
            assert "规则不存在" in data["detail"]
    
    @patch('services.main-app.app.api.v1.compliance.compliance_rule_service')
    def test_delete_compliance_rule(self, mock_service, mock_auth_dependency):
        """测试删除合规规则接口"""
        rule_id = uuid4()
        mock_service.delete_rule = AsyncMock(return_value=True)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.delete(f"/compliance/rules/{rule_id}")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "规则删除成功" in data["message"]
    
    @patch('services.main-app.app.api.v1.compliance.compliance_rule_service')
    def test_delete_compliance_rule_not_found(self, mock_service, mock_auth_dependency):
        """测试删除不存在的合规规则"""
        rule_id = uuid4()
        mock_service.delete_rule = AsyncMock(return_value=False)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.delete(f"/compliance/rules/{rule_id}")
            
            assert response.status_code == 404
            data = response.json()
            assert "规则不存在" in data["detail"]


class TestComplianceReportAPI:
    """测试合规报告API"""
    
    @pytest.fixture
    def mock_current_user(self):
        """模拟当前用户"""
        return {
            "id": str(uuid4()),
            "username": "test_user",
            "email": "test@example.com"
        }
    
    @pytest.fixture
    def mock_auth_dependency(self, mock_current_user):
        """模拟认证依赖"""
        def mock_get_current_user():
            return mock_current_user
        return mock_get_current_user
    
    def test_create_compliance_report(self, mock_auth_dependency):
        """测试创建合规报告接口"""
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            request_data = {
                "analysis_id": str(uuid4()),
                "report_type": "summary",
                "format": "pdf"
            }
            
            response = client.post("/compliance/reports", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "report_id" in data
            assert "file_path" in data
            assert "download_url" in data
            assert "created_at" in data
    
    def test_download_compliance_report(self, mock_auth_dependency):
        """测试下载合规报告接口"""
        report_id = uuid4()
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get(f"/compliance/reports/{report_id}/download")
            
            assert response.status_code == 200
            assert response.headers["content-type"] == "application/pdf"
            assert "attachment" in response.headers["content-disposition"]


class TestRiskAlertAPI:
    """测试风险告警API"""
    
    @pytest.fixture
    def mock_current_user(self):
        """模拟当前用户"""
        return {
            "id": str(uuid4()),
            "username": "test_user",
            "email": "test@example.com"
        }
    
    @pytest.fixture
    def mock_auth_dependency(self, mock_current_user):
        """模拟认证依赖"""
        def mock_get_current_user():
            return mock_current_user
        return mock_current_user
    
    @patch('services.main-app.app.api.v1.compliance.risk_alert_service')
    def test_create_risk_alert(self, mock_service, mock_auth_dependency):
        """测试创建风险告警接口"""
        mock_alert = Mock()
        mock_alert.id = uuid4()
        mock_alert.is_resolved = False
        mock_alert.created_at = datetime.utcnow()
        
        mock_service.create_alert = AsyncMock(return_value=mock_alert)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            request_data = {
                "user_id": str(uuid4()),
                "alert_type": "sensitive_data_detected",
                "severity": "high",
                "title": "发现敏感信息",
                "description": "在文档中检测到未脱敏的身份证号",
                "source": "compliance_analysis"
            }
            
            response = client.post("/compliance/alerts", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "alert_id" in data
            assert data["is_resolved"] is False
            assert "created_at" in data
    
    @patch('services.main-app.app.api.v1.compliance.risk_alert_service')
    def test_get_user_alerts(self, mock_service, mock_auth_dependency):
        """测试获取用户告警接口"""
        mock_alerts = [
            Mock(id=uuid4(), title="告警1", severity=RiskLevel.HIGH, is_resolved=False),
            Mock(id=uuid4(), title="告警2", severity=RiskLevel.MEDIUM, is_resolved=True)
        ]
        mock_service.get_user_alerts = AsyncMock(return_value=mock_alerts)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get("/compliance/alerts?is_resolved=false")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["title"] == "告警1"
            assert data[1]["title"] == "告警2"
    
    @patch('services.main-app.app.api.v1.compliance.risk_alert_service')
    def test_resolve_risk_alert(self, mock_service, mock_auth_dependency):
        """测试解决风险告警接口"""
        alert_id = uuid4()
        mock_alert = Mock()
        mock_alert.id = alert_id
        mock_alert.is_resolved = True
        mock_alert.resolution_notes = "已处理"
        
        mock_service.resolve_alert = AsyncMock(return_value=mock_alert)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.put(f"/compliance/alerts/{alert_id}/resolve?resolution_notes=已处理")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "告警已解决" in data["message"]
    
    @patch('services.main-app.app.api.v1.compliance.risk_alert_service')
    def test_resolve_risk_alert_not_found(self, mock_service, mock_auth_dependency):
        """测试解决不存在的风险告警"""
        alert_id = uuid4()
        mock_service.resolve_alert = AsyncMock(return_value=None)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.put(f"/compliance/alerts/{alert_id}/resolve?resolution_notes=已处理")
            
            assert response.status_code == 404
            data = response.json()
            assert "告警不存在" in data["detail"]


class TestBatchOperationsAPI:
    """测试批量操作API"""
    
    @pytest.fixture
    def mock_current_user(self):
        """模拟当前用户"""
        return {
            "id": str(uuid4()),
            "username": "test_user",
            "email": "test@example.com"
        }
    
    @pytest.fixture
    def mock_auth_dependency(self, mock_current_user):
        """模拟认证依赖"""
        def mock_get_current_user():
            return mock_current_user
        return mock_get_current_user
    
    def test_batch_analyze_documents(self, mock_auth_dependency):
        """测试批量分析文档接口"""
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            request_data = {
                "document_ids": [str(uuid4()), str(uuid4())],
                "analysis_type": "comprehensive",
                "industry_type": "general"
            }
            
            response = client.post("/compliance/analyze/batch", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "已启动" in data["message"]
            assert len(data["results"]) == 2
    
    def test_get_batch_analysis_status(self, mock_auth_dependency):
        """测试获取批量分析状态接口"""
        batch_id = "batch_123456"
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get(f"/compliance/analyze/batch/{batch_id}/status")
            
            assert response.status_code == 200
            data = response.json()
            assert data["batch_id"] == batch_id
            assert data["status"] == "processing"
            assert "total" in data
            assert "completed" in data
            assert "progress" in data


class TestExportAPI:
    """测试导出API"""
    
    @pytest.fixture
    def mock_current_user(self):
        """模拟当前用户"""
        return {
            "id": str(uuid4()),
            "username": "test_user",
            "email": "test@example.com"
        }
    
    @pytest.fixture
    def mock_auth_dependency(self, mock_current_user):
        """模拟认证依赖"""
        def mock_get_current_user():
            return mock_current_user
        return mock_get_current_user
    
    @patch('services.main-app.app.api.v1.compliance.compliance_analysis_service')
    def test_export_compliance_statistics_json(self, mock_service, mock_auth_dependency):
        """测试导出合规统计信息（JSON格式）"""
        mock_stats = Mock()
        mock_stats.total_analyses = 100
        mock_stats.compliant_analyses = 75
        mock_stats.dict.return_value = {
            "total_analyses": 100,
            "compliant_analyses": 75,
            "non_compliant_analyses": 25
        }
        
        mock_service.get_compliance_statistics = AsyncMock(return_value=mock_stats)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get("/compliance/export/statistics?format=json")
            
            assert response.status_code == 200
            data = response.json()
            assert data["total_analyses"] == 100
            assert data["compliant_analyses"] == 75
    
    @patch('services.main-app.app.api.v1.compliance.compliance_analysis_service')
    def test_export_compliance_statistics_csv(self, mock_service, mock_auth_dependency):
        """测试导出合规统计信息（CSV格式）"""
        mock_stats = Mock()
        mock_stats.total_analyses = 100
        mock_stats.compliant_analyses = 75
        mock_stats.non_compliant_analyses = 25
        mock_stats.high_risk_analyses = 10
        mock_stats.average_risk_score = 65.5
        
        mock_service.get_compliance_statistics = AsyncMock(return_value=mock_stats)
        
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get("/compliance/export/statistics?format=csv")
            
            assert response.status_code == 200
            assert response.headers["content-type"] == "text/csv; charset=utf-8"
            assert "attachment" in response.headers["content-disposition"]
            content = response.text
            assert "指标,值" in content
            assert "总分析数,100" in content


class TestMonitoringAPI:
    """测试监控API"""
    
    @pytest.fixture
    def mock_current_user(self):
        """模拟当前用户"""
        return {
            "id": str(uuid4()),
            "username": "test_user",
            "email": "test@example.com"
        }
    
    @pytest.fixture
    def mock_auth_dependency(self, mock_current_user):
        """模拟认证依赖"""
        def mock_get_current_user():
            return mock_current_user
        return mock_get_current_user
    
    def test_get_compliance_monitoring_status(self, mock_auth_dependency):
        """测试获取合规监控状态接口"""
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.get("/compliance/monitoring/status")
            
            assert response.status_code == 200
            data = response.json()
            assert "monitoring_enabled" in data
            assert "last_scan" in data
            assert "active_alerts" in data
            assert "risk_level" in data
            assert "compliance_score" in data
    
    def test_start_compliance_monitoring(self, mock_auth_dependency):
        """测试启动合规监控接口"""
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.post("/compliance/monitoring/start")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "合规监控已启动" in data["message"]
            assert "monitoring_id" in data
    
    def test_stop_compliance_monitoring(self, mock_auth_dependency):
        """测试停止合规监控接口"""
        with patch('services.main-app.app.api.v1.compliance.get_current_active_user', mock_auth_dependency):
            response = client.post("/compliance/monitoring/stop")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "合规监控已停止" in data["message"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
