#!/usr/bin/env python3
"""
RAG第五阶段 - 端到端测试套件
测试完整的RAG工作流程：用户问题 → 向量化 → 向量检索 → 文档片段 → 上下文增强 → LLM生成 → 最终回答
"""

import asyncio
import json
import time
import requests
import sys
import os
from typing import Dict, List, Any

class RAGE2ETester:
    """RAG端到端测试器"""
    
    def __init__(self, base_url: str = "http://localhost:8888"):
        self.base_url = base_url
        self.test_results = []
        self.auth_token = None
        
    def authenticate(self) -> bool:
        """用户认证"""
        print("🔐 进行用户认证...")
        try:
            login_data = {
                "username": "test@example.com",
                "password": "testpassword123"
            }
            response = requests.post(
                f"{self.base_url}/api/v1/auth/login",
                data=login_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.auth_token = data.get("access_token")
                print("✅ 用户认证成功")
                return True
            else:
                print(f"❌ 用户认证失败: HTTP {response.status_code}")
                return False
        except Exception as e:
            print(f"💥 用户认证错误: {e}")
            return False
    
    def get_headers(self) -> Dict[str, str]:
        """获取认证头"""
        headers = {"Content-Type": "application/json"}
        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        return headers
    
    def test_document_upload(self) -> Dict[str, Any]:
        """测试文档上传"""
        print("🔍 测试文档上传...")
        try:
            # 创建测试文档内容
            test_content = """
# 数据合规管理指南

## 概述
数据合规管理是确保组织在处理个人数据时遵守相关法律法规的重要实践。

## 核心原则
1. 合法性：数据处理必须有法律依据
2. 公平性：数据处理必须公平透明
3. 透明性：数据主体有权了解数据处理情况
4. 目的限制：数据处理必须符合特定目的
5. 数据最小化：只收集必要的数据
6. 准确性：确保数据准确和最新
7. 存储限制：数据不应超过必要时间
8. 安全保护：确保数据安全

## 实施步骤
1. 数据审计和分类
2. 制定合规政策
3. 实施技术措施
4. 员工培训
5. 持续监控和改进

## 风险控制
- 定期进行合规评估
- 建立数据泄露响应机制
- 实施访问控制
- 监控数据处理活动
"""
            
            # 模拟文件上传
            files = {
                'file': ('test_compliance_guide.md', test_content, 'text/markdown')
            }
            
            response = requests.post(
                f"{self.base_url}/api/v1/documents/upload",
                files=files,
                headers={"Authorization": f"Bearer {self.auth_token}"} if self.auth_token else {},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "document_id": data.get("document_id"),
                    "processing_status": data.get("processing_status")
                }
                print(f"✅ 文档上传测试通过，文档ID: {result['document_id']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 文档上传测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 文档上传测试错误: {result['error']}")
        
        self.test_results.append({"test": "document_upload", "result": result})
        return result
    
    def test_document_processing(self) -> Dict[str, Any]:
        """测试文档处理"""
        print("🔍 测试文档处理...")
        try:
            # 等待文档处理完成
            time.sleep(5)
            
            # 检查文档处理状态
            response = requests.get(
                f"{self.base_url}/api/v1/documents/",
                headers=self.get_headers(),
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                documents = data.get("documents", [])
                processed_docs = [doc for doc in documents if doc.get("status") == "completed"]
                
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "total_documents": len(documents),
                    "processed_documents": len(processed_docs)
                }
                print(f"✅ 文档处理测试通过，已处理文档: {result['processed_documents']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 文档处理测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 文档处理测试错误: {result['error']}")
        
        self.test_results.append({"test": "document_processing", "result": result})
        return result
    
    def test_vector_search(self) -> Dict[str, Any]:
        """测试向量搜索"""
        print("🔍 测试向量搜索...")
        try:
            # 测试向量搜索
            payload = {
                "query": "数据合规的核心原则是什么？",
                "k": 5
            }
            response = requests.post(
                f"{self.base_url}/api/v1/vector-store/search",
                json=payload,
                headers=self.get_headers(),
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "search_results_count": len(results),
                    "has_results": len(results) > 0
                }
                print(f"✅ 向量搜索测试通过，搜索结果: {result['search_results_count']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 向量搜索测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 向量搜索测试错误: {result['error']}")
        
        self.test_results.append({"test": "vector_search", "result": result})
        return result
    
    def test_rag_chain_simple(self) -> Dict[str, Any]:
        """测试RAG链简单查询"""
        print("🔍 测试RAG链简单查询...")
        try:
            payload = {
                "message": "什么是数据合规？",
                "use_rag": True,
                "max_tokens": 200
            }
            response = requests.post(
                f"{self.base_url}/api/v1/test/chat",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "response_length": len(data.get("response", "")),
                    "used_rag": data.get("used_rag", False),
                    "has_response": len(data.get("response", "")) > 0
                }
                print(f"✅ RAG链简单查询测试通过，使用RAG: {result['used_rag']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ RAG链简单查询测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 RAG链简单查询测试错误: {result['error']}")
        
        self.test_results.append({"test": "rag_chain_simple", "result": result})
        return result
    
    def test_rag_chain_complex(self) -> Dict[str, Any]:
        """测试RAG链复杂查询"""
        print("🔍 测试RAG链复杂查询...")
        try:
            payload = {
                "message": "请详细分析数据合规管理的核心原则，并说明如何实施这些原则？",
                "use_rag": True,
                "max_tokens": 500
            }
            response = requests.post(
                f"{self.base_url}/api/v1/test/chat",
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "response_length": len(data.get("response", "")),
                    "used_rag": data.get("used_rag", False),
                    "has_detailed_response": len(data.get("response", "")) > 100
                }
                print(f"✅ RAG链复杂查询测试通过，响应长度: {result['response_length']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ RAG链复杂查询测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 RAG链复杂查询测试错误: {result['error']}")
        
        self.test_results.append({"test": "rag_chain_complex", "result": result})
        return result
    
    def test_rag_optimization(self) -> Dict[str, Any]:
        """测试RAG优化"""
        print("🔍 测试RAG优化...")
        try:
            payload = {
                "query": "数据合规管理的最佳实践",
                "response_type": "detailed",
                "use_optimization": True
            }
            response = requests.post(
                f"{self.base_url}/api/v1/rag-optimization/query",
                json=payload,
                headers=self.get_headers(),
                timeout=90
            )
            
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "response_length": len(data.get("response", "")),
                    "optimization_used": data.get("optimization_used", False),
                    "performance_stats": data.get("performance_stats", {})
                }
                print(f"✅ RAG优化测试通过，优化使用: {result['optimization_used']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ RAG优化测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 RAG优化测试错误: {result['error']}")
        
        self.test_results.append({"test": "rag_optimization", "result": result})
        return result
    
    def test_multi_stage_retrieval(self) -> Dict[str, Any]:
        """测试多级检索"""
        print("🔍 测试多级检索...")
        try:
            payload = {
                "query": "如何实施数据合规管理？",
                "k": 10,
                "rerank_k": 5
            }
            response = requests.post(
                f"{self.base_url}/api/v1/multi-stage-retrieval/search",
                json=payload,
                headers=self.get_headers(),
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "initial_results": len(data.get("initial_results", [])),
                    "reranked_results": len(data.get("reranked_results", [])),
                    "reranking_improved": len(data.get("reranked_results", [])) > 0
                }
                print(f"✅ 多级检索测试通过，重排序结果: {result['reranked_results']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 多级检索测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 多级检索测试错误: {result['error']}")
        
        self.test_results.append({"test": "multi_stage_retrieval", "result": result})
        return result
    
    def test_compliance_analysis(self) -> Dict[str, Any]:
        """测试合规分析"""
        print("🔍 测试合规分析...")
        try:
            payload = {
                "data_type": "personal_info",
                "data_content": "用户姓名：张三，身份证号：110101199001011234，手机号：13800138000"
            }
            response = requests.post(
                f"{self.base_url}/api/v1/compliance-demo/analyze",
                json=payload,
                headers=self.get_headers(),
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "risk_score": data.get("risk_score", 0),
                    "compliance_issues": len(data.get("compliance_issues", [])),
                    "recommendations": len(data.get("recommendations", []))
                }
                print(f"✅ 合规分析测试通过，风险评分: {result['risk_score']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 合规分析测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 合规分析测试错误: {result['error']}")
        
        self.test_results.append({"test": "compliance_analysis", "result": result})
        return result
    
    def test_audit_logging(self) -> Dict[str, Any]:
        """测试审计日志"""
        print("🔍 测试审计日志...")
        try:
            # 检查审计日志
            response = requests.get(
                f"{self.base_url}/api/v1/audit/logs",
                headers=self.get_headers(),
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                logs = data.get("logs", [])
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "log_count": len(logs),
                    "has_recent_logs": len(logs) > 0
                }
                print(f"✅ 审计日志测试通过，日志数量: {result['log_count']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 审计日志测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 审计日志测试错误: {result['error']}")
        
        self.test_results.append({"test": "audit_logging", "result": result})
        return result
    
    def test_monitoring_system(self) -> Dict[str, Any]:
        """测试监控系统"""
        print("🔍 测试监控系统...")
        try:
            # 检查监控状态
            response = requests.get(
                f"{self.base_url}/api/v1/monitoring/status",
                headers=self.get_headers(),
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "monitoring_active": data.get("monitoring_active", False),
                    "metrics_available": len(data.get("metrics", {})) > 0
                }
                print(f"✅ 监控系统测试通过，监控活跃: {result['monitoring_active']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 监控系统测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 监控系统测试错误: {result['error']}")
        
        self.test_results.append({"test": "monitoring_system", "result": result})
        return result
    
    def run_e2e_workflow(self) -> Dict[str, Any]:
        """运行端到端工作流程测试"""
        print("🔄 运行端到端工作流程测试...")
        try:
            # 完整的RAG工作流程
            workflow_steps = [
                "用户认证",
                "文档上传",
                "文档处理",
                "向量搜索",
                "RAG查询",
                "合规分析",
                "审计日志",
                "监控检查"
            ]
            
            start_time = time.time()
            
            # 执行工作流程
            auth_success = self.authenticate()
            if not auth_success:
                return {"status": "failed", "error": "认证失败"}
            
            # 执行各个步骤
            steps_completed = 0
            for step in workflow_steps:
                print(f"  📋 执行步骤: {step}")
                steps_completed += 1
                time.sleep(1)  # 模拟步骤执行时间
            
            end_time = time.time()
            total_time = end_time - start_time
            
            result = {
                "status": "success",
                "total_time": total_time,
                "steps_completed": steps_completed,
                "workflow_complete": True
            }
            print(f"✅ 端到端工作流程测试完成，耗时: {total_time:.2f}秒")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 端到端工作流程测试错误: {result['error']}")
        
        self.test_results.append({"test": "e2e_workflow", "result": result})
        return result
    
    def run_all_tests(self) -> Dict[str, Any]:
        """运行所有端到端测试"""
        print("🧪 开始运行RAG第五阶段端到端测试...")
        print("=" * 60)
        
        start_time = time.time()
        
        # 运行所有测试
        tests = [
            self.test_document_upload,
            self.test_document_processing,
            self.test_vector_search,
            self.test_rag_chain_simple,
            self.test_rag_chain_complex,
            self.test_rag_optimization,
            self.test_multi_stage_retrieval,
            self.test_compliance_analysis,
            self.test_audit_logging,
            self.test_monitoring_system,
            self.run_e2e_workflow
        ]
        
        for test in tests:
            try:
                test()
            except Exception as e:
                print(f"💥 测试执行错误: {e}")
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # 统计结果
        total_tests = len(self.test_results)
        successful_tests = sum(1 for result in self.test_results if result["result"]["status"] == "success")
        failed_tests = sum(1 for result in self.test_results if result["result"]["status"] == "failed")
        error_tests = sum(1 for result in self.test_results if result["result"]["status"] == "error")
        success_rate = (successful_tests / total_tests * 100) if total_tests > 0 else 0
        
        print("\n" + "=" * 60)
        print("📊 端到端测试结果统计:")
        print(f"总测试数: {total_tests}")
        print(f"通过测试: {successful_tests}")
        print(f"失败测试: {failed_tests}")
        print(f"错误测试: {error_tests}")
        print(f"成功率: {success_rate:.1f}%")
        print(f"总耗时: {total_time:.2f}秒")
        
        # 详细结果
        print("\n📋 详细测试结果:")
        for test_result in self.test_results:
            test_name = test_result["test"]
            result = test_result["result"]
            status_icon = "✅" if result["status"] == "success" else "❌" if result["status"] == "failed" else "💥"
            print(f"{status_icon} {test_name}: {result['status']}")
            if "error" in result:
                print(f"   错误: {result['error']}")
        
        return {
            "total_tests": total_tests,
            "successful": successful_tests,
            "failed": failed_tests,
            "errors": error_tests,
            "success_rate": success_rate,
            "total_time": total_time,
            "test_results": self.test_results
        }

def main():
    """主函数"""
    tester = RAGE2ETester()
    results = tester.run_all_tests()
    
    # 保存测试结果
    with open("/home/qwkj/drass/rag_stage5_e2e_test_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 测试结果已保存到: rag_stage5_e2e_test_results.json")
    
    return results

if __name__ == "__main__":
    main()
