"""
数据合规审计系统服务层测试
测试合规分析、风险评估、敏感信息检测等服务功能
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from uuid import uuid4, UUID
import asyncio

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'services', 'main-app'))

from app.services.compliance_service import (
    ComplianceAnalysisService,
    ComplianceRuleService,
    RiskAlertService,
    compliance_analysis_service,
    compliance_rule_service,
    risk_alert_service
)
from app.models.compliance import (
    ComplianceRuleCreate,
    ComplianceRuleUpdate,
    ComplianceAnalysisCreate,
    RiskAlertCreate,
    RiskLevel,
    ComplianceStatus,
    AnalysisType,
    IndustryType,
    SensitiveDataType
)


class TestComplianceAnalysisService:
    """测试合规分析服务"""
    
    @pytest.fixture
    def service(self):
        """创建服务实例"""
        return ComplianceAnalysisService()
    
    @pytest.fixture
    def mock_document_content(self):
        """模拟文档内容"""
        return """
        员工信息表
        姓名：张三
        身份证号：110101199001011234
        手机号：13812345678
        邮箱：zhangsan@example.com
        银行账号：6222021234567890123
        """
    
    @pytest.mark.asyncio
    async def test_analyze_document_comprehensive(self, service, mock_document_content):
        """测试综合合规分析"""
        document_id = uuid4()
        user_id = uuid4()
        
        # 模拟获取文档内容
        with patch.object(service, '_get_document_content', return_value=mock_document_content):
            analysis = await service.analyze_document(
                document_id=document_id,
                user_id=user_id,
                analysis_type=AnalysisType.COMPREHENSIVE,
                industry_type=IndustryType.GENERAL
            )
        
        # 验证分析结果
        assert analysis.document_id == document_id
        assert analysis.user_id == user_id
        assert analysis.analysis_type == AnalysisType.COMPREHENSIVE
        assert analysis.industry_type == IndustryType.GENERAL
        assert 0 <= analysis.risk_score <= 100
        assert analysis.risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL]
        assert analysis.compliance_status in [ComplianceStatus.COMPLIANT, ComplianceStatus.PARTIAL_COMPLIANT, ComplianceStatus.NON_COMPLIANT]
        assert analysis.sensitive_data is not None
        assert analysis.violations is not None
        assert analysis.recommendations is not None
        assert analysis.analysis_summary is not None
    
    @pytest.mark.asyncio
    async def test_analyze_document_healthcare(self, service, mock_document_content):
        """测试医疗行业合规分析"""
        document_id = uuid4()
        user_id = uuid4()
        
        # 模拟医疗文档内容
        healthcare_content = """
        患者信息
        患者姓名：李四
        病历号：H20250123001
        诊断结果：高血压
        治疗方案：药物治疗
        """
        
        with patch.object(service, '_get_document_content', return_value=healthcare_content):
            analysis = await service.analyze_document(
                document_id=document_id,
                user_id=user_id,
                analysis_type=AnalysisType.INDUSTRY_SPECIFIC,
                industry_type=IndustryType.HEALTHCARE
            )
        
        # 验证医疗行业特定分析
        assert analysis.industry_type == IndustryType.HEALTHCARE
        assert analysis.analysis_type == AnalysisType.INDUSTRY_SPECIFIC
    
    @pytest.mark.asyncio
    async def test_analyze_document_financial(self, service):
        """测试金融行业合规分析"""
        document_id = uuid4()
        user_id = uuid4()
        
        # 模拟金融文档内容
        financial_content = """
        客户信息
        客户姓名：王五
        信用卡号：4532 1234 5678 9012
        账户余额：50000.00
        交易记录：2025-01-23 消费 1000.00
        """
        
        with patch.object(service, '_get_document_content', return_value=financial_content):
            analysis = await service.analyze_document(
                document_id=document_id,
                user_id=user_id,
                analysis_type=AnalysisType.INDUSTRY_SPECIFIC,
                industry_type=IndustryType.FINANCIAL
            )
        
        # 验证金融行业特定分析
        assert analysis.industry_type == IndustryType.FINANCIAL
        assert analysis.analysis_type == AnalysisType.INDUSTRY_SPECIFIC
    
    @pytest.mark.asyncio
    async def test_analyze_document_with_custom_rules(self, service, mock_document_content):
        """测试使用自定义规则的合规分析"""
        document_id = uuid4()
        user_id = uuid4()
        custom_rules = [
            {
                "rule_name": "自定义敏感词检查",
                "pattern": r"机密|秘密|内部",
                "severity": "high"
            }
        ]
        
        with patch.object(service, '_get_document_content', return_value=mock_document_content):
            analysis = await service.analyze_document(
                document_id=document_id,
                user_id=user_id,
                analysis_type=AnalysisType.COMPREHENSIVE,
                custom_rules=custom_rules
            )
        
        # 验证自定义规则应用
        assert analysis.custom_rules == custom_rules
    
    @pytest.mark.asyncio
    async def test_analyze_document_not_found(self, service):
        """测试文档不存在的情况"""
        document_id = uuid4()
        user_id = uuid4()
        
        with patch.object(service, '_get_document_content', return_value=None):
            with pytest.raises(ValueError, match="文档不存在或无法访问"):
                await service.analyze_document(
                    document_id=document_id,
                    user_id=user_id
                )
    
    def test_detect_sensitive_data(self, service):
        """测试敏感信息检测"""
        content = """
        个人信息：
        身份证号：110101199001011234
        手机号：13812345678
        邮箱：test@example.com
        银行卡：6222021234567890123
        """
        
        # 直接调用私有方法进行测试
        sensitive_data = asyncio.run(service._detect_sensitive_data(content))
        
        # 验证检测结果
        assert len(sensitive_data) > 0
        
        # 检查是否检测到身份证号
        id_detections = [d for d in sensitive_data if d["type"] == SensitiveDataType.PERSONAL_ID.value]
        assert len(id_detections) > 0
        
        # 检查是否检测到手机号
        phone_detections = [d for d in sensitive_data if d["type"] == SensitiveDataType.PHONE_NUMBER.value]
        assert len(phone_detections) > 0
        
        # 检查是否检测到邮箱
        email_detections = [d for d in sensitive_data if d["type"] == SensitiveDataType.EMAIL.value]
        assert len(email_detections) > 0
    
    def test_calculate_confidence(self, service):
        """测试置信度计算"""
        # 测试身份证号置信度
        confidence = service._calculate_confidence("110101199001011234", SensitiveDataType.PERSONAL_ID)
        assert 0.0 <= confidence <= 1.0
        assert confidence > 0.8  # 18位身份证号应该有高置信度
        
        # 测试手机号置信度
        confidence = service._calculate_confidence("13812345678", SensitiveDataType.PHONE_NUMBER)
        assert 0.0 <= confidence <= 1.0
        assert confidence > 0.8  # 11位手机号应该有高置信度
        
        # 测试邮箱置信度
        confidence = service._calculate_confidence("test@example.com", SensitiveDataType.EMAIL)
        assert 0.0 <= confidence <= 1.0
        assert confidence > 0.8  # 有效邮箱应该有高置信度
    
    def test_determine_data_risk_level(self, service):
        """测试数据风险等级确定"""
        # 测试身份证号风险等级
        risk_level = service._determine_data_risk_level(SensitiveDataType.PERSONAL_ID, 0.9)
        assert risk_level in [RiskLevel.HIGH, RiskLevel.MEDIUM]
        
        # 测试手机号风险等级
        risk_level = service._determine_data_risk_level(SensitiveDataType.PHONE_NUMBER, 0.9)
        assert risk_level in [RiskLevel.MEDIUM, RiskLevel.LOW]
        
        # 测试邮箱风险等级
        risk_level = service._determine_data_risk_level(SensitiveDataType.EMAIL, 0.9)
        assert risk_level in [RiskLevel.MEDIUM, RiskLevel.LOW]
    
    def test_extract_context(self, service):
        """测试上下文提取"""
        content = "这是一个测试文档，包含身份证号：110101199001011234，请妥善保管。"
        start = content.find("110101199001011234")
        end = start + len("110101199001011234")
        
        context = service._extract_context(content, start, end, 20)
        assert "身份证号" in context
        assert "110101199001011234" in context
    
    @pytest.mark.asyncio
    async def test_apply_compliance_rules_healthcare(self, service):
        """测试医疗行业合规规则应用"""
        content = "患者姓名：张三，病历号：H001，诊断：高血压"
        
        violations, recommendations = await service._apply_compliance_rules(
            content, IndustryType.HEALTHCARE, None
        )
        
        # 验证医疗行业特定违规检测
        assert len(violations) > 0
        assert any("患者" in v.get("description", "") for v in violations)
        
        # 验证修复建议
        assert len(recommendations) > 0
        assert any("HIPAA" in r.get("description", "") for r in recommendations)
    
    @pytest.mark.asyncio
    async def test_apply_compliance_rules_financial(self, service):
        """测试金融行业合规规则应用"""
        content = "客户信息：信用卡号 4532 1234 5678 9012，账户余额 50000"
        
        violations, recommendations = await service._apply_compliance_rules(
            content, IndustryType.FINANCIAL, None
        )
        
        # 验证金融行业特定违规检测
        assert len(violations) > 0
        assert any("信用卡" in v.get("description", "") for v in violations)
        
        # 验证修复建议
        assert len(recommendations) > 0
        assert any("PCI DSS" in r.get("description", "") for r in recommendations)
    
    @pytest.mark.asyncio
    async def test_apply_compliance_rules_custom(self, service):
        """测试自定义规则应用"""
        content = "这是机密信息，包含内部数据"
        custom_rules = [
            {
                "rule_name": "机密信息检查",
                "pattern": r"机密|内部",
                "severity": "high"
            }
        ]
        
        violations, recommendations = await service._apply_compliance_rules(
            content, None, custom_rules
        )
        
        # 验证自定义规则违规检测
        assert len(violations) > 0
        assert any("机密信息检查" in v.get("description", "") for v in violations)
        
        # 验证修复建议
        assert len(recommendations) > 0
        assert any("自定义规则处理" in r.get("action", "") for r in recommendations)
    
    def test_calculate_risk_score(self, service):
        """测试风险评分计算"""
        sensitive_data = [
            {"risk_level": "high", "confidence": 0.9},
            {"risk_level": "medium", "confidence": 0.8},
            {"risk_level": "low", "confidence": 0.7}
        ]
        
        violations = [
            {"severity": "high"},
            {"severity": "medium"},
            {"severity": "low"}
        ]
        
        risk_score = asyncio.run(service._calculate_risk_score(sensitive_data, violations))
        
        # 验证风险评分
        assert 0 <= risk_score <= 100
        assert risk_score > 0  # 有敏感数据和违规项应该有风险评分
    
    def test_determine_risk_level(self, service):
        """测试风险等级确定"""
        assert service._determine_risk_level(90) == RiskLevel.CRITICAL
        assert service._determine_risk_level(70) == RiskLevel.HIGH
        assert service._determine_risk_level(50) == RiskLevel.MEDIUM
        assert service._determine_risk_level(20) == RiskLevel.LOW
    
    def test_determine_compliance_status(self, service):
        """测试合规状态确定"""
        # 无违规项
        status = service._determine_compliance_status([], RiskLevel.LOW)
        assert status == ComplianceStatus.COMPLIANT
        
        # 高风险
        status = service._determine_compliance_status([{"severity": "high"}], RiskLevel.HIGH)
        assert status == ComplianceStatus.NON_COMPLIANT
        
        # 中等风险
        status = service._determine_compliance_status([{"severity": "medium"}], RiskLevel.MEDIUM)
        assert status == ComplianceStatus.PARTIAL_COMPLIANT
    
    @pytest.mark.asyncio
    async def test_generate_analysis_summary(self, service):
        """测试分析摘要生成"""
        sensitive_data = [
            {"type": "personal_id", "confidence": 0.9},
            {"type": "phone_number", "confidence": 0.8}
        ]
        
        violations = [
            {"severity": "high", "type": "sensitive_data"},
            {"severity": "medium", "type": "privacy"}
        ]
        
        recommendations = [
            {"priority": "high", "action": "数据脱敏"},
            {"priority": "medium", "action": "访问控制"}
        ]
        
        summary = await service._generate_analysis_summary(
            sensitive_data, violations, recommendations, RiskLevel.HIGH
        )
        
        # 验证摘要内容
        assert "敏感信息" in summary
        assert "违规项" in summary
        assert "风险等级" in summary
        assert "修复建议" in summary
    
    @pytest.mark.asyncio
    async def test_get_analysis_by_id(self, service):
        """测试根据ID获取分析结果"""
        analysis_id = uuid4()
        result = await service.get_analysis_by_id(analysis_id)
        
        # 目前返回None，因为数据库集成未完成
        assert result is None
    
    @pytest.mark.asyncio
    async def test_get_user_analyses(self, service):
        """测试获取用户分析历史"""
        user_id = uuid4()
        analyses = await service.get_user_analyses(user_id)
        
        # 目前返回空列表，因为数据库集成未完成
        assert isinstance(analyses, list)
        assert len(analyses) == 0
    
    @pytest.mark.asyncio
    async def test_get_compliance_statistics(self, service):
        """测试获取合规统计信息"""
        user_id = uuid4()
        stats = await service.get_compliance_statistics(user_id)
        
        # 验证统计信息
        assert stats.total_analyses > 0
        assert stats.compliant_analyses >= 0
        assert stats.non_compliant_analyses >= 0
        assert stats.high_risk_analyses >= 0
        assert 0 <= stats.average_risk_score <= 100
        assert isinstance(stats.risk_distribution, dict)
        assert isinstance(stats.industry_distribution, dict)
        assert isinstance(stats.violation_types, dict)


class TestComplianceRuleService:
    """测试合规规则服务"""
    
    @pytest.fixture
    def service(self):
        """创建服务实例"""
        return ComplianceRuleService()
    
    @pytest.mark.asyncio
    async def test_create_rule(self, service):
        """测试创建合规规则"""
        rule_data = ComplianceRuleCreate(
            rule_name="测试规则",
            rule_type="PII",
            field_pattern=r"^\d+$",
            risk_level=RiskLevel.MEDIUM,
            description="测试规则描述",
            industry_type=IndustryType.GENERAL,
            is_active=True
        )
        
        rule = await service.create_rule(rule_data)
        
        # 验证规则创建
        assert rule.rule_name == "测试规则"
        assert rule.rule_type == "PII"
        assert rule.risk_level == RiskLevel.MEDIUM
        assert rule.industry_type == IndustryType.GENERAL
        assert rule.is_active is True
    
    @pytest.mark.asyncio
    async def test_get_rules_all(self, service):
        """测试获取所有规则"""
        rules = await service.get_rules()
        
        # 验证规则列表
        assert isinstance(rules, list)
        assert len(rules) > 0  # 应该有默认规则
    
    @pytest.mark.asyncio
    async def test_get_rules_by_industry(self, service):
        """测试按行业获取规则"""
        general_rules = await service.get_rules(industry_type=IndustryType.GENERAL)
        healthcare_rules = await service.get_rules(industry_type=IndustryType.HEALTHCARE)
        
        # 验证行业规则过滤
        assert len(general_rules) > 0
        assert all(rule.industry_type == IndustryType.GENERAL for rule in general_rules)
        assert len(healthcare_rules) == 0  # 默认规则中没有医疗行业规则
    
    @pytest.mark.asyncio
    async def test_get_rules_by_status(self, service):
        """测试按状态获取规则"""
        active_rules = await service.get_rules(is_active=True)
        inactive_rules = await service.get_rules(is_active=False)
        
        # 验证状态过滤
        assert len(active_rules) > 0
        assert all(rule.is_active for rule in active_rules)
        assert len(inactive_rules) == 0  # 默认规则都是激活的
    
    @pytest.mark.asyncio
    async def test_update_rule(self, service):
        """测试更新合规规则"""
        # 获取第一个规则
        rules = await service.get_rules()
        first_rule = rules[0]
        rule_id = first_rule.id
        
        # 更新规则
        update_data = ComplianceRuleUpdate(
            rule_name="更新后的规则名称",
            is_active=False
        )
        
        updated_rule = await service.update_rule(rule_id, update_data)
        
        # 验证规则更新
        assert updated_rule is not None
        assert updated_rule.rule_name == "更新后的规则名称"
        assert updated_rule.is_active is False
    
    @pytest.mark.asyncio
    async def test_update_rule_not_found(self, service):
        """测试更新不存在的规则"""
        non_existent_id = uuid4()
        update_data = ComplianceRuleUpdate(rule_name="不存在的规则")
        
        result = await service.update_rule(non_existent_id, update_data)
        
        # 验证返回None
        assert result is None
    
    @pytest.mark.asyncio
    async def test_delete_rule(self, service):
        """测试删除合规规则"""
        # 获取第一个规则
        rules = await service.get_rules()
        first_rule = rules[0]
        rule_id = first_rule.id
        
        # 删除规则
        result = await service.delete_rule(rule_id)
        
        # 验证删除结果
        assert result is True
        
        # 验证规则已被删除
        updated_rules = await service.get_rules()
        assert len(updated_rules) == len(rules) - 1
        assert not any(rule.id == rule_id for rule in updated_rules)
    
    @pytest.mark.asyncio
    async def test_delete_rule_not_found(self, service):
        """测试删除不存在的规则"""
        non_existent_id = uuid4()
        result = await service.delete_rule(non_existent_id)
        
        # 验证返回False
        assert result is False


class TestRiskAlertService:
    """测试风险告警服务"""
    
    @pytest.fixture
    def service(self):
        """创建服务实例"""
        return RiskAlertService()
    
    @pytest.mark.asyncio
    async def test_create_alert(self, service):
        """测试创建风险告警"""
        alert_data = RiskAlertCreate(
            user_id=uuid4(),
            alert_type="sensitive_data_detected",
            severity=RiskLevel.HIGH,
            title="发现敏感信息",
            description="在文档中检测到未脱敏的身份证号",
            source="compliance_analysis"
        )
        
        alert = await service.create_alert(alert_data)
        
        # 验证告警创建
        assert alert.alert_type == "sensitive_data_detected"
        assert alert.severity == RiskLevel.HIGH
        assert alert.title == "发现敏感信息"
        assert alert.is_resolved is False
    
    @pytest.mark.asyncio
    async def test_get_user_alerts(self, service):
        """测试获取用户告警"""
        user_id = uuid4()
        
        # 创建几个告警
        alert1_data = RiskAlertCreate(
            user_id=user_id,
            alert_type="sensitive_data",
            severity=RiskLevel.HIGH,
            title="告警1",
            description="描述1"
        )
        alert2_data = RiskAlertCreate(
            user_id=user_id,
            alert_type="compliance_violation",
            severity=RiskLevel.MEDIUM,
            title="告警2",
            description="描述2"
        )
        
        await service.create_alert(alert1_data)
        await service.create_alert(alert2_data)
        
        # 获取用户告警
        alerts = await service.get_user_alerts(user_id)
        
        # 验证告警列表
        assert len(alerts) == 2
        assert all(alert.user_id == user_id for alert in alerts)
    
    @pytest.mark.asyncio
    async def test_get_user_alerts_filtered(self, service):
        """测试获取过滤后的用户告警"""
        user_id = uuid4()
        
        # 创建已解决和未解决的告警
        alert1_data = RiskAlertCreate(
            user_id=user_id,
            alert_type="sensitive_data",
            severity=RiskLevel.HIGH,
            title="未解决告警",
            description="描述1"
        )
        
        alert1 = await service.create_alert(alert1_data)
        
        # 解决第一个告警
        await service.resolve_alert(alert1.id, "已处理")
        
        # 创建第二个未解决告警
        alert2_data = RiskAlertCreate(
            user_id=user_id,
            alert_type="compliance_violation",
            severity=RiskLevel.MEDIUM,
            title="未解决告警2",
            description="描述2"
        )
        await service.create_alert(alert2_data)
        
        # 获取未解决告警
        unresolved_alerts = await service.get_user_alerts(user_id, is_resolved=False)
        assert len(unresolved_alerts) == 1
        assert unresolved_alerts[0].title == "未解决告警2"
        
        # 获取已解决告警
        resolved_alerts = await service.get_user_alerts(user_id, is_resolved=True)
        assert len(resolved_alerts) == 1
        assert resolved_alerts[0].title == "未解决告警"
    
    @pytest.mark.asyncio
    async def test_resolve_alert(self, service):
        """测试解决告警"""
        # 创建告警
        alert_data = RiskAlertCreate(
            user_id=uuid4(),
            alert_type="sensitive_data",
            severity=RiskLevel.HIGH,
            title="测试告警",
            description="测试描述"
        )
        
        alert = await service.create_alert(alert_data)
        
        # 解决告警
        resolution_notes = "已处理敏感信息脱敏"
        resolved_alert = await service.resolve_alert(alert.id, resolution_notes)
        
        # 验证告警解决
        assert resolved_alert is not None
        assert resolved_alert.is_resolved is True
        assert resolved_alert.resolution_notes == resolution_notes
    
    @pytest.mark.asyncio
    async def test_resolve_alert_not_found(self, service):
        """测试解决不存在的告警"""
        non_existent_id = uuid4()
        result = await service.resolve_alert(non_existent_id, "解决说明")
        
        # 验证返回None
        assert result is None


class TestServiceInstances:
    """测试服务实例"""
    
    def test_compliance_analysis_service_instance(self):
        """测试合规分析服务实例"""
        assert compliance_analysis_service is not None
        assert isinstance(compliance_analysis_service, ComplianceAnalysisService)
    
    def test_compliance_rule_service_instance(self):
        """测试合规规则服务实例"""
        assert compliance_rule_service is not None
        assert isinstance(compliance_rule_service, ComplianceRuleService)
    
    def test_risk_alert_service_instance(self):
        """测试风险告警服务实例"""
        assert risk_alert_service is not None
        assert isinstance(risk_alert_service, RiskAlertService)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
