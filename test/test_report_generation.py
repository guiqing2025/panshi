"""
报告生成功能测试
测试报告生成服务的各种功能，包括PDF、Excel、Word格式报告生成
"""

import pytest
import os
import tempfile
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 导入被测试的模块
import sys
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.report_service import ReportService
from app.models.compliance import ComplianceAnalysis, ComplianceRule, SensitiveDataDetection
from app.database import get_db
from app.main import app

class TestReportGeneration:
    """报告生成功能测试类"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.report_service = ReportService()
        
        # 创建测试数据库
        self.engine = create_engine("sqlite:///:memory:")
        self.SessionLocal = sessionmaker(autodb=self.engine)
        
        # 创建测试数据
        self.test_data = self._create_test_data()
    
    def _create_test_data(self):
        """创建测试数据"""
        return {
            "analysis_id": "test_analysis_001",
            "document_id": "test_doc_001",
            "compliance_rate": 85.5,
            "risk_score": 3.2,
            "violation_count": 5,
            "sensitive_data_found": [
                {
                    "type": "身份证号",
                    "count": 3,
                    "locations": ["第1页", "第3页", "第5页"]
                },
                {
                    "type": "手机号",
                    "count": 2,
                    "locations": ["第2页", "第4页"]
                }
            ],
            "violations": [
                {
                    "rule_id": "rule_001",
                    "rule_name": "个人信息保护",
                    "severity": "high",
                    "description": "发现未脱敏的个人身份证号",
                    "location": "第1页第3段"
                },
                {
                    "rule_id": "rule_002", 
                    "rule_name": "数据分类标记",
                    "severity": "medium",
                    "description": "缺少数据分类标记",
                    "location": "第2页第1段"
                }
            ],
            "recommendations": [
                "建议对个人身份证号进行脱敏处理",
                "建议添加数据分类标记",
                "建议建立数据保护制度"
            ],
            "analysis_time": datetime.now(),
            "analyst": "系统自动分析"
        }
    
    def test_pdf_report_generation(self):
        """测试PDF报告生成"""
        try:
            # 生成PDF报告
            pdf_path = self.report_service.generate_pdf_report(
                analysis_data=self.test_data,
                output_path=os.path.join(self.temp_dir, "test_report.pdf")
            )
            
            # 验证文件存在
            assert os.path.exists(pdf_path), "PDF文件未生成"
            assert pdf_path.endswith('.pdf'), "文件扩展名不正确"
            
            # 验证文件大小
            file_size = os.path.getsize(pdf_path)
            assert file_size > 0, "PDF文件为空"
            assert file_size > 1000, "PDF文件过小，可能内容不完整"
            
            print(f"✅ PDF报告生成成功: {pdf_path} (大小: {file_size} bytes)")
            
        except Exception as e:
            pytest.fail(f"PDF报告生成失败: {str(e)}")
    
    def test_excel_report_generation(self):
        """测试Excel报告生成"""
        try:
            # 生成Excel报告
            excel_path = self.report_service.generate_excel_report(
                analysis_data=self.test_data,
                output_path=os.path.join(self.temp_dir, "test_report.xlsx")
            )
            
            # 验证文件存在
            assert os.path.exists(excel_path), "Excel文件未生成"
            assert excel_path.endswith('.xlsx'), "文件扩展名不正确"
            
            # 验证文件大小
            file_size = os.path.getsize(excel_path)
            assert file_size > 0, "Excel文件为空"
            assert file_size > 5000, "Excel文件过小，可能内容不完整"
            
            print(f"✅ Excel报告生成成功: {excel_path} (大小: {file_size} bytes)")
            
        except Exception as e:
            pytest.fail(f"Excel报告生成失败: {str(e)}")
    
    def test_word_report_generation(self):
        """测试Word报告生成"""
        try:
            # 生成Word报告
            word_path = self.report_service.generate_word_report(
                analysis_data=self.test_data,
                output_path=os.path.join(self.temp_dir, "test_report.docx")
            )
            
            # 验证文件存在
            assert os.path.exists(word_path), "Word文件未生成"
            assert word_path.endswith('.docx'), "文件扩展名不正确"
            
            # 验证文件大小
            file_size = os.path.getsize(word_path)
            assert file_size > 0, "Word文件为空"
            assert file_size > 2000, "Word文件过小，可能内容不完整"
            
            print(f"✅ Word报告生成成功: {word_path} (大小: {file_size} bytes)")
            
        except Exception as e:
            pytest.fail(f"Word报告生成失败: {str(e)}")
    
    def test_report_content_validation(self):
        """测试报告内容验证"""
        try:
            # 生成所有格式的报告
            pdf_path = self.report_service.generate_pdf_report(
                analysis_data=self.test_data,
                output_path=os.path.join(self.temp_dir, "content_test.pdf")
            )
            
            excel_path = self.report_service.generate_excel_report(
                analysis_data=self.test_data,
                output_path=os.path.join(self.temp_dir, "content_test.xlsx")
            )
            
            word_path = self.report_service.generate_word_report(
                analysis_data=self.test_data,
                output_path=os.path.join(self.temp_dir, "content_test.docx")
            )
            
            # 验证所有文件都包含基本内容
            for file_path in [pdf_path, excel_path, word_path]:
                assert os.path.exists(file_path), f"文件未生成: {file_path}"
                file_size = os.path.getsize(file_path)
                assert file_size > 0, f"文件为空: {file_path}"
            
            print("✅ 报告内容验证通过")
            
        except Exception as e:
            pytest.fail(f"报告内容验证失败: {str(e)}")
    
    def test_report_with_empty_data(self):
        """测试空数据报告生成"""
        try:
            empty_data = {
                "analysis_id": "empty_test",
                "document_id": "empty_doc",
                "compliance_rate": 0,
                "risk_score": 0,
                "violation_count": 0,
                "sensitive_data_found": [],
                "violations": [],
                "recommendations": [],
                "analysis_time": datetime.now(),
                "analyst": "系统"
            }
            
            # 测试空数据PDF生成
            pdf_path = self.report_service.generate_pdf_report(
                analysis_data=empty_data,
                output_path=os.path.join(self.temp_dir, "empty_report.pdf")
            )
            
            assert os.path.exists(pdf_path), "空数据PDF报告未生成"
            file_size = os.path.getsize(pdf_path)
            assert file_size > 0, "空数据PDF报告为空"
            
            print("✅ 空数据报告生成测试通过")
            
        except Exception as e:
            pytest.fail(f"空数据报告生成失败: {str(e)}")
    
    def test_report_with_large_data(self):
        """测试大数据量报告生成"""
        try:
            # 创建大量测试数据
            large_data = self.test_data.copy()
            large_data["violations"] = [
                {
                    "rule_id": f"rule_{i:03d}",
                    "rule_name": f"规则{i}",
                    "severity": "medium",
                    "description": f"违规描述{i}",
                    "location": f"第{i}页"
                }
                for i in range(100)  # 100个违规项
            ]
            
            large_data["sensitive_data_found"] = [
                {
                    "type": f"敏感数据类型{i}",
                    "count": i + 1,
                    "locations": [f"位置{j}" for j in range(5)]
                }
                for i in range(50)  # 50种敏感数据类型
            ]
            
            # 生成大数据量报告
            pdf_path = self.report_service.generate_pdf_report(
                analysis_data=large_data,
                output_path=os.path.join(self.temp_dir, "large_report.pdf")
            )
            
            assert os.path.exists(pdf_path), "大数据量PDF报告未生成"
            file_size = os.path.getsize(pdf_path)
            assert file_size > 10000, "大数据量报告文件过小"
            
            print(f"✅ 大数据量报告生成测试通过 (大小: {file_size} bytes)")
            
        except Exception as e:
            pytest.fail(f"大数据量报告生成失败: {str(e)}")
    
    def test_report_error_handling(self):
        """测试报告生成错误处理"""
        try:
            # 测试无效路径
            with pytest.raises(Exception):
                self.report_service.generate_pdf_report(
                    analysis_data=self.test_data,
                    output_path="/invalid/path/report.pdf"
                )
            
            # 测试无效数据
            invalid_data = {"invalid": "data"}
            with pytest.raises(Exception):
                self.report_service.generate_pdf_report(
                    analysis_data=invalid_data,
                    output_path=os.path.join(self.temp_dir, "invalid_report.pdf")
                )
            
            print("✅ 错误处理测试通过")
            
        except Exception as e:
            pytest.fail(f"错误处理测试失败: {str(e)}")
    
    def test_report_performance(self):
        """测试报告生成性能"""
        try:
            import time
            
            # 测试PDF生成性能
            start_time = time.time()
            pdf_path = self.report_service.generate_pdf_report(
                analysis_data=self.test_data,
                output_path=os.path.join(self.temp_dir, "perf_test.pdf")
            )
            pdf_time = time.time() - start_time
            
            # 测试Excel生成性能
            start_time = time.time()
            excel_path = self.report_service.generate_excel_report(
                analysis_data=self.test_data,
                output_path=os.path.join(self.temp_dir, "perf_test.xlsx")
            )
            excel_time = time.time() - start_time
            
            # 测试Word生成性能
            start_time = time.time()
            word_path = self.report_service.generate_word_report(
                analysis_data=self.test_data,
                output_path=os.path.join(self.temp_dir, "perf_test.docx")
            )
            word_time = time.time() - start_time
            
            # 性能断言（每个报告生成应在5秒内完成）
            assert pdf_time < 5.0, f"PDF生成时间过长: {pdf_time:.2f}秒"
            assert excel_time < 5.0, f"Excel生成时间过长: {excel_time:.2f}秒"
            assert word_time < 5.0, f"Word生成时间过长: {word_time:.2f}秒"
            
            print(f"✅ 性能测试通过 - PDF: {pdf_time:.2f}s, Excel: {excel_time:.2f}s, Word: {word_time:.2f}s")
            
        except Exception as e:
            pytest.fail(f"性能测试失败: {str(e)}")
    
    def teardown_method(self):
        """测试后清理"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)


