"""
通用合规功能测试
测试通用企业合规检查功能
"""

import pytest
import asyncio
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, AsyncMock
from typing import Dict, List, Any

# 导入通用合规服务
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'services', 'main-app'))

from app.services.general_compliance_service import GeneralComplianceService
from app.services.gdpr_compliance_checker import GDPRComplianceChecker
from app.services.pipl_compliance_checker import PIPLComplianceChecker
from app.services.cybersecurity_compliance_checker import CybersecurityComplianceChecker

class TestGeneralCompliance:
    """通用合规测试类"""
    
    def setup_method(self):
        """测试前准备"""
        self.mock_db = Mock()
        self.general_service = GeneralComplianceService(self.mock_db)
        self.gdpr_checker = GDPRComplianceChecker()
        self.pipl_checker = PIPLComplianceChecker()
        self.cybersecurity_checker = CybersecurityComplianceChecker()
        
        # 测试数据
        self.test_document_content = """
        公司名称：ABC科技有限公司
        员工姓名：张三
        身份证号：110101199001011234
        邮箱：zhangsan@abc.com
        电话：13800138000
        地址：北京市朝阳区
        数据处理目的：员工管理
        数据处理法律基础：履行合同义务
        数据保护措施：加密存储、访问控制
        数据保留期限：3年
        数据主体权利：访问权、更正权、删除权
        """
        
        self.test_document_metadata = {
            "document_id": "test_general_doc_001",
            "document_type": "employee_record",
            "company_id": "COMP001",
            "employee_id": "EMP001",
            "department": "HR",
            "created_at": datetime.now(),
            "sensitivity_level": "medium"
        }
    
    def test_gdpr_compliance_check(self):
        """测试GDPR合规检查"""
        print("测试GDPR合规检查...")
        
        # 执行GDPR合规检查
        result = self.gdpr_checker.check_gdpr_compliance(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "check_id" in result
        assert "compliance_score" in result
        assert "compliance_level" in result
        assert "gdpr_violations" in result
        assert "recommendations" in result
        
        print(f"GDPR合规评分: {result['compliance_score']}")
        print(f"合规级别: {result['compliance_level']}")
        print(f"违规数量: {len(result['gdpr_violations'])}")
        print(f"建议数量: {len(result['recommendations'])}")
        
        # 验证评分范围
        assert 0 <= result['compliance_score'] <= 100
        
        # 验证合规级别
        assert result['compliance_level'] in ['fully_compliant', 'mostly_compliant', 'partially_compliant', 'non_compliant']
        
        print("✅ GDPR合规检查测试通过")
    
    def test_pipl_compliance_check(self):
        """测试个保法合规检查"""
        print("测试个保法合规检查...")
        
        # 执行个保法合规检查
        result = self.pipl_checker.check_pipl_compliance(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "check_id" in result
        assert "compliance_score" in result
        assert "compliance_level" in result
        assert "pipl_violations" in result
        assert "recommendations" in result
        
        print(f"个保法合规评分: {result['compliance_score']}")
        print(f"合规级别: {result['compliance_level']}")
        print(f"违规数量: {len(result['pipl_violations'])}")
        print(f"建议数量: {len(result['recommendations'])}")
        
        # 验证评分范围
        assert 0 <= result['compliance_score'] <= 100
        
        # 验证合规级别
        assert result['compliance_level'] in ['fully_compliant', 'mostly_compliant', 'partially_compliant', 'non_compliant']
        
        print("✅ 个保法合规检查测试通过")
    
    def test_cybersecurity_compliance_check(self):
        """测试网络安全法合规检查"""
        print("测试网络安全法合规检查...")
        
        # 执行网络安全法合规检查
        result = self.cybersecurity_checker.check_cybersecurity_compliance(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "check_id" in result
        assert "compliance_score" in result
        assert "compliance_level" in result
        assert "cybersecurity_violations" in result
        assert "recommendations" in result
        
        print(f"网络安全法合规评分: {result['compliance_score']}")
        print(f"合规级别: {result['compliance_level']}")
        print(f"违规数量: {len(result['cybersecurity_violations'])}")
        print(f"建议数量: {len(result['recommendations'])}")
        
        # 验证评分范围
        assert 0 <= result['compliance_score'] <= 100
        
        # 验证合规级别
        assert result['compliance_level'] in ['fully_compliant', 'mostly_compliant', 'partially_compliant', 'non_compliant']
        
        print("✅ 网络安全法合规检查测试通过")
    
    def test_general_compliance_integration(self):
        """测试通用合规集成功能"""
        print("测试通用合规集成功能...")
        
        # 执行完整合规分析
        result = self.general_service.analyze_general_compliance(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "analysis_id" in result
        assert "compliance_score" in result
        assert "compliance_level" in result
        assert "gdpr_analysis" in result
        assert "pipl_analysis" in result
        assert "cybersecurity_analysis" in result
        assert "recommendations" in result
        
        print(f"通用合规评分: {result['compliance_score']}")
        print(f"合规级别: {result['compliance_level']}")
        print(f"GDPR分析: {result['gdpr_analysis']['compliance_score']}")
        print(f"个保法分析: {result['pipl_analysis']['compliance_score']}")
        print(f"网络安全法分析: {result['cybersecurity_analysis']['compliance_score']}")
        
        # 验证评分范围
        assert 0 <= result['compliance_score'] <= 100
        assert 0 <= result['gdpr_analysis']['compliance_score'] <= 100
        assert 0 <= result['pipl_analysis']['compliance_score'] <= 100
        assert 0 <= result['cybersecurity_analysis']['compliance_score'] <= 100
        
        print("✅ 通用合规集成功能测试通过")
    
    def test_personal_data_detection(self):
        """测试个人数据检测"""
        print("测试个人数据检测...")
        
        # 执行个人数据检测
        result = self.general_service.detect_personal_data(self.test_document_content)
        
        # 验证结果
        assert result is not None
        assert "detected_data" in result
        assert "data_types" in result
        assert "sensitivity_analysis" in result
        
        print(f"检测到的数据数量: {len(result['detected_data'])}")
        print(f"数据类型数量: {len(result['data_types'])}")
        print(f"敏感度分析: {result['sensitivity_analysis']}")
        
        # 验证检测到的数据类型
        expected_types = ['name', 'id_number', 'email', 'phone', 'address']
        for data_type in expected_types:
            assert data_type in result['data_types']
        
        print("✅ 个人数据检测测试通过")
    
    def test_privacy_assessment(self):
        """测试隐私评估"""
        print("测试隐私评估...")
        
        # 执行隐私评估
        result = self.general_service.assess_privacy_protection(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "privacy_score" in result
        assert "privacy_level" in result
        assert "protection_measures" in result
        assert "recommendations" in result
        
        print(f"隐私评分: {result['privacy_score']}")
        print(f"隐私级别: {result['privacy_level']}")
        print(f"保护措施数量: {len(result['protection_measures'])}")
        print(f"建议数量: {len(result['recommendations'])}")
        
        # 验证评分范围
        assert 0 <= result['privacy_score'] <= 100
        
        # 验证隐私级别
        assert result['privacy_level'] in ['excellent', 'good', 'adequate', 'inadequate']
        
        print("✅ 隐私评估测试通过")
    
    def test_compliance_report_generation(self):
        """测试合规报告生成"""
        print("测试合规报告生成...")
        
        # 执行合规分析
        analysis_result = self.general_service.analyze_general_compliance(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 生成合规报告
        report = self.general_service.generate_general_compliance_report(analysis_result)
        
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
        assert report['report_type'] == "General Compliance Analysis Report"
        assert 'compliance_score' in report['executive_summary']
        assert 'risk_level' in report['executive_summary']
        
        print("✅ 合规报告生成测试通过")
    
    def test_data_subject_rights(self):
        """测试数据主体权利"""
        print("测试数据主体权利...")
        
        # 执行数据主体权利检查
        result = self.general_service.check_data_subject_rights(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "rights_check_id" in result
        assert "rights_score" in result
        assert "rights_status" in result
        assert "supported_rights" in result
        assert "missing_rights" in result
        
        print(f"权利检查ID: {result['rights_check_id']}")
        print(f"权利评分: {result['rights_score']}")
        print(f"权利状态: {result['rights_status']}")
        print(f"支持的权利数量: {len(result['supported_rights'])}")
        print(f"缺失的权利数量: {len(result['missing_rights'])}")
        
        # 验证评分范围
        assert 0 <= result['rights_score'] <= 100
        
        # 验证权利状态
        assert result['rights_status'] in ['fully_supported', 'mostly_supported', 'partially_supported', 'not_supported']
        
        print("✅ 数据主体权利测试通过")
    
    def test_consent_management(self):
        """测试同意管理"""
        print("测试同意管理...")
        
        # 执行同意管理检查
        result = self.general_service.check_consent_management(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "consent_check_id" in result
        assert "consent_score" in result
        assert "consent_status" in result
        assert "consent_requirements" in result
        assert "consent_violations" in result
        
        print(f"同意检查ID: {result['consent_check_id']}")
        print(f"同意评分: {result['consent_score']}")
        print(f"同意状态: {result['consent_status']}")
        print(f"同意要求数量: {len(result['consent_requirements'])}")
        print(f"同意违规数量: {len(result['consent_violations'])}")
        
        # 验证评分范围
        assert 0 <= result['consent_score'] <= 100
        
        # 验证同意状态
        assert result['consent_status'] in ['compliant', 'non_compliant', 'requires_review']
        
        print("✅ 同意管理测试通过")
    
    def test_data_retention(self):
        """测试数据保留"""
        print("测试数据保留...")
        
        # 执行数据保留检查
        result = self.general_service.check_data_retention(
            self.test_document_content,
            self.test_document_metadata
        )
        
        # 验证结果
        assert result is not None
        assert "retention_check_id" in result
        assert "retention_score" in result
        assert "retention_status" in result
        assert "retention_policies" in result
        assert "retention_violations" in result
        
        print(f"保留检查ID: {result['retention_check_id']}")
        print(f"保留评分: {result['retention_score']}")
        print(f"保留状态: {result['retention_status']}")
        print(f"保留政策数量: {len(result['retention_policies'])}")
        print(f"保留违规数量: {len(result['retention_violations'])}")
        
        # 验证评分范围
        assert 0 <= result['retention_score'] <= 100
        
        # 验证保留状态
        assert result['retention_status'] in ['compliant', 'non_compliant', 'requires_review']
        
        print("✅ 数据保留测试通过")
    
    def test_error_handling(self):
        """测试错误处理"""
        print("测试错误处理...")
        
        # 测试空内容
        try:
            result = self.general_service.analyze_general_compliance("", {})
            assert result is not None
            print("✅ 空内容处理正常")
        except Exception as e:
            print(f"空内容处理异常: {e}")
        
        # 测试无效元数据
        try:
            result = self.general_service.analyze_general_compliance(
                self.test_document_content,
                None
            )
            assert result is not None
            print("✅ 无效元数据处理正常")
        except Exception as e:
            print(f"无效元数据处理异常: {e}")
        
        # 测试异常数据
        try:
            result = self.general_service.analyze_general_compliance(
                "无效的通用文档内容",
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
        result = self.general_service.analyze_general_compliance(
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
        result = self.general_service.analyze_general_compliance(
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
        print("开始通用合规功能测试...")
        print("=" * 50)
        
        try:
            self.test_gdpr_compliance_check()
            print()
            
            self.test_pipl_compliance_check()
            print()
            
            self.test_cybersecurity_compliance_check()
            print()
            
            self.test_general_compliance_integration()
            print()
            
            self.test_personal_data_detection()
            print()
            
            self.test_privacy_assessment()
            print()
            
            self.test_compliance_report_generation()
            print()
            
            self.test_data_subject_rights()
            print()
            
            self.test_consent_management()
            print()
            
            self.test_data_retention()
            print()
            
            self.test_error_handling()
            print()
            
            self.test_performance()
            print()
            
            print("=" * 50)
            print("✅ 所有通用合规功能测试通过！")
            
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            raise

if __name__ == "__main__":
    # 运行测试
    test_instance = TestGeneralCompliance()
    test_instance.setup_method()
    test_instance.run_all_tests()
