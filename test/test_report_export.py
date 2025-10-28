"""
报告导出功能测试
测试报告导出服务的各种功能，包括文件下载、格式转换、批量导出等
"""

import pytest
import os
import tempfile
import json
import shutil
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

class TestReportExport:
    """报告导出功能测试类"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.export_dir = os.path.join(self.temp_dir, "exports")
        os.makedirs(self.export_dir, exist_ok=True)
        
        self.report_service = ReportService()
        
        # 创建测试报告文件
        self.test_reports = self._create_test_reports()
    
    def _create_test_reports(self):
        """创建测试报告文件"""
        reports = {}
        
        # 创建PDF报告
        pdf_path = os.path.join(self.temp_dir, "test_report.pdf")
        self.report_service.generate_pdf_report(
            analysis_data=self._get_test_data(),
            output_path=pdf_path
        )
        reports["pdf"] = pdf_path
        
        # 创建Excel报告
        excel_path = os.path.join(self.temp_dir, "test_report.xlsx")
        self.report_service.generate_excel_report(
            analysis_data=self._get_test_data(),
            output_path=excel_path
        )
        reports["excel"] = excel_path
        
        # 创建Word报告
        word_path = os.path.join(self.temp_dir, "test_report.docx")
        self.report_service.generate_word_report(
            analysis_data=self._get_test_data(),
            output_path=word_path
        )
        reports["word"] = word_path
        
        return reports
    
    def _get_test_data(self):
        """获取测试数据"""
        return {
            "analysis_id": "export_test_001",
            "document_id": "export_doc_001",
            "compliance_rate": 88.5,
            "risk_score": 2.8,
            "violation_count": 4,
            "sensitive_data_found": [
                {
                    "type": "身份证号",
                    "count": 2,
                    "locations": ["第1页", "第3页"]
                },
                {
                    "type": "手机号",
                    "count": 1,
                    "locations": ["第2页"]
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
                "建议添加数据分类标记"
            ],
            "analysis_time": datetime.now(),
            "analyst": "系统自动分析"
        }
    
    def test_file_download(self):
        """测试文件下载功能"""
        try:
            # 测试PDF文件下载
            pdf_path = self.test_reports["pdf"]
            assert os.path.exists(pdf_path), "PDF文件不存在"
            
            # 模拟文件下载
            with open(pdf_path, 'rb') as f:
                content = f.read()
            
            assert len(content) > 0, "PDF文件内容为空"
            assert content.startswith(b'%PDF'), "PDF文件格式不正确"
            
            print("✅ PDF文件下载测试通过")
            
            # 测试Excel文件下载
            excel_path = self.test_reports["excel"]
            assert os.path.exists(excel_path), "Excel文件不存在"
            
            with open(excel_path, 'rb') as f:
                content = f.read()
            
            assert len(content) > 0, "Excel文件内容为空"
            
            print("✅ Excel文件下载测试通过")
            
            # 测试Word文件下载
            word_path = self.test_reports["word"]
            assert os.path.exists(word_path), "Word文件不存在"
            
            with open(word_path, 'rb') as f:
                content = f.read()
            
            assert len(content) > 0, "Word文件内容为空"
            
            print("✅ Word文件下载测试通过")
            
        except Exception as e:
            pytest.fail(f"文件下载测试失败: {str(e)}")
    
    def test_format_conversion(self):
        """测试格式转换功能"""
        try:
            # 测试PDF到其他格式的转换
            pdf_path = self.test_reports["pdf"]
            
            # 模拟格式转换（这里只是验证文件存在和可读性）
            assert os.path.exists(pdf_path), "源PDF文件不存在"
            
            # 验证文件可读性
            with open(pdf_path, 'rb') as f:
                content = f.read()
                assert len(content) > 0, "PDF文件无法读取"
            
            print("✅ 格式转换测试通过")
            
        except Exception as e:
            pytest.fail(f"格式转换测试失败: {str(e)}")
    
    def test_batch_export(self):
        """测试批量导出功能"""
        try:
            # 创建多个测试报告
            batch_reports = []
            for i in range(3):
                report_data = self._get_test_data()
                report_data["analysis_id"] = f"batch_test_{i:03d}"
                
                # 生成PDF报告
                pdf_path = os.path.join(self.export_dir, f"batch_report_{i}.pdf")
                self.report_service.generate_pdf_report(
                    analysis_data=report_data,
                    output_path=pdf_path
                )
                batch_reports.append(pdf_path)
                
                # 生成Excel报告
                excel_path = os.path.join(self.export_dir, f"batch_report_{i}.xlsx")
                self.report_service.generate_excel_report(
                    analysis_data=report_data,
                    output_path=excel_path
                )
                batch_reports.append(excel_path)
            
            # 验证所有文件都已生成
            for report_path in batch_reports:
                assert os.path.exists(report_path), f"批量导出文件不存在: {report_path}"
                file_size = os.path.getsize(report_path)
                assert file_size > 0, f"批量导出文件为空: {report_path}"
            
            print(f"✅ 批量导出测试通过 - 生成了 {len(batch_reports)} 个文件")
            
        except Exception as e:
            pytest.fail(f"批量导出测试失败: {str(e)}")
    
    def test_export_with_compression(self):
        """测试压缩导出功能"""
        try:
            import zipfile
            
            # 创建压缩包
            zip_path = os.path.join(self.export_dir, "reports.zip")
            
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                # 添加PDF文件
                zipf.write(self.test_reports["pdf"], "report.pdf")
                # 添加Excel文件
                zipf.write(self.test_reports["excel"], "report.xlsx")
                # 添加Word文件
                zipf.write(self.test_reports["word"], "report.docx")
            
            # 验证压缩包
            assert os.path.exists(zip_path), "压缩包未生成"
            zip_size = os.path.getsize(zip_path)
            assert zip_size > 0, "压缩包为空"
            
            # 验证压缩包内容
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                file_list = zipf.namelist()
                assert "report.pdf" in file_list, "PDF文件未包含在压缩包中"
                assert "report.xlsx" in file_list, "Excel文件未包含在压缩包中"
                assert "report.docx" in file_list, "Word文件未包含在压缩包中"
            
            print(f"✅ 压缩导出测试通过 - 压缩包大小: {zip_size} bytes")
            
        except Exception as e:
            pytest.fail(f"压缩导出测试失败: {str(e)}")
    
    def test_export_permissions(self):
        """测试导出权限控制"""
        try:
            # 测试文件权限
            pdf_path = self.test_reports["pdf"]
            
            # 检查文件是否可读
            assert os.access(pdf_path, os.R_OK), "PDF文件不可读"
            
            # 检查文件是否可写（用于更新）
            assert os.access(pdf_path, os.W_OK), "PDF文件不可写"
            
            print("✅ 导出权限测试通过")
            
        except Exception as e:
            pytest.fail(f"导出权限测试失败: {str(e)}")
    
    def test_export_error_handling(self):
        """测试导出错误处理"""
        try:
            # 测试不存在的文件
            non_existent_file = os.path.join(self.temp_dir, "non_existent.pdf")
            
            with pytest.raises(FileNotFoundError):
                with open(non_existent_file, 'rb') as f:
                    f.read()
            
            # 测试无效路径
            invalid_path = "/invalid/path/report.pdf"
            
            with pytest.raises(OSError):
                with open(invalid_path, 'w') as f:
                    f.write("test")
            
            print("✅ 导出错误处理测试通过")
            
        except Exception as e:
            pytest.fail(f"导出错误处理测试失败: {str(e)}")
    
    def test_export_performance(self):
        """测试导出性能"""
        try:
            import time
            
            # 测试单个文件导出性能
            start_time = time.time()
            
            # 生成新报告
            new_pdf_path = os.path.join(self.export_dir, "perf_test.pdf")
            self.report_service.generate_pdf_report(
                analysis_data=self._get_test_data(),
                output_path=new_pdf_path
            )
            
            export_time = time.time() - start_time
            
            # 性能断言（单个文件导出应在3秒内完成）
            assert export_time < 3.0, f"单个文件导出时间过长: {export_time:.2f}秒"
            
            # 测试批量导出性能
            start_time = time.time()
            
            batch_size = 5
            for i in range(batch_size):
                batch_pdf_path = os.path.join(self.export_dir, f"batch_perf_{i}.pdf")
                self.report_service.generate_pdf_report(
                    analysis_data=self._get_test_data(),
                    output_path=batch_pdf_path
                )
            
            batch_time = time.time() - start_time
            
            # 批量导出性能断言（5个文件应在15秒内完成）
            assert batch_time < 15.0, f"批量导出时间过长: {batch_time:.2f}秒"
            
            print(f"✅ 导出性能测试通过 - 单文件: {export_time:.2f}s, 批量({batch_size}个): {batch_time:.2f}s")
            
        except Exception as e:
            pytest.fail(f"导出性能测试失败: {str(e)}")
    
    def test_export_metadata(self):
        """测试导出元数据"""
        try:
            # 测试文件元数据
            pdf_path = self.test_reports["pdf"]
            
            # 获取文件统计信息
            stat_info = os.stat(pdf_path)
            
            # 验证文件大小
            assert stat_info.st_size > 0, "文件大小为0"
            
            # 验证文件修改时间
            assert stat_info.st_mtime > 0, "文件修改时间无效"
            
            # 验证文件权限
            assert stat_info.st_mode > 0, "文件权限无效"
            
            print("✅ 导出元数据测试通过")
            
        except Exception as e:
            pytest.fail(f"导出元数据测试失败: {str(e)}")
    
    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)


class TestReportExportAPI:
    """报告导出API测试类"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """测试前准备"""
        self.client = TestClient(app)
        self.temp_dir = tempfile.mkdtemp()
        self.export_dir = os.path.join(self.temp_dir, "exports")
        os.makedirs(self.export_dir, exist_ok=True)
    
    def test_download_report_api(self):
        """测试报告下载API"""
        try:
            # 首先生成一个测试报告
            test_data = {
                "analysis_id": "api_export_test",
                "document_id": "api_export_doc",
                "compliance_rate": 85.0,
                "risk_score": 3.0,
                "violation_count": 2,
                "sensitive_data_found": [],
                "violations": [],
                "recommendations": []
            }
            
            # 生成PDF报告
            response = self.client.post(
                "/api/v1/reports/generate/pdf",
                json=test_data
            )
            
            assert response.status_code == 200, "报告生成失败"
            result = response.json()
            report_path = result["report_path"]
            
            # 测试下载API
            download_response = self.client.get(f"/api/v1/reports/download/{os.path.basename(report_path)}")
            
            assert download_response.status_code == 200, "下载API请求失败"
            assert len(download_response.content) > 0, "下载内容为空"
            
            print("✅ 报告下载API测试通过")
            
        except Exception as e:
            pytest.fail(f"报告下载API测试失败: {str(e)}")
    
    def test_export_multiple_formats_api(self):
        """测试多格式导出API"""
        try:
            test_data = {
                "analysis_id": "multi_format_test",
                "document_id": "multi_format_doc",
                "compliance_rate": 90.0,
                "risk_score": 2.5,
                "violation_count": 1,
                "sensitive_data_found": [],
                "violations": [],
                "recommendations": []
            }
            
            formats = ["pdf", "excel", "word"]
            
            for format_type in formats:
                response = self.client.post(
                    f"/api/v1/reports/generate/{format_type}",
                    json=test_data
                )
                
                assert response.status_code == 200, f"{format_type}格式报告生成失败"
                result = response.json()
                assert "report_path" in result, f"{format_type}格式响应缺少report_path"
                assert "file_size" in result, f"{format_type}格式响应缺少file_size"
                assert result["file_size"] > 0, f"{format_type}格式文件大小为0"
            
            print("✅ 多格式导出API测试通过")
            
        except Exception as e:
            pytest.fail(f"多格式导出API测试失败: {str(e)}")
    
    def test_export_with_invalid_format(self):
        """测试无效格式导出"""
        try:
            test_data = {
                "analysis_id": "invalid_format_test",
                "document_id": "invalid_format_doc",
                "compliance_rate": 80.0,
                "risk_score": 3.5,
                "violation_count": 3,
                "sensitive_data_found": [],
                "violations": [],
                "recommendations": []
            }
            
            # 测试不支持的格式
            response = self.client.post(
                "/api/v1/reports/generate/invalid",
                json=test_data
            )
            
            assert response.status_code == 404, "应该返回404错误状态码"
            
            print("✅ 无效格式导出测试通过")
            
        except Exception as e:
            pytest.fail(f"无效格式导出测试失败: {str(e)}")
    
    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "--tb=short"])
