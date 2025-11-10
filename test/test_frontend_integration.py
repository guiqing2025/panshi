#!/usr/bin/env python3
"""
前端功能集成测试脚本
测试前端各个模块的功能和联动性
"""

import requests
import json
import time
from typing import Dict, List, Any

BASE_URL = "http://localhost:8888"
API_BASE = f"{BASE_URL}/api/v1"

class FrontendIntegrationTest:
    def __init__(self):
        self.token = None
        self.test_results = []
        
    def log_result(self, module: str, feature: str, status: str, message: str = ""):
        """记录测试结果"""
        result = {
            "module": module,
            "feature": feature,
            "status": status,
            "message": message,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.test_results.append(result)
        status_icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        print(f"{status_icon} [{module}] {feature}: {status} {message}")
    
    def login(self):
        """登录获取token"""
        try:
            # 尝试注册
            register_data = {
                "email": "test@example.com",
                "password": "testpassword123",
                "name": "测试用户"
            }
            try:
                response = requests.post(f"{API_BASE}/auth/register", json=register_data)
                # 忽略注册错误，可能用户已存在
            except:
                pass
            
            # 登录 - 使用OAuth2格式
            login_data = {
                "username": "test@example.com",  # OAuth2使用username字段
                "password": "testpassword123"
            }
            response = requests.post(
                f"{API_BASE}/auth/login",
                data=login_data,  # 使用data而不是json
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            if response.status_code == 200:
                data = response.json()
                self.token = data.get("access_token")
                self.log_result("认证", "用户登录", "PASS", "成功获取token")
                return True
            else:
                self.log_result("认证", "用户登录", "FAIL", 
                              f"登录失败: {response.status_code}, {response.text[:100]}")
                return False
        except Exception as e:
            self.log_result("认证", "用户登录", "FAIL", f"异常: {str(e)}")
            return False
    
    def get_headers(self):
        """获取认证头"""
        if self.token:
            return {"Authorization": f"Bearer {self.token}"}
        return {}
    
    def test_health_check(self):
        """测试健康检查"""
        try:
            response = requests.get(f"{BASE_URL}/health")
            if response.status_code == 200:
                data = response.json()
                services = data.get("services", {})
                self.log_result("系统", "健康检查", "PASS", 
                              f"服务状态: {data.get('status')}")
                
                # 检查各个服务
                if services.get("llm", {}).get("status") == "healthy":
                    self.log_result("系统", "LLM服务", "PASS")
                else:
                    self.log_result("系统", "LLM服务", "FAIL")
                    
                if services.get("vector_store", {}).get("status") == "healthy":
                    self.log_result("系统", "向量存储", "PASS")
                else:
                    self.log_result("系统", "向量存储", "FAIL")
                    
                if services.get("embedding", {}).get("status") == "healthy":
                    self.log_result("系统", "嵌入服务", "PASS")
                else:
                    self.log_result("系统", "嵌入服务", "FAIL")
            else:
                self.log_result("系统", "健康检查", "FAIL", f"状态码: {response.status_code}")
        except Exception as e:
            self.log_result("系统", "健康检查", "FAIL", f"异常: {str(e)}")
    
    def test_document_management(self):
        """测试文档管理功能"""
        try:
            # 获取文档列表
            response = requests.get(f"{API_BASE}/documents/", headers=self.get_headers())
            if response.status_code == 200:
                documents = response.json()
                self.log_result("文档管理", "获取文档列表", "PASS", 
                              f"文档数量: {len(documents)}")
            else:
                self.log_result("文档管理", "获取文档列表", "FAIL", 
                              f"状态码: {response.status_code}")
        except Exception as e:
            self.log_result("文档管理", "获取文档列表", "FAIL", f"异常: {str(e)}")
    
    def test_rules_management(self):
        """测试规则管理功能"""
        try:
            # 获取规则列表
            response = requests.get(f"{API_BASE}/rules", headers=self.get_headers())
            if response.status_code == 200:
                rules = response.json()
                self.log_result("规则管理", "获取规则列表", "PASS", 
                              f"规则数量: {len(rules)}")
            else:
                self.log_result("规则管理", "获取规则列表", "FAIL", 
                              f"状态码: {response.status_code}")
        except Exception as e:
            self.log_result("规则管理", "获取规则列表", "FAIL", f"异常: {str(e)}")
    
    def test_compliance_analysis(self):
        """测试合规分析功能"""
        try:
            # 获取分析历史
            response = requests.get(f"{API_BASE}/compliance/analysis", headers=self.get_headers())
            if response.status_code == 200:
                analyses = response.json()
                self.log_result("合规分析", "获取分析历史", "PASS", 
                              f"分析记录数: {len(analyses)}")
            else:
                self.log_result("合规分析", "获取分析历史", "FAIL", 
                              f"状态码: {response.status_code}")
        except Exception as e:
            self.log_result("合规分析", "获取分析历史", "FAIL", f"异常: {str(e)}")
    
    def test_legal_service(self):
        """测试法律应用服务"""
        try:
            # 测试实体提取接口
            test_text = "根据《中华人民共和国个人信息保护法》第三条规定，个人信息处理者应当遵循合法、正当、必要原则。"
            response = requests.post(
                f"{API_BASE}/legal/entities",
                json={"text": test_text},
                headers=self.get_headers()
            )
            if response.status_code == 200:
                data = response.json()
                entities = data.get("entities", [])
                self.log_result("法律应用", "实体提取", "PASS", 
                              f"提取实体数: {len(entities)}")
            else:
                self.log_result("法律应用", "实体提取", "FAIL", 
                              f"状态码: {response.status_code}")
        except Exception as e:
            self.log_result("法律应用", "实体提取", "FAIL", f"异常: {str(e)}")
    
    def test_knowledge_graph(self):
        """测试知识图谱功能"""
        try:
            # 测试图谱查询
            response = requests.get(
                f"{API_BASE}/knowledge-graph/query",
                params={"query": "个人信息保护", "limit": 10},
                headers=self.get_headers()
            )
            if response.status_code == 200:
                results = response.json()
                self.log_result("知识图谱", "图谱查询", "PASS", 
                              f"查询结果数: {len(results)}")
            else:
                self.log_result("知识图谱", "图谱查询", "FAIL", 
                              f"状态码: {response.status_code}")
        except Exception as e:
            self.log_result("知识图谱", "图谱查询", "FAIL", f"异常: {str(e)}")
    
    def test_rule_generation(self):
        """测试规则自动生成"""
        try:
            # 测试规则生成接口
            test_data = {
                "document_text": "个人信息处理应当遵循合法、正当、必要原则，不得过度收集个人信息。"
            }
            response = requests.post(
                f"{API_BASE}/rule-generation/generate",
                json=test_data,
                headers=self.get_headers()
            )
            if response.status_code == 200:
                data = response.json()
                rules = data.get("rules", [])
                self.log_result("规则生成", "规则生成", "PASS", 
                              f"生成规则数: {len(rules)}")
            else:
                self.log_result("规则生成", "规则生成", "FAIL", 
                              f"状态码: {response.status_code}")
        except Exception as e:
            self.log_result("规则生成", "规则生成", "FAIL", f"异常: {str(e)}")
    
    def test_chat_service(self):
        """测试聊天服务"""
        try:
            # 测试简单聊天
            response = requests.post(
                f"{API_BASE}/test/chat-simple",
                json={"message": "测试消息", "use_rag": True},
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            if response.status_code == 200:
                data = response.json()
                self.log_result("智能问答", "RAG问答", "PASS", 
                              f"响应状态: {data.get('status')}")
            else:
                self.log_result("智能问答", "RAG问答", "FAIL", 
                              f"状态码: {response.status_code}")
        except Exception as e:
            self.log_result("智能问答", "RAG问答", "FAIL", f"异常: {str(e)}")
    
    def test_frontend_routes(self):
        """测试前端路由"""
        routes = [
            "/documents",
            "/chat",
            "/rules",
            "/compliance",
            "/knowledge-graph",
            "/rule-generation",
            "/legal",
            "/trusted-space"
        ]
        
        for route in routes:
            try:
                response = requests.get(f"http://localhost:5173{route}", timeout=5)
                if response.status_code == 200:
                    self.log_result("前端路由", route, "PASS")
                else:
                    self.log_result("前端路由", route, "FAIL", 
                                  f"状态码: {response.status_code}")
            except Exception as e:
                self.log_result("前端路由", route, "FAIL", f"异常: {str(e)}")
    
    def run_all_tests(self):
        """运行所有测试"""
        print("=" * 60)
        print("前端功能集成测试")
        print("=" * 60)
        print()
        
        # 1. 健康检查
        self.test_health_check()
        print()
        
        # 2. 登录
        if self.login():
            print()
            
            # 3. 文档管理
            self.test_document_management()
            print()
            
            # 4. 规则管理
            self.test_rules_management()
            print()
            
            # 5. 合规分析
            self.test_compliance_analysis()
            print()
            
            # 6. 法律应用服务
            self.test_legal_service()
            print()
            
            # 7. 知识图谱
            self.test_knowledge_graph()
            print()
            
            # 8. 规则生成
            self.test_rule_generation()
            print()
            
            # 9. 智能问答
            self.test_chat_service()
            print()
        
        # 10. 前端路由
        self.test_frontend_routes()
        print()
        
        # 生成测试报告
        self.generate_report()
    
    def generate_report(self):
        """生成测试报告"""
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r["status"] == "PASS")
        failed = sum(1 for r in self.test_results if r["status"] == "FAIL")
        warning = sum(1 for r in self.test_results if r["status"] == "WARNING")
        
        print("=" * 60)
        print("测试报告汇总")
        print("=" * 60)
        print(f"总测试数: {total}")
        print(f"通过: {passed} ({passed/total*100:.1f}%)")
        print(f"失败: {failed} ({failed/total*100:.1f}%)")
        print(f"警告: {warning} ({warning/total*100:.1f}%)")
        print()
        
        # 按模块分组
        modules = {}
        for result in self.test_results:
            module = result["module"]
            if module not in modules:
                modules[module] = []
            modules[module].append(result)
        
        print("按模块统计:")
        for module, results in modules.items():
            module_passed = sum(1 for r in results if r["status"] == "PASS")
            print(f"  {module}: {module_passed}/{len(results)} 通过")
        
        # 保存报告
        report_file = "/tmp/frontend_test_report.json"
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump({
                "summary": {
                    "total": total,
                    "passed": passed,
                    "failed": failed,
                    "warning": warning,
                    "pass_rate": f"{passed/total*100:.1f}%"
                },
                "results": self.test_results
            }, f, ensure_ascii=False, indent=2)
        
        print(f"\n详细报告已保存到: {report_file}")

if __name__ == "__main__":
    tester = FrontendIntegrationTest()
    tester.run_all_tests()

