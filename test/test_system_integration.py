"""
完整系统集成测试
测试整个DRASS合规审计系统的集成功能
"""

import pytest
import asyncio
import json
import time
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SystemIntegrationTest:
    """系统集成测试类"""
    
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.frontend_url = "http://localhost:3000"
        self.api_base = f"{self.base_url}/api/v1"
        self.test_results = []
        self.session = requests.Session()
        
        # 测试数据
        self.test_user = {
            "username": "testuser",
            "email": "test@drass.com",
            "password": "testpassword123",
            "full_name": "测试用户",
            "role": "user"
        }
        
        self.test_organization = {
            "name": "测试组织",
            "industry_type": "technology",
            "size": "medium",
            "compliance_level": "medium"
        }
        
        self.test_document = {
            "content": "这是一个测试文档，包含个人信息：张三，身份证号：110101199001011234，邮箱：zhangsan@example.com",
            "metadata": {
                "document_type": "policy",
                "sensitivity_level": "high",
                "created_at": datetime.now().isoformat()
            }
        }
    
    def log_test_result(self, test_name: str, success: bool, message: str = "", duration: float = 0):
        """记录测试结果"""
        result = {
            "test_name": test_name,
            "success": success,
            "message": message,
            "duration": duration,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        logger.info(f"{status} {test_name}: {message} ({duration:.2f}s)")
    
    def test_api_health_check(self):
        """测试API健康检查"""
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                self.log_test_result("API健康检查", True, "API服务正常", duration)
                return True
            else:
                self.log_test_result("API健康检查", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("API健康检查", False, str(e), duration)
            return False
    
    def test_database_connection(self):
        """测试数据库连接"""
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.api_base}/health/database", timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test_result("数据库连接", True, "数据库连接正常", duration)
                    return True
                else:
                    self.log_test_result("数据库连接", False, data.get("message", "数据库状态异常"), duration)
                    return False
            else:
                self.log_test_result("数据库连接", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("数据库连接", False, str(e), duration)
            return False
    
    def test_redis_connection(self):
        """测试Redis连接"""
        start_time = time.time()
        
        try:
            response = self.session.get(f"{self.api_base}/health/redis", timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test_result("Redis连接", True, "Redis连接正常", duration)
                    return True
                else:
                    self.log_test_result("Redis连接", False, data.get("message", "Redis状态异常"), duration)
                    return False
            else:
                self.log_test_result("Redis连接", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("Redis连接", False, str(e), duration)
            return False
    
    def test_user_registration(self):
        """测试用户注册"""
        start_time = time.time()
        
        try:
            response = self.session.post(
                f"{self.api_base}/auth/register",
                json=self.test_user,
                timeout=10
            )
            duration = time.time() - start_time
            
            if response.status_code == 201:
                self.log_test_result("用户注册", True, "用户注册成功", duration)
                return True
            elif response.status_code == 400:
                # 用户可能已存在
                self.log_test_result("用户注册", True, "用户可能已存在", duration)
                return True
            else:
                self.log_test_result("用户注册", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("用户注册", False, str(e), duration)
            return False
    
    def test_user_login(self):
        """测试用户登录"""
        start_time = time.time()
        
        try:
            login_data = {
                "username": self.test_user["username"],
                "password": self.test_user["password"]
            }
            
            response = self.session.post(
                f"{self.api_base}/auth/login",
                json=login_data,
                timeout=10
            )
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "access_token" in data:
                    self.session.headers.update({"Authorization": f"Bearer {data['access_token']}"})
                    self.log_test_result("用户登录", True, "用户登录成功", duration)
                    return True
                else:
                    self.log_test_result("用户登录", False, "未返回访问令牌", duration)
                    return False
            else:
                self.log_test_result("用户登录", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("用户登录", False, str(e), duration)
            return False
    
    def test_organization_creation(self):
        """测试组织创建"""
        start_time = time.time()
        
        try:
            response = self.session.post(
                f"{self.api_base}/organizations/",
                json=self.test_organization,
                timeout=10
            )
            duration = time.time() - start_time
            
            if response.status_code == 201:
                data = response.json()
                self.test_organization["id"] = data.get("id")
                self.log_test_result("组织创建", True, "组织创建成功", duration)
                return True
            else:
                self.log_test_result("组织创建", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("组织创建", False, str(e), duration)
            return False
    
    def test_compliance_analysis(self):
        """测试合规分析"""
        start_time = time.time()
        
        try:
            analysis_data = {
                "document_content": self.test_document["content"],
                "document_metadata": self.test_document["metadata"],
                "analysis_type": "general"
            }
            
            response = self.session.post(
                f"{self.api_base}/compliance/analyze",
                json=analysis_data,
                timeout=30
            )
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "analysis_id" in data and "compliance_score" in data:
                    self.log_test_result("合规分析", True, f"分析完成，评分: {data.get('compliance_score')}", duration)
                    return True
                else:
                    self.log_test_result("合规分析", False, "分析结果格式异常", duration)
                    return False
            else:
                self.log_test_result("合规分析", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("合规分析", False, str(e), duration)
            return False
    
    def test_sensitive_data_detection(self):
        """测试敏感数据检测"""
        start_time = time.time()
        
        try:
            detection_data = {
                "document_content": self.test_document["content"],
                "document_metadata": self.test_document["metadata"]
            }
            
            response = self.session.post(
                f"{self.api_base}/compliance/detect-sensitive-data",
                json=detection_data,
                timeout=20
            )
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "detected_data" in data:
                    detected_count = len(data.get("detected_data", []))
                    self.log_test_result("敏感数据检测", True, f"检测到 {detected_count} 条敏感数据", duration)
                    return True
                else:
                    self.log_test_result("敏感数据检测", False, "检测结果格式异常", duration)
                    return False
            else:
                self.log_test_result("敏感数据检测", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("敏感数据检测", False, str(e), duration)
            return False
    
    def test_report_generation(self):
        """测试报告生成"""
        start_time = time.time()
        
        try:
            report_data = {
                "analysis_id": "test_analysis_001",
                "report_type": "compliance",
                "format": "pdf"
            }
            
            response = self.session.post(
                f"{self.api_base}/reports/generate",
                json=report_data,
                timeout=30
            )
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "report_id" in data:
                    self.log_test_result("报告生成", True, f"报告生成成功，ID: {data.get('report_id')}", duration)
                    return True
                else:
                    self.log_test_result("报告生成", False, "报告生成结果格式异常", duration)
                    return False
            else:
                self.log_test_result("报告生成", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("报告生成", False, str(e), duration)
            return False
    
    def test_real_time_monitoring(self):
        """测试实时监控"""
        start_time = time.time()
        
        try:
            response = self.session.get(
                f"{self.api_base}/monitoring/status",
                timeout=10
            )
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "system_status" in data:
                    self.log_test_result("实时监控", True, f"系统状态: {data.get('system_status')}", duration)
                    return True
                else:
                    self.log_test_result("实时监控", False, "监控数据格式异常", duration)
                    return False
            else:
                self.log_test_result("实时监控", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("实时监控", False, str(e), duration)
            return False
    
    def test_frontend_accessibility(self):
        """测试前端可访问性"""
        start_time = time.time()
        
        try:
            response = self.session.get(self.frontend_url, timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                self.log_test_result("前端可访问性", True, "前端应用可正常访问", duration)
                return True
            else:
                self.log_test_result("前端可访问性", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("前端可访问性", False, str(e), duration)
            return False
    
    def test_performance_metrics(self):
        """测试性能指标"""
        start_time = time.time()
        
        try:
            response = self.session.get(
                f"{self.api_base}/metrics/performance",
                timeout=10
            )
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "metrics" in data:
                    metrics = data.get("metrics", {})
                    self.log_test_result("性能指标", True, f"性能数据获取成功", duration)
                    return True
                else:
                    self.log_test_result("性能指标", False, "性能数据格式异常", duration)
                    return False
            else:
                self.log_test_result("性能指标", False, f"HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("性能指标", False, str(e), duration)
            return False
    
    def test_data_persistence(self):
        """测试数据持久化"""
        start_time = time.time()
        
        try:
            # 创建测试数据
            test_data = {
                "name": "集成测试数据",
                "type": "test",
                "value": "integration_test_value"
            }
            
            # 保存数据
            create_response = self.session.post(
                f"{self.api_base}/test-data/",
                json=test_data,
                timeout=10
            )
            
            if create_response.status_code == 201:
                data_id = create_response.json().get("id")
                
                # 验证数据存在
                get_response = self.session.get(
                    f"{self.api_base}/test-data/{data_id}",
                    timeout=10
                )
                
                duration = time.time() - start_time
                
                if get_response.status_code == 200:
                    self.log_test_result("数据持久化", True, "数据保存和读取成功", duration)
                    return True
                else:
                    self.log_test_result("数据持久化", False, "数据读取失败", duration)
                    return False
            else:
                duration = time.time() - start_time
                self.log_test_result("数据持久化", False, f"数据保存失败: HTTP {create_response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("数据持久化", False, str(e), duration)
            return False
    
    def run_all_tests(self):
        """运行所有集成测试"""
        logger.info("开始系统集成测试...")
        logger.info("=" * 60)
        
        # 基础连接测试
        self.test_api_health_check()
        self.test_database_connection()
        self.test_redis_connection()
        
        # 认证测试
        self.test_user_registration()
        self.test_user_login()
        
        # 业务功能测试
        self.test_organization_creation()
        self.test_compliance_analysis()
        self.test_sensitive_data_detection()
        self.test_report_generation()
        self.test_real_time_monitoring()
        
        # 前端测试
        self.test_frontend_accessibility()
        
        # 性能和持久化测试
        self.test_performance_metrics()
        self.test_data_persistence()
        
        # 生成测试报告
        self.generate_test_report()
    
    def generate_test_report(self):
        """生成测试报告"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        logger.info("=" * 60)
        logger.info("系统集成测试报告")
        logger.info("=" * 60)
        logger.info(f"总测试数: {total_tests}")
        logger.info(f"通过测试: {passed_tests}")
        logger.info(f"失败测试: {failed_tests}")
        logger.info(f"成功率: {success_rate:.1f}%")
        logger.info("=" * 60)
        
        # 详细结果
        for result in self.test_results:
            status = "✅ PASS" if result["success"] else "❌ FAIL"
            logger.info(f"{status} {result['test_name']}: {result['message']} ({result['duration']:.2f}s)")
        
        # 保存报告到文件
        report_data = {
            "test_summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "success_rate": success_rate,
                "test_duration": sum(result["duration"] for result in self.test_results)
            },
            "test_results": self.test_results,
            "generated_at": datetime.now().isoformat()
        }
        
        with open("integration_test_report.json", "w", encoding="utf-8") as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        logger.info("测试报告已保存到 integration_test_report.json")
        
        return success_rate >= 80  # 80%以上通过率认为测试成功

def main():
    """主函数"""
    # 创建测试实例
    tester = SystemIntegrationTest()
    
    # 运行所有测试
    success = tester.run_all_tests()
    
    # 返回退出码
    exit(0 if success else 1)

if __name__ == "__main__":
    main()
