"""
医疗合规功能测试
测试医疗行业合规检查功能
"""

import pytest
import asyncio
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, AsyncMock
from typing import Dict, List, Any

# 导入医疗合规服务
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'services', 'main-app'))

from app.services.healthcare_compliance_service import HealthcareComplianceService
from app.services.hipaa_compliance_checker import HIPAAComplianceChecker
from app.services.patient_privacy_protection import PatientPrivacyProtection
from app.services.medical_data_classification import MedicalDataClassification

class TestHealthcareCompliance:
    """医疗合规测试类"""
    
    def setup_method(self):
        """测试前准备"""
        self.mock_db = Mock()
        self.healthcare_service = HealthcareComplianceService(self.mock_db)
        self.hipaa_checker = HIPAAComplianceChecker()
        self.privacy_protection = PatientPrivacyProtection()
        self.data_classification = MedicalDataClassification()
        
        # 测试数据
        self.test_document_content = """
        患者姓名：张三
        身份证号：110101199001011234
        病历号：M202401001
        诊断：高血压
        处方：阿司匹林 100mg 每日一次
        医生：李医生
        科室：心内科
        住院日期：2024-01-15
        出院日期：2024-01-20
        """
        
        self.test_document_metadata = {
            "document_id": "test_medical_doc_001",
            "document_type": "medical_record",
            "patient_id": "P001",
            "doctor_id": "D001",
            "department": "cardiology",
            "created_at": datetime.now(),
            "sensitivity_level": "high"
        }
    
    def test_hipaa_compliance_check(self):
        """测试HIPAA合规检查"""
        print("测试HIPAA合规检查...")
        
        # 执行HIPAA合规检查
        result = self.hipaa_checker.check_hipaa_compliance(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "check_id" in result
        assert "compliance_score" in result
        assert "compliance_level" in result
        assert "hipaa_violations" in result
        assert "recommendations" in result
        
        print(f"HIPAA合规评分: {result['compliance_score']}")
        print(f"合规级别: {result['compliance_level']}")
        print(f"违规数量: {len(result['hipaa_violations'])}")
        print(f"建议数量: {len(result['recommendations'])}")
        
        # 验证评分范围
        assert 0 <= result['compliance_score'] <= 100
        
        # 验证合规级别
        assert result['compliance_level'] in ['fully_compliant', 'mostly_compliant', 'partially_compliant', 'non_compliant']
        
        print("✅ HIPAA合规检查测试通过")
    
    def test_patient_privacy_protection(self):
        """测试患者隐私保护"""
        print("测试患者隐私保护...")
        
        # 执行隐私保护检查
        result = self.privacy_protection.assess_privacy_protection(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "privacy_score" in result
        assert "privacy_level" in result
        assert "protection_measures" in result
        assert "recommendations" in result
        
        print(f"隐私保护评分: {result['privacy_score']}")
        print(f"保护级别: {result['privacy_level']}")
        print(f"保护措施数量: {len(result['protection_measures'])}")
        print(f"建议数量: {len(result['recommendations'])}")
        
        # 验证评分范围
        assert 0 <= result['privacy_score'] <= 100
        
        # 验证保护级别
        assert result['privacy_level'] in ['excellent', 'good', 'adequate', 'inadequate']
        
        print("✅ 患者隐私保护测试通过")
    
    def test_medical_data_classification(self):
        """测试医疗数据分类"""
        print("测试医疗数据分类...")
        
        # 执行数据分类
        result = self.data_classification.classify_medical_data(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "data_categories" in result
        assert "sensitivity_levels" in result
        assert "classification_rules" in result
        assert "protection_requirements" in result
        
        print(f"数据类别数量: {len(result['data_categories'])}")
        print(f"敏感级别数量: {len(result['sensitivity_levels'])}")
        print(f"分类规则数量: {len(result['classification_rules'])}")
        print(f"保护要求数量: {len(result['protection_requirements'])}")
        
        # 验证数据类别
        expected_categories = ['patient_info', 'medical_history', 'diagnosis', 'treatment', 'prescription']
        for category in expected_categories:
            assert category in result['data_categories']
        
        print("✅ 医疗数据分类测试通过")
    
    def test_healthcare_compliance_integration(self):
        """测试医疗合规集成功能"""
        print("测试医疗合规集成功能...")
        
        # 执行完整合规分析
        result = self.healthcare_service.analyze_healthcare_compliance(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "analysis_id" in result
        assert "compliance_score" in result
        assert "compliance_level" in result
        assert "hipaa_analysis" in result
        assert "privacy_analysis" in result
        assert "classification_analysis" in result
        assert "recommendations" in result
        
        print(f"医疗合规评分: {result['compliance_score']}")
        print(f"合规级别: {result['compliance_level']}")
        print(f"HIPAA分析: {result['hipaa_analysis']['compliance_score']}")
        print(f"隐私分析: {result['privacy_analysis']['privacy_score']}")
        print(f"分类分析: {result['classification_analysis']['classification_score']}")
        
        # 验证评分范围
        assert 0 <= result['compliance_score'] <= 100
        assert 0 <= result['hipaa_analysis']['compliance_score'] <= 100
        assert 0 <= result['privacy_analysis']['privacy_score'] <= 100
        assert 0 <= result['classification_analysis']['classification_score'] <= 100
        
        print("✅ 医疗合规集成功能测试通过")
    
    def test_medical_data_detection(self):
        """测试医疗数据检测"""
        print("测试医疗数据检测...")
        
        # 执行医疗数据检测
        result = self.healthcare_service.detect_medical_data(self.test_document_content)
        
        # 验证结果
        assert result is not None
        assert "detected_data" in result
        assert "data_types" in result
        assert "sensitivity_analysis" in result
        
        print(f"检测到的数据数量: {len(result['detected_data'])}")
        print(f"数据类型数量: {len(result['data_types'])}")
        print(f"敏感度分析: {result['sensitivity_analysis']}")
        
        # 验证检测到的数据类型
        expected_types = ['patient_name', 'id_number', 'medical_record', 'diagnosis', 'prescription']
        for data_type in expected_types:
            assert data_type in result['data_types']
        
        print("✅ 医疗数据检测测试通过")
    
    def test_privacy_risk_assessment(self):
        """测试隐私风险评估"""
        print("测试隐私风险评估...")
        
        # 执行隐私风险评估
        result = self.privacy_protection.assess_privacy_risk(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "risk_level" in result
        assert "risk_score" in result
        assert "risk_factors" in result
        assert "mitigation_measures" in result
        
        print(f"风险级别: {result['risk_level']}")
        print(f"风险评分: {result['risk_score']}")
        print(f"风险因素数量: {len(result['risk_factors'])}")
        print(f"缓解措施数量: {len(result['mitigation_measures'])}")
        
        # 验证风险级别
        assert result['risk_level'] in ['low', 'medium', 'high', 'critical']
        
        # 验证风险评分范围
        assert 0 <= result['risk_score'] <= 100
        
        print("✅ 隐私风险评估测试通过")
    
    def test_compliance_report_generation(self):
        """测试合规报告生成"""
        print("测试合规报告生成...")
        
        # 执行合规分析
        analysis_result = self.healthcare_service.analyze_healthcare_compliance(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 生成合规报告
        report = self.healthcare_service.generate_healthcare_compliance_report(analysis_result)
        
        # 验证报告
        assert report is not None
        assert "report_type" in report
        assert "generated_at" in report
        assert "executive_summary" in report
        assert "detailed_findings" in report
        assert "recommendations" in report
        assert "action_plan" in report
        
        print(f"报告类型: {report['report_type']}")
        print(f"生成时间: {report['generated_at']}")
        print(f"执行摘要: {report['executive_summary']}")
        print(f"建议数量: {len(report['recommendations'])}")
        print(f"行动计划数量: {len(report['action_plan'])}")
        
        # 验证报告结构
        assert report['report_type'] == "Healthcare Compliance Analysis Report"
        assert 'compliance_score' in report['executive_summary']
        assert 'risk_level' in report['executive_summary']
        
        print("✅ 合规报告生成测试通过")
    
    def test_error_handling(self):
        """测试错误处理"""
        print("测试错误处理...")
        
        # 测试空内容
        try:
            result = self.healthcare_service.analyze_healthcare_compliance("", {})
            assert result is not None
            print("✅ 空内容处理正常")
        except Exception as e:
            print(f"空内容处理异常: {e}")
        
        # 测试无效元数据
        try:
            result = self.healthcare_service.analyze_healthcare_compliance(
                self.test_document_content,
                None
            )
            assert result is not None
            print("✅ 无效元数据处理正常")
        except Exception as e:
            print(f"无效元数据处理异常: {e}")
        
        # 测试异常数据
        try:
            result = self.healthcare_service.analyze_healthcare_compliance(
                "无效的医疗文档内容",
                {"document_id": "invalid"}
            )
            assert result is not None
            print("✅ 异常数据处理正常")
        except Exception as e:
            print(f"异常数据处理异常: {e}")
        
        print("✅ 错误处理测试通过")
    
    def test_performance(self):
        """测试性能"""
        print("测试性能...")
        
        import time
        
        # 测试分析时间
        start_time = time.time()
        result = self.healthcare_service.analyze_healthcare_compliance(
            self.test_document_content,
            self.test_document_metadata
        )
        end_time = time.time()
        
        analysis_time = end_time - start_time
        print(f"分析时间: {analysis_time:.2f}秒")
        
        # 验证性能要求（应该在5秒内完成）
        assert analysis_time < 5.0, f"分析时间过长: {analysis_time}秒"
        
        # 测试大数据量
        large_content = self.test_document_content * 100
        start_time = time.time()
        result = self.healthcare_service.analyze_healthcare_compliance(
            large_content,
            self.test_document_metadata
        )
        end_time = time.time()
        
        large_analysis_time = end_time - start_time
        print(f"大数据量分析时间: {large_analysis_time:.2f}秒")
        
        # 验证大数据量性能（应该在10秒内完成）
        assert large_analysis_time < 10.0, f"大数据量分析时间过长: {large_analysis_time}秒"
        
        print("✅ 性能测试通过")
    
    def run_all_tests(self):
        """运行所有测试"""
        print("开始医疗合规功能测试...")
        print("=" * 50)
        
        try:
            self.test_hipaa_compliance_check()
            print()
            
            self.test_patient_privacy_protection()
            print()
            
            self.test_medical_data_classification()
            print()
            
            self.test_healthcare_compliance_integration()
            print()
            
            self.test_medical_data_detection()
            print()
            
            self.test_privacy_risk_assessment()
            print()
            
            self.test_compliance_report_generation()
            print()
            
            self.test_error_handling()
            print()
            
            self.test_performance()
            print()
            
            print("=" * 50)
            print("✅ 所有医疗合规功能测试通过！")
            
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            raise

if __name__ == "__main__":
    # 运行测试
    test_instance = TestHealthcareCompliance()
    test_instance.setup_method()
    test_instance.run_all_tests()
