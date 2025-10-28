"""
数据合规审计系统数据模型测试
测试合规分析、风险评估、敏感信息检测等相关数据模型
"""

import pytest
from datetime import datetime
from uuid import uuid4
from pydantic import ValidationError

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'services', 'main-app'))

from app.models.compliance import (
    ComplianceRule,
    ComplianceRuleCreate,
    ComplianceRuleUpdate,
    SensitiveDataDetection,
    SensitiveDataDetectionCreate,
    ComplianceAnalysis,
    ComplianceAnalysisCreate,
    ComplianceAnalysisUpdate,
    ComplianceReport,
    ComplianceReportCreate,
    RiskAlert,
    RiskAlertCreate,
    RiskAlertUpdate,
    ComplianceStatistics,
    ComplianceAnalysisRequest,
    ComplianceAnalysisResponse,
    ComplianceReportRequest,
    ComplianceReportResponse,
    RiskAlertRequest,
    RiskAlertResponse,
    RiskLevel,
    ComplianceStatus,
    AnalysisType,
    IndustryType,
    SensitiveDataType,
    validate_risk_score,
    validate_confidence_score,
    compliance_rule_db_to_pydantic,
    compliance_analysis_db_to_pydantic
)


class TestComplianceRule:
    """测试合规规则模型"""
    
    def test_compliance_rule_create(self):
        """测试创建合规规则"""
        rule_data = {
            "rule_name": "身份证号格式检查",
            "rule_type": "PII",
            "field_pattern": r"^\d{17}[\dXx]$",
            "risk_level": RiskLevel.HIGH,
            "description": "身份证号必须符合18位格式",
            "industry_type": IndustryType.GENERAL,
            "is_active": True
        }
        
        rule = ComplianceRuleCreate(**rule_data)
        assert rule.rule_name == "身份证号格式检查"
        assert rule.rule_type == "PII"
        assert rule.risk_level == RiskLevel.HIGH
        assert rule.industry_type == IndustryType.GENERAL
        assert rule.is_active is True
    
    def test_compliance_rule_update(self):
        """测试更新合规规则"""
        update_data = {
            "rule_name": "更新后的规则名称",
            "is_active": False
        }
        
        rule_update = ComplianceRuleUpdate(**update_data)
        assert rule_update.rule_name == "更新后的规则名称"
        assert rule_update.is_active is False
        assert rule_update.rule_type is None
    
    def test_compliance_rule_full(self):
        """测试完整合规规则模型"""
        rule = ComplianceRule(
            id=uuid4(),
            rule_name="手机号格式检查",
            rule_type="PII",
            field_pattern=r"^1[3-9]\d{9}$",
            risk_level=RiskLevel.MEDIUM,
            description="手机号必须符合中国大陆格式",
            industry_type=IndustryType.GENERAL,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        assert rule.rule_name == "手机号格式检查"
        assert rule.risk_level == RiskLevel.MEDIUM
        assert rule.is_active is True


class TestSensitiveDataDetection:
    """测试敏感信息检测模型"""
    
    def test_sensitive_data_detection_create(self):
        """测试创建敏感信息检测"""
        detection_data = {
            "analysis_id": uuid4(),
            "data_type": SensitiveDataType.PERSONAL_ID,
            "field_name": "身份证号",
            "field_value": "110101199001011234",
            "confidence_score": 0.95,
            "risk_level": RiskLevel.HIGH,
            "context": "员工信息表中的身份证号字段"
        }
        
        detection = SensitiveDataDetectionCreate(**detection_data)
        assert detection.data_type == SensitiveDataType.PERSONAL_ID
        assert detection.confidence_score == 0.95
        assert detection.risk_level == RiskLevel.HIGH
    
    def test_sensitive_data_detection_full(self):
        """测试完整敏感信息检测模型"""
        detection = SensitiveDataDetection(
            id=uuid4(),
            analysis_id=uuid4(),
            data_type=SensitiveDataType.PHONE_NUMBER,
            field_name="手机号",
            field_value="13812345678",
            confidence_score=0.88,
            risk_level=RiskLevel.MEDIUM,
            context="客户信息表中的手机号字段",
            created_at=datetime.utcnow()
        )
        
        assert detection.data_type == SensitiveDataType.PHONE_NUMBER
        assert detection.confidence_score == 0.88
        assert detection.risk_level == RiskLevel.MEDIUM


class TestComplianceAnalysis:
    """测试合规分析模型"""
    
    def test_compliance_analysis_create(self):
        """测试创建合规分析"""
        analysis_data = {
            "document_id": uuid4(),
            "user_id": uuid4(),
            "analysis_type": AnalysisType.COMPREHENSIVE,
            "industry_type": IndustryType.HEALTHCARE,
            "custom_rules": [
                {"rule_name": "HIPAA合规检查", "rule_type": "privacy"}
            ]
        }
        
        analysis = ComplianceAnalysisCreate(**analysis_data)
        assert analysis.analysis_type == AnalysisType.COMPREHENSIVE
        assert analysis.industry_type == IndustryType.HEALTHCARE
        assert len(analysis.custom_rules) == 1
    
    def test_compliance_analysis_update(self):
        """测试更新合规分析"""
        update_data = {
            "analysis_type": AnalysisType.SENSITIVE_DATA,
            "industry_type": IndustryType.FINANCIAL
        }
        
        analysis_update = ComplianceAnalysisUpdate(**update_data)
        assert analysis_update.analysis_type == AnalysisType.SENSITIVE_DATA
        assert analysis_update.industry_type == IndustryType.FINANCIAL
    
    def test_compliance_analysis_full(self):
        """测试完整合规分析模型"""
        analysis = ComplianceAnalysis(
            id=uuid4(),
            document_id=uuid4(),
            user_id=uuid4(),
            analysis_type=AnalysisType.RISK_ASSESSMENT,
            industry_type=IndustryType.GENERAL,
            risk_score=75,
            risk_level=RiskLevel.HIGH,
            compliance_status=ComplianceStatus.PARTIAL_COMPLIANT,
            violations=[
                {"type": "敏感信息泄露", "severity": "high", "description": "发现身份证号未脱敏"}
            ],
            recommendations=[
                {"action": "数据脱敏", "priority": "high", "description": "对身份证号进行脱敏处理"}
            ],
            sensitive_data=[
                {"type": "身份证号", "count": 5, "locations": ["第1行", "第3行"]}
            ],
            analysis_summary="发现5处敏感信息，建议立即处理",
            custom_rules=None,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        assert analysis.risk_score == 75
        assert analysis.risk_level == RiskLevel.HIGH
        assert analysis.compliance_status == ComplianceStatus.PARTIAL_COMPLIANT
        assert len(analysis.violations) == 1
        assert len(analysis.recommendations) == 1


class TestComplianceReport:
    """测试合规报告模型"""
    
    def test_compliance_report_create(self):
        """测试创建合规报告"""
        report_data = {
            "analysis_id": uuid4(),
            "report_type": "compliance_summary",
            "report_data": {
                "risk_score": 75,
                "violations_count": 5,
                "recommendations_count": 3
            },
            "file_path": "/reports/compliance_report_20250123.pdf"
        }
        
        report = ComplianceReportCreate(**report_data)
        assert report.report_type == "compliance_summary"
        assert report.report_data["risk_score"] == 75
        assert report.file_path is not None
    
    def test_compliance_report_full(self):
        """测试完整合规报告模型"""
        report = ComplianceReport(
            id=uuid4(),
            analysis_id=uuid4(),
            report_type="detailed_analysis",
            report_data={
                "summary": "合规分析报告",
                "details": "详细分析结果"
            },
            file_path="/reports/detailed_report.pdf",
            created_at=datetime.utcnow()
        )
        
        assert report.report_type == "detailed_analysis"
        assert report.file_path == "/reports/detailed_report.pdf"


class TestRiskAlert:
    """测试风险告警模型"""
    
    def test_risk_alert_create(self):
        """测试创建风险告警"""
        alert_data = {
            "user_id": uuid4(),
            "alert_type": "sensitive_data_detected",
            "severity": RiskLevel.HIGH,
            "title": "发现敏感信息",
            "description": "在文档中检测到未脱敏的身份证号",
            "source": "compliance_analysis"
        }
        
        alert = RiskAlertCreate(**alert_data)
        assert alert.alert_type == "sensitive_data_detected"
        assert alert.severity == RiskLevel.HIGH
        assert alert.is_resolved is False
    
    def test_risk_alert_update(self):
        """测试更新风险告警"""
        update_data = {
            "is_resolved": True,
            "resolution_notes": "已处理敏感信息脱敏"
        }
        
        alert_update = RiskAlertUpdate(**update_data)
        assert alert_update.is_resolved is True
        assert alert_update.resolution_notes == "已处理敏感信息脱敏"
    
    def test_risk_alert_full(self):
        """测试完整风险告警模型"""
        alert = RiskAlert(
            id=uuid4(),
            user_id=uuid4(),
            alert_type="compliance_violation",
            severity=RiskLevel.CRITICAL,
            title="严重合规违规",
            description="发现严重的数据保护违规行为",
            source="automated_scanner",
            is_resolved=False,
            resolution_notes=None,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        assert alert.severity == RiskLevel.CRITICAL
        assert alert.is_resolved is False


class TestComplianceStatistics:
    """测试合规统计模型"""
    
    def test_compliance_statistics(self):
        """测试合规统计模型"""
        stats = ComplianceStatistics(
            total_analyses=100,
            compliant_analyses=75,
            non_compliant_analyses=25,
            high_risk_analyses=10,
            average_risk_score=65.5,
            risk_distribution={
                "low": 60,
                "medium": 30,
                "high": 8,
                "critical": 2
            },
            industry_distribution={
                "healthcare": 40,
                "financial": 30,
                "general": 30
            },
            violation_types={
                "sensitive_data": 15,
                "privacy_violation": 8,
                "access_control": 2
            }
        )
        
        assert stats.total_analyses == 100
        assert stats.compliant_analyses == 75
        assert stats.average_risk_score == 65.5
        assert stats.risk_distribution["low"] == 60


class TestRequestResponseModels:
    """测试请求和响应模型"""
    
    def test_compliance_analysis_request(self):
        """测试合规分析请求模型"""
        request = ComplianceAnalysisRequest(
            document_id=uuid4(),
            analysis_type=AnalysisType.COMPREHENSIVE,
            industry_type=IndustryType.HEALTHCARE,
            custom_rules=[
                {"rule_name": "HIPAA检查", "rule_type": "privacy"}
            ]
        )
        
        assert request.analysis_type == AnalysisType.COMPREHENSIVE
        assert request.industry_type == IndustryType.HEALTHCARE
    
    def test_compliance_analysis_response(self):
        """测试合规分析响应模型"""
        response = ComplianceAnalysisResponse(
            analysis_id=uuid4(),
            risk_score=80,
            risk_level=RiskLevel.HIGH,
            compliance_status=ComplianceStatus.NON_COMPLIANT,
            violations=[
                {"type": "敏感信息", "severity": "high"}
            ],
            recommendations=[
                {"action": "脱敏处理", "priority": "high"}
            ],
            sensitive_data=[
                {"type": "身份证号", "count": 3}
            ],
            analysis_summary="发现3处敏感信息需要处理",
            created_at=datetime.utcnow()
        )
        
        assert response.risk_score == 80
        assert response.risk_level == RiskLevel.HIGH
        assert response.compliance_status == ComplianceStatus.NON_COMPLIANT
    
    def test_compliance_report_request(self):
        """测试合规报告请求模型"""
        request = ComplianceReportRequest(
            analysis_id=uuid4(),
            report_type="summary",
            format="pdf"
        )
        
        assert request.report_type == "summary"
        assert request.format == "pdf"
    
    def test_compliance_report_response(self):
        """测试合规报告响应模型"""
        response = ComplianceReportResponse(
            report_id=uuid4(),
            file_path="/reports/report_123.pdf",
            download_url="https://example.com/reports/report_123.pdf",
            created_at=datetime.utcnow()
        )
        
        assert response.file_path == "/reports/report_123.pdf"
        assert response.download_url is not None
    
    def test_risk_alert_request(self):
        """测试风险告警请求模型"""
        request = RiskAlertRequest(
            user_id=uuid4(),
            alert_type="sensitive_data",
            severity=RiskLevel.HIGH,
            title="敏感信息告警",
            description="检测到敏感信息",
            source="compliance_scanner"
        )
        
        assert request.alert_type == "sensitive_data"
        assert request.severity == RiskLevel.HIGH
    
    def test_risk_alert_response(self):
        """测试风险告警响应模型"""
        response = RiskAlertResponse(
            alert_id=uuid4(),
            is_resolved=False,
            created_at=datetime.utcnow()
        )
        
        assert response.is_resolved is False


class TestValidationFunctions:
    """测试验证函数"""
    
    def test_validate_risk_score_valid(self):
        """测试有效的风险评分"""
        assert validate_risk_score(50) == 50
        assert validate_risk_score(0) == 0
        assert validate_risk_score(100) == 100
    
    def test_validate_risk_score_invalid(self):
        """测试无效的风险评分"""
        with pytest.raises(ValueError):
            validate_risk_score(-1)
        
        with pytest.raises(ValueError):
            validate_risk_score(101)
    
    def test_validate_confidence_score_valid(self):
        """测试有效的置信度分数"""
        assert validate_confidence_score(0.5) == 0.5
        assert validate_confidence_score(0.0) == 0.0
        assert validate_confidence_score(1.0) == 1.0
    
    def test_validate_confidence_score_invalid(self):
        """测试无效的置信度分数"""
        with pytest.raises(ValueError):
            validate_confidence_score(-0.1)
        
        with pytest.raises(ValueError):
            validate_confidence_score(1.1)


class TestModelConversion:
    """测试模型转换函数"""
    
    def test_compliance_rule_db_to_pydantic(self):
        """测试合规规则数据库模型转换为Pydantic模型"""
        from app.models.compliance import ComplianceRuleDB
        
        db_rule = ComplianceRuleDB(
            id=uuid4(),
            rule_name="测试规则",
            rule_type="PII",
            field_pattern=r"^\d+$",
            risk_level="high",
            description="测试规则描述",
            industry_type="general",
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        pydantic_rule = compliance_rule_db_to_pydantic(db_rule)
        assert pydantic_rule.rule_name == "测试规则"
        assert pydantic_rule.rule_type == "PII"
        assert pydantic_rule.risk_level == RiskLevel.HIGH
        assert pydantic_rule.industry_type == IndustryType.GENERAL
    
    def test_compliance_analysis_db_to_pydantic(self):
        """测试合规分析数据库模型转换为Pydantic模型"""
        from app.models.compliance import ComplianceAnalysisDB
        
        db_analysis = ComplianceAnalysisDB(
            id=uuid4(),
            document_id=uuid4(),
            user_id=uuid4(),
            analysis_type="comprehensive",
            industry_type="healthcare",
            risk_score=75,
            risk_level="high",
            compliance_status="partial_compliant",
            violations=[{"type": "敏感信息", "severity": "high"}],
            recommendations=[{"action": "脱敏处理", "priority": "high"}],
            sensitive_data=[{"type": "身份证号", "count": 2}],
            analysis_summary="发现敏感信息需要处理",
            custom_rules=None,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        pydantic_analysis = compliance_analysis_db_to_pydantic(db_analysis)
        assert pydantic_analysis.risk_score == 75
        assert pydantic_analysis.risk_level == RiskLevel.HIGH
        assert pydantic_analysis.compliance_status == ComplianceStatus.PARTIAL_COMPLIANT


class TestEnumValues:
    """测试枚举值"""
    
    def test_risk_level_enum(self):
        """测试风险等级枚举"""
        assert RiskLevel.LOW == "low"
        assert RiskLevel.MEDIUM == "medium"
        assert RiskLevel.HIGH == "high"
        assert RiskLevel.CRITICAL == "critical"
    
    def test_compliance_status_enum(self):
        """测试合规状态枚举"""
        assert ComplianceStatus.COMPLIANT == "compliant"
        assert ComplianceStatus.NON_COMPLIANT == "non_compliant"
        assert ComplianceStatus.PARTIAL_COMPLIANT == "partial_compliant"
        assert ComplianceStatus.PENDING == "pending"
    
    def test_analysis_type_enum(self):
        """测试分析类型枚举"""
        assert AnalysisType.COMPREHENSIVE == "comprehensive"
        assert AnalysisType.SENSITIVE_DATA == "sensitive_data"
        assert AnalysisType.RISK_ASSESSMENT == "risk_assessment"
        assert AnalysisType.INDUSTRY_SPECIFIC == "industry_specific"
    
    def test_industry_type_enum(self):
        """测试行业类型枚举"""
        assert IndustryType.HEALTHCARE == "healthcare"
        assert IndustryType.FINANCIAL == "financial"
        assert IndustryType.GENERAL == "general"
        assert IndustryType.EDUCATION == "education"
        assert IndustryType.GOVERNMENT == "government"
    
    def test_sensitive_data_type_enum(self):
        """测试敏感数据类型枚举"""
        assert SensitiveDataType.PERSONAL_ID == "personal_id"
        assert SensitiveDataType.PHONE_NUMBER == "phone_number"
        assert SensitiveDataType.EMAIL == "email"
        assert SensitiveDataType.BANK_ACCOUNT == "bank_account"
        assert SensitiveDataType.CREDIT_CARD == "credit_card"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