class TestReportGenerationAPI:
    """报告生成API测试类"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """测试前准备"""
        self.client = TestClient(app)
        self.test_analysis_data = {
            "analysis_id": "api_test_001",
            "document_id": "api_doc_001",
            "compliance_rate": 90.0,
            "risk_score": 2.5,
            "violation_count": 3,
            "sensitive_data_found": [
                {
                    "type": "身份证号",
                    "count": 2,
                    "locations": ["第1页", "第2页"]
                }
            ],
            "violations": [
                {
                    "rule_id": "rule_001",
                    "rule_name": "个人信息保护",
                    "severity": "high",
                    "description": "发现未脱敏的个人身份证号",
                    "location": "第1页第3段"
                }
            ],
            "recommendations": [
                "建议对个人身份证号进行脱敏处理"
            ]
        }
    
    def test_generate_pdf_report_api(self):
        """测试PDF报告生成API"""
        try:
            response = self.client.post(
                "/api/v1/reports/generate/pdf",
                json=self.test_analysis_data
            )
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "report_path" in result, "响应中缺少report_path字段"
            assert "file_size" in result, "响应中缺少file_size字段"
            assert result["file_size"] > 0, "生成的文件大小为0"
            
            print("✅ PDF报告生成API测试通过")
            
        except Exception as e:
            pytest.fail(f"PDF报告生成API测试失败: {str(e)}")
    
    def test_generate_excel_report_api(self):
        """测试Excel报告生成API"""
        try:
            response = self.client.post(
                "/api/v1/reports/generate/excel",
                json=self.test_analysis_data
            )
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "report_path" in result, "响应中缺少report_path字段"
            assert "file_size" in result, "响应中缺少file_size字段"
            assert result["file_size"] > 0, "生成的文件大小为0"
            
            print("✅ Excel报告生成API测试通过")
            
        except Exception as e:
            pytest.fail(f"Excel报告生成API测试失败: {str(e)}")
    
    def test_generate_word_report_api(self):
        """测试Word报告生成API"""
        try:
            response = self.client.post(
                "/api/v1/reports/generate/word",
                json=self.test_analysis_data
            )
            
            assert response.status_code == 200, f"API请求失败: {response.status_code}"
            result = response.json()
            
            assert "report_path" in result, "响应中缺少report_path字段"
            assert "file_size" in result, "响应中缺少file_size字段"
            assert result["file_size"] > 0, "生成的文件大小为0"
            
            print("✅ Word报告生成API测试通过")
            
        except Exception as e:
            pytest.fail(f"Word报告生成API测试失败: {str(e)}")
    
    def test_invalid_report_request(self):
        """测试无效报告请求"""
        try:
            # 测试缺少必需字段的请求
            invalid_data = {"invalid": "data"}
            response = self.client.post(
                "/api/v1/reports/generate/pdf",
                json=invalid_data
            )
            
            assert response.status_code == 422, "应该返回422错误状态码"
            
            print("✅ 无效请求处理测试通过")
            
        except Exception as e:
            pytest.fail(f"无效请求处理测试失败: {str(e)}")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "--tb=short"])
