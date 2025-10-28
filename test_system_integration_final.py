#!/usr/bin/env python3
"""
系统集成测试脚本
验证所有功能正常工作
"""

import asyncio
import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Any

class SystemIntegrationTester:
    """系统集成测试器"""
    
    def __init__(self, base_url: str = "http://localhost:8888"):
        self.base_url = base_url
        self.test_results = []
        self.session = requests.Session()
        
    def log_test(self, test_name: str, success: bool, message: str = "", duration: float = 0):
        """记录测试结果"""
        result = {
            "test_name": test_name,
            "success": success,
            "message": message,
            "duration": duration,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name} ({duration:.2f}s): {message}")
    
    def test_health_check(self) -> bool:
        """测试系统健康检查"""
        start_time = time.time()
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test("系统健康检查", True, "系统状态健康", duration)
                    return True
                else:
                    self.log_test("系统健康检查", False, f"系统状态异常: {data}", duration)
                    return False
            else:
                self.log_test("系统健康检查", False, f"HTTP状态码: {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test("系统健康检查", False, f"连接失败: {str(e)}", duration)
            return False
    
    def test_compliance_api(self) -> bool:
        """测试合规分析API"""
        start_time = time.time()
        try:
            response = self.session.get(f"{self.base_url}/api/v1/compliance/health", timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test("合规分析API", True, "API正常响应", duration)
                    return True
                else:
                    self.log_test("合规分析API", False, f"API状态异常: {data}", duration)
                    return False
            else:
                self.log_test("合规分析API", False, f"HTTP状态码: {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test("合规分析API", False, f"连接失败: {str(e)}", duration)
            return False
    
    def test_report_generation_api(self) -> bool:
        """测试报告生成API"""
        start_time = time.time()
        try:
            response = self.session.get(f"{self.base_url}/api/v1/reports/health", timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test("报告生成API", True, "API正常响应", duration)
                    return True
                else:
                    self.log_test("报告生成API", False, f"API状态异常: {data}", duration)
                    return False
            else:
                self.log_test("报告生成API", False, f"HTTP状态码: {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test("报告生成API", False, f"连接失败: {str(e)}", duration)
            return False
    
    def test_real_time_monitoring_api(self) -> bool:
        """测试实时监控API"""
        start_time = time.time()
        try:
            response = self.session.get(f"{self.base_url}/api/v1/monitoring/health", timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test("实时监控API", True, "API正常响应", duration)
                    return True
                else:
                    self.log_test("实时监控API", False, f"API状态异常: {data}", duration)
                    return False
            else:
                self.log_test("实时监控API", False, f"HTTP状态码: {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test("实时监控API", False, f"连接失败: {str(e)}", duration)
            return False
    
    def test_api_documentation(self) -> bool:
        """测试API文档"""
        start_time = time.time()
        try:
            response = self.session.get(f"{self.base_url}/api/docs", timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                if "swagger" in response.text.lower() or "openapi" in response.text.lower():
                    self.log_test("API文档", True, "文档页面正常加载", duration)
                    return True
                else:
                    self.log_test("API文档", False, "文档页面内容异常", duration)
                    return False
            else:
                self.log_test("API文档", False, f"HTTP状态码: {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test("API文档", False, f"连接失败: {str(e)}", duration)
            return False
    
    def test_user_authentication(self) -> bool:
        """测试用户认证"""
        start_time = time.time()
        try:
            # 测试登录
            login_data = {
                "username": "test@example.com",
                "password": "testpassword123"
            }
            response = self.session.post(
                f"{self.base_url}/api/v1/auth/login",
                data=login_data,
                timeout=10
            )
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "access_token" in data:
                    self.log_test("用户认证", True, "登录成功，获得访问令牌", duration)
                    return True
                else:
                    self.log_test("用户认证", False, f"登录响应异常: {data}", duration)
                    return False
            else:
                self.log_test("用户认证", False, f"HTTP状态码: {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test("用户认证", False, f"连接失败: {str(e)}", duration)
            return False
    
    def test_document_management(self) -> bool:
        """测试文档管理"""
        start_time = time.time()
        try:
            # 先登录获取token
            login_data = {
                "username": "test@example.com",
                "password": "testpassword123"
            }
            login_response = self.session.post(f"{self.base_url}/api/v1/auth/login", data=login_data)
            
            if login_response.status_code != 200:
                self.log_test("文档管理", False, "登录失败，无法测试文档管理", time.time() - start_time)
                return False
            
            token = login_response.json().get("access_token")
            headers = {"Authorization": f"Bearer {token}"}
            
            # 测试获取文档列表
            response = self.session.get(f"{self.base_url}/api/v1/documents/", headers=headers, timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                self.log_test("文档管理", True, "文档列表API正常响应", duration)
                return True
            else:
                self.log_test("文档管理", False, f"HTTP状态码: {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test("文档管理", False, f"连接失败: {str(e)}", duration)
            return False
    
    def test_chat_functionality(self) -> bool:
        """测试聊天功能"""
        start_time = time.time()
        try:
            # 测试聊天API
            chat_data = {
                "message": "你好",
                "use_rag": False,
                "temperature": 0.7,
                "max_tokens": 100
            }
            response = self.session.post(
                f"{self.base_url}/api/v1/test/chat",
                json=chat_data,
                timeout=30
            )
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "response" in data:
                    self.log_test("聊天功能", True, "聊天API正常响应", duration)
                    return True
                else:
                    self.log_test("聊天功能", False, f"聊天响应异常: {data}", duration)
                    return False
            else:
                self.log_test("聊天功能", False, f"HTTP状态码: {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test("聊天功能", False, f"连接失败: {str(e)}", duration)
            return False
    
    def test_audit_logs(self) -> bool:
        """测试审计日志"""
        start_time = time.time()
        try:
            response = self.session.get(f"{self.base_url}/api/v1/audit/logs", timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("审计日志", True, f"审计日志API正常响应，返回{len(data)}条记录", duration)
                    return True
                else:
                    self.log_test("审计日志", False, f"审计日志响应格式异常: {type(data)}", duration)
                    return False
            else:
                self.log_test("审计日志", False, f"HTTP状态码: {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test("审计日志", False, f"连接失败: {str(e)}", duration)
            return False
    
    def run_all_tests(self) -> Dict[str, Any]:
        """运行所有测试"""
        print("🚀 开始系统集成测试...")
        print("=" * 60)
        
        # 运行所有测试
        tests = [
            ("系统健康检查", self.test_health_check),
            ("合规分析API", self.test_compliance_api),
            ("报告生成API", self.test_report_generation_api),
            ("实时监控API", self.test_real_time_monitoring_api),
            ("API文档", self.test_api_documentation),
            ("用户认证", self.test_user_authentication),
            ("文档管理", self.test_document_management),
            ("聊天功能", self.test_chat_functionality),
            ("审计日志", self.test_audit_logs),
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            try:
                if test_func():
                    passed_tests += 1
            except Exception as e:
                self.log_test(test_name, False, f"测试异常: {str(e)}", 0)
        
        # 生成测试报告
        print("=" * 60)
        print(f"📊 测试完成: {passed_tests}/{total_tests} 通过")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"📈 成功率: {success_rate:.1f}%")
        
        if success_rate >= 80:
            print("🎉 系统集成测试通过！")
            overall_status = "PASS"
        elif success_rate >= 60:
            print("⚠️ 系统集成测试部分通过，需要关注失败项目")
            overall_status = "PARTIAL"
        else:
            print("❌ 系统集成测试失败，需要修复关键问题")
            overall_status = "FAIL"
        
        # 保存测试结果
        test_report = {
            "timestamp": datetime.utcnow().isoformat(),
            "overall_status": overall_status,
            "success_rate": success_rate,
            "passed_tests": passed_tests,
            "total_tests": total_tests,
            "test_results": self.test_results
        }
        
        with open("system_integration_test_report.json", "w", encoding="utf-8") as f:
            json.dump(test_report, f, ensure_ascii=False, indent=2)
        
        print(f"📄 详细测试报告已保存到: system_integration_test_report.json")
        
        return test_report


def main():
    """主函数"""
    tester = SystemIntegrationTester()
    report = tester.run_all_tests()
    
    # 返回退出码
    if report["overall_status"] == "PASS":
        exit(0)
    elif report["overall_status"] == "PARTIAL":
        exit(1)
    else:
        exit(2)


if __name__ == "__main__":
    main()
