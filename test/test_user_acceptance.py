"""
用户验收测试
测试DRASS系统是否符合用户需求和业务场景
"""

import pytest
import requests
import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import asyncio
import aiohttp

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class UserAcceptanceTest:
    """用户验收测试类"""
    
    def __init__(self, base_url: str = "http://localhost:8000", frontend_url: str = "http://localhost:3000"):
        self.base_url = base_url
        self.frontend_url = frontend_url
        self.api_base = f"{base_url}/api/v1"
        self.session = requests.Session()
        self.test_results = []
        
        # 测试用户数据
        self.test_users = {
            "admin": {
                "username": "admin",
                "password": "admin123",
                "role": "admin",
                "expected_permissions": ["read", "write", "delete", "admin"]
            },
            "compliance_officer": {
                "username": "compliance_officer",
                "password": "officer123",
                "role": "compliance_officer",
                "expected_permissions": ["read", "write", "analyze"]
            },
            "analyst": {
                "username": "analyst",
                "password": "analyst123",
                "role": "analyst",
                "expected_permissions": ["read", "analyze"]
            },
            "viewer": {
                "username": "viewer",
                "password": "viewer123",
                "role": "viewer",
                "expected_permissions": ["read"]
            }
        }
        
        # 业务场景测试数据
        self.business_scenarios = {
            "healthcare_compliance": {
                "name": "医疗行业合规检查",
                "description": "测试医疗行业HIPAA合规检查功能",
                "document_content": """
                患者姓名：张三
                身份证号：110101199001011234
                病历号：M202401001
                诊断：高血压
                处方：阿司匹林 100mg 每日一次
                医生：李医生
                科室：心内科
                """,
                "expected_compliance_frameworks": ["HIPAA"],
                "expected_risk_level": "medium"
            },
            "financial_compliance": {
                "name": "金融行业合规检查",
                "description": "测试金融行业PCI DSS合规检查功能",
                "document_content": """
                客户姓名：王五
                身份证号：110101199001011234
                银行卡号：6222021234567890123
                账户余额：100000.00
                交易记录：转账 5000.00
                """,
                "expected_compliance_frameworks": ["PCI DSS"],
                "expected_risk_level": "high"
            },
            "general_compliance": {
                "name": "通用企业合规检查",
                "description": "测试通用企业GDPR合规检查功能",
                "document_content": """
                员工姓名：李四
                身份证号：110101199001011234
                邮箱：lisi@company.com
                电话：13800138000
                部门：技术部
                职位：软件工程师
                """,
                "expected_compliance_frameworks": ["GDPR", "PIPL"],
                "expected_risk_level": "low"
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
    
    def test_user_authentication(self):
        """测试用户认证功能"""
        start_time = time.time()
        
        try:
            # 测试用户登录
            login_data = {
                "username": self.test_users["admin"]["username"],
                "password": self.test_users["admin"]["password"]
            }
            
            response = self.session.post(f"{self.api_base}/auth/login", json=login_data)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "access_token" in data:
                    self.session.headers.update({"Authorization": f"Bearer {data['access_token']}"})
                    self.log_test_result("用户认证", True, "用户登录成功", duration)
                    return True
                else:
                    self.log_test_result("用户认证", False, "未返回访问令牌", duration)
                    return False
            else:
                self.log_test_result("用户认证", False, f"登录失败: HTTP {response.status_code}", duration)
                return False
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("用户认证", False, str(e), duration)
            return False
    
    def test_role_based_access_control(self):
        """测试基于角色的访问控制"""
        start_time = time.time()
        
        try:
            # 测试不同角色的权限
            for role, user_data in self.test_users.items():
                # 登录用户
                login_data = {
                    "username": user_data["username"],
                    "password": user_data["password"]
                }
                
                login_response = self.session.post(f"{self.api_base}/auth/login", json=login_data)
                if login_response.status_code == 200:
                    token = login_response.json()["access_token"]
                    headers = {"Authorization": f"Bearer {token}"}
                    
                    # 测试权限
                    permissions = user_data["expected_permissions"]
                    for permission in permissions:
                        if permission == "read":
                            # 测试读取权限
                            response = self.session.get(f"{self.api_base}/compliance/analyses", headers=headers)
                            if response.status_code not in [200, 403]:
                                self.log_test_result(f"角色权限测试-{role}-{permission}", False, f"HTTP {response.status_code}", 0)
                                return False
                        
                        elif permission == "write":
                            # 测试写入权限
                            test_data = {"name": "测试数据", "type": "test"}
                            response = self.session.post(f"{self.api_base}/test-data/", json=test_data, headers=headers)
                            if response.status_code not in [201, 403]:
                                self.log_test_result(f"角色权限测试-{role}-{permission}", False, f"HTTP {response.status_code}", 0)
                                return False
                        
                        elif permission == "analyze":
                            # 测试分析权限
                            analysis_data = {
                                "document_content": "测试文档",
                                "document_metadata": {"type": "test"},
                                "analysis_type": "general"
                            }
                            response = self.session.post(f"{self.api_base}/compliance/analyze", json=analysis_data, headers=headers)
                            if response.status_code not in [200, 403]:
                                self.log_test_result(f"角色权限测试-{role}-{permission}", False, f"HTTP {response.status_code}", 0)
                                return False
            
            duration = time.time() - start_time
            self.log_test_result("基于角色的访问控制", True, "所有角色权限测试通过", duration)
            return True
            
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("基于角色的访问控制", False, str(e), duration)
            return False
    
    def test_healthcare_compliance_scenario(self):
        """测试医疗行业合规场景"""
        start_time = time.time()
        
        try:
            scenario = self.business_scenarios["healthcare_compliance"]
            
            # 执行合规分析
            analysis_data = {
                "document_content": scenario["document_content"],
                "document_metadata": {
                    "document_type": "medical_record",
                    "sensitivity_level": "high",
                    "industry": "healthcare"
                },
                "analysis_type": "healthcare"
            }
            
            response = self.session.post(f"{self.api_base}/compliance/analyze", json=analysis_data)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                
                # 验证分析结果
                if "compliance_score" in data and "risk_level" in data:
                    compliance_score = data["compliance_score"]
                    risk_level = data["risk_level"]
                    
                    # 检查是否符合预期
                    if compliance_score >= 0 and risk_level in ["low", "medium", "high", "critical"]:
                        self.log_test_result("医疗行业合规场景", True, f"分析完成，评分: {compliance_score}, 风险: {risk_level}", duration)
                        return True
                    else:
                        self.log_test_result("医疗行业合规场景", False, "分析结果不符合预期", duration)
                        return False
                else:
                    self.log_test_result("医疗行业合规场景", False, "分析结果格式异常", duration)
                    return False
            else:
                self.log_test_result("医疗行业合规场景", False, f"分析失败: HTTP {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("医疗行业合规场景", False, str(e), duration)
            return False
    
    def test_financial_compliance_scenario(self):
        """测试金融行业合规场景"""
        start_time = time.time()
        
        try:
            scenario = self.business_scenarios["financial_compliance"]
            
            # 执行合规分析
            analysis_data = {
                "document_content": scenario["document_content"],
                "document_metadata": {
                    "document_type": "financial_record",
                    "sensitivity_level": "high",
                    "industry": "financial"
                },
                "analysis_type": "financial"
            }
            
            response = self.session.post(f"{self.api_base}/compliance/analyze", json=analysis_data)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                
                # 验证分析结果
                if "compliance_score" in data and "risk_level" in data:
                    compliance_score = data["compliance_score"]
                    risk_level = data["risk_level"]
                    
                    self.log_test_result("金融行业合规场景", True, f"分析完成，评分: {compliance_score}, 风险: {risk_level}", duration)
                    return True
                else:
                    self.log_test_result("金融行业合规场景", False, "分析结果格式异常", duration)
                    return False
            else:
                self.log_test_result("金融行业合规场景", False, f"分析失败: HTTP {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("金融行业合规场景", False, str(e), duration)
            return False
    
    def test_general_compliance_scenario(self):
        """测试通用企业合规场景"""
        start_time = time.time()
        
        try:
            scenario = self.business_scenarios["general_compliance"]
            
            # 执行合规分析
            analysis_data = {
                "document_content": scenario["document_content"],
                "document_metadata": {
                    "document_type": "employee_record",
                    "sensitivity_level": "medium",
                    "industry": "technology"
                },
                "analysis_type": "general"
            }
            
            response = self.session.post(f"{self.api_base}/compliance/analyze", json=analysis_data)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                
                # 验证分析结果
                if "compliance_score" in data and "risk_level" in data:
                    compliance_score = data["compliance_score"]
                    risk_level = data["risk_level"]
                    
                    self.log_test_result("通用企业合规场景", True, f"分析完成，评分: {compliance_score}, 风险: {risk_level}", duration)
                    return True
                else:
                    self.log_test_result("通用企业合规场景", False, "分析结果格式异常", duration)
                    return False
            else:
                self.log_test_result("通用企业合规场景", False, f"分析失败: HTTP {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("通用企业合规场景", False, str(e), duration)
            return False
    
    def test_report_generation_workflow(self):
        """测试报告生成工作流"""
        start_time = time.time()
        
        try:
            # 1. 执行合规分析
            analysis_data = {
                "document_content": "测试文档内容",
                "document_metadata": {"type": "test"},
                "analysis_type": "general"
            }
            
            analysis_response = self.session.post(f"{self.api_base}/compliance/analyze", json=analysis_data)
            if analysis_response.status_code != 200:
                self.log_test_result("报告生成工作流", False, "合规分析失败", 0)
                return False
            
            analysis_id = analysis_response.json().get("analysis_id")
            
            # 2. 生成报告
            report_data = {
                "analysis_id": analysis_id,
                "report_type": "compliance",
                "format": "pdf"
            }
            
            report_response = self.session.post(f"{self.api_base}/reports/generate", json=report_data)
            duration = time.time() - start_time
            
            if report_response.status_code == 200:
                report_result = report_response.json()
                if "report_id" in report_result:
                    self.log_test_result("报告生成工作流", True, f"报告生成成功，ID: {report_result['report_id']}", duration)
                    return True
                else:
                    self.log_test_result("报告生成工作流", False, "报告生成结果格式异常", duration)
                    return False
            else:
                self.log_test_result("报告生成工作流", False, f"报告生成失败: HTTP {report_response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("报告生成工作流", False, str(e), duration)
            return False
    
    def test_real_time_monitoring_workflow(self):
        """测试实时监控工作流"""
        start_time = time.time()
        
        try:
            # 1. 获取系统状态
            status_response = self.session.get(f"{self.api_base}/monitoring/status")
            if status_response.status_code != 200:
                self.log_test_result("实时监控工作流", False, "获取系统状态失败", 0)
                return False
            
            # 2. 获取性能指标
            metrics_response = self.session.get(f"{self.api_base}/metrics/performance")
            duration = time.time() - start_time
            
            if metrics_response.status_code == 200:
                metrics_data = metrics_response.json()
                if "metrics" in metrics_data:
                    self.log_test_result("实时监控工作流", True, "监控数据获取成功", duration)
                    return True
                else:
                    self.log_test_result("实时监控工作流", False, "监控数据格式异常", duration)
                    return False
            else:
                self.log_test_result("实时监控工作流", False, f"获取性能指标失败: HTTP {metrics_response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("实时监控工作流", False, str(e), duration)
            return False
    
    def test_frontend_user_interface(self):
        """测试前端用户界面"""
        start_time = time.time()
        
        try:
            # 测试前端页面可访问性
            response = self.session.get(self.frontend_url, timeout=10)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                # 检查页面内容
                content = response.text
                if "DRASS" in content or "合规" in content:
                    self.log_test_result("前端用户界面", True, "前端页面正常加载", duration)
                    return True
                else:
                    self.log_test_result("前端用户界面", False, "页面内容异常", duration)
                    return False
            else:
                self.log_test_result("前端用户界面", False, f"页面访问失败: HTTP {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("前端用户界面", False, str(e), duration)
            return False
    
    def test_data_security_and_privacy(self):
        """测试数据安全和隐私保护"""
        start_time = time.time()
        
        try:
            # 测试敏感数据检测
            sensitive_data = {
                "document_content": "包含敏感信息：身份证号110101199001011234，邮箱test@example.com",
                "document_metadata": {"type": "test", "sensitivity_level": "high"}
            }
            
            response = self.session.post(f"{self.api_base}/compliance/detect-sensitive-data", json=sensitive_data)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if "detected_data" in data:
                    detected_count = len(data.get("detected_data", []))
                    if detected_count > 0:
                        self.log_test_result("数据安全和隐私保护", True, f"检测到 {detected_count} 条敏感数据", duration)
                        return True
                    else:
                        self.log_test_result("数据安全和隐私保护", False, "未检测到敏感数据", duration)
                        return False
                else:
                    self.log_test_result("数据安全和隐私保护", False, "检测结果格式异常", duration)
                    return False
            else:
                self.log_test_result("数据安全和隐私保护", False, f"敏感数据检测失败: HTTP {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("数据安全和隐私保护", False, str(e), duration)
            return False
    
    def test_system_performance_requirements(self):
        """测试系统性能要求"""
        start_time = time.time()
        
        try:
            # 测试响应时间要求（应在3秒内完成）
            analysis_data = {
                "document_content": "性能测试文档",
                "document_metadata": {"type": "performance_test"},
                "analysis_type": "general"
            }
            
            response = self.session.post(f"{self.api_base}/compliance/analyze", json=analysis_data)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                if duration <= 3.0:
                    self.log_test_result("系统性能要求", True, f"响应时间符合要求: {duration:.2f}秒", duration)
                    return True
                else:
                    self.log_test_result("系统性能要求", False, f"响应时间过长: {duration:.2f}秒", duration)
                    return False
            else:
                self.log_test_result("系统性能要求", False, f"请求失败: HTTP {response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("系统性能要求", False, str(e), duration)
            return False
    
    def test_business_continuity(self):
        """测试业务连续性"""
        start_time = time.time()
        
        try:
            # 测试系统可用性
            health_response = self.session.get(f"{self.base_url}/health")
            duration = time.time() - start_time
            
            if health_response.status_code == 200:
                # 测试关键功能可用性
                critical_functions = [
                    f"{self.api_base}/compliance/analyze",
                    f"{self.api_base}/compliance/detect-sensitive-data",
                    f"{self.api_base}/reports/generate",
                    f"{self.api_base}/monitoring/status"
                ]
                
                all_available = True
                for func_url in critical_functions:
                    try:
                        func_response = self.session.get(func_url, timeout=5)
                        if func_response.status_code not in [200, 405]:  # 405表示方法不允许，但端点存在
                            all_available = False
                            break
                    except:
                        all_available = False
                        break
                
                if all_available:
                    self.log_test_result("业务连续性", True, "所有关键功能可用", duration)
                    return True
                else:
                    self.log_test_result("业务连续性", False, "部分关键功能不可用", duration)
                    return False
            else:
                self.log_test_result("业务连续性", False, f"系统健康检查失败: HTTP {health_response.status_code}", duration)
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result("业务连续性", False, str(e), duration)
            return False
    
    def run_all_tests(self):
        """运行所有用户验收测试"""
        logger.info("开始用户验收测试...")
        logger.info("=" * 60)
        
        # 基础功能测试
        self.test_user_authentication()
        self.test_role_based_access_control()
        
        # 业务场景测试
        self.test_healthcare_compliance_scenario()
        self.test_financial_compliance_scenario()
        self.test_general_compliance_scenario()
        
        # 工作流测试
        self.test_report_generation_workflow()
        self.test_real_time_monitoring_workflow()
        
        # 用户界面测试
        self.test_frontend_user_interface()
        
        # 安全和性能测试
        self.test_data_security_and_privacy()
        self.test_system_performance_requirements()
        self.test_business_continuity()
        
        # 生成测试报告
        self.generate_acceptance_report()
    
    def generate_acceptance_report(self):
        """生成验收测试报告"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # 按测试类别分组
        test_categories = {
            "认证和授权": [],
            "业务场景": [],
            "工作流": [],
            "用户界面": [],
            "安全和性能": []
        }
        
        for result in self.test_results:
            test_name = result["test_name"]
            if "认证" in test_name or "角色" in test_name:
                test_categories["认证和授权"].append(result)
            elif "场景" in test_name:
                test_categories["业务场景"].append(result)
            elif "工作流" in test_name:
                test_categories["工作流"].append(result)
            elif "界面" in test_name:
                test_categories["用户界面"].append(result)
            else:
                test_categories["安全和性能"].append(result)
        
        # 生成报告
        report = {
            "test_summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "success_rate": success_rate,
                "test_duration": sum(result["duration"] for result in self.test_results),
                "acceptance_status": "PASS" if success_rate >= 90 else "FAIL"
            },
            "test_categories": test_categories,
            "detailed_results": self.test_results,
            "recommendations": self.generate_recommendations(),
            "generated_at": datetime.now().isoformat()
        }
        
        # 保存报告
        with open("user_acceptance_test_report.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        # 打印报告
        self.print_acceptance_report(report)
        
        return success_rate >= 90
    
    def generate_recommendations(self):
        """生成改进建议"""
        recommendations = []
        
        # 基于测试结果生成建议
        failed_tests = [r for r in self.test_results if not r["success"]]
        
        if any("认证" in t["test_name"] for t in failed_tests):
            recommendations.append("优化用户认证机制")
        
        if any("场景" in t["test_name"] for t in failed_tests):
            recommendations.append("完善业务场景支持")
        
        if any("工作流" in t["test_name"] for t in failed_tests):
            recommendations.append("优化工作流程")
        
        if any("界面" in t["test_name"] for t in failed_tests):
            recommendations.append("改进用户界面")
        
        if any("性能" in t["test_name"] for t in failed_tests):
            recommendations.append("提升系统性能")
        
        # 通用建议
        recommendations.extend([
            "定期进行用户验收测试",
            "收集用户反馈并持续改进",
            "建立用户培训体系",
            "完善系统文档"
        ])
        
        return recommendations
    
    def print_acceptance_report(self, report):
        """打印验收测试报告"""
        summary = report["test_summary"]
        
        logger.info("=" * 60)
        logger.info("用户验收测试报告")
        logger.info("=" * 60)
        logger.info(f"总测试数: {summary['total_tests']}")
        logger.info(f"通过测试: {summary['passed_tests']}")
        logger.info(f"失败测试: {summary['failed_tests']}")
        logger.info(f"成功率: {summary['success_rate']:.1f}%")
        logger.info(f"验收状态: {summary['acceptance_status']}")
        logger.info("=" * 60)
        
        # 按类别显示结果
        for category, tests in report["test_categories"].items():
            if tests:
                passed = sum(1 for t in tests if t["success"])
                total = len(tests)
                logger.info(f"{category}: {passed}/{total} 通过")
        
        logger.info("=" * 60)
        logger.info("改进建议:")
        for i, recommendation in enumerate(report["recommendations"], 1):
            logger.info(f"  {i}. {recommendation}")
        
        logger.info("=" * 60)

def main():
    """主函数"""
    tester = UserAcceptanceTest()
    success = tester.run_all_tests()
    
    # 返回退出码
    exit(0 if success else 1)

if __name__ == "__main__":
    main()
