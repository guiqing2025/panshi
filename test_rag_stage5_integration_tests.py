#!/usr/bin/env python3
"""
RAG第五阶段 - 集成测试套件
测试RAG链集成、重排序服务集成、多级检索等集成功能
"""

import asyncio
import json
import time
import requests
import sys
import os
from typing import Dict, List, Any

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

class RAGIntegrationTester:
    """RAG集成测试器"""
    
    def __init__(self, base_url: str = "http://localhost:8888"):
        self.base_url = base_url
        self.test_results = []
        
    def test_api_health(self) -> Dict[str, Any]:
        """测试API健康状态"""
        print("🔍 测试API健康状态...")
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            if response.status_code == 200:
                result = {"status": "success", "response_time": response.elapsed.total_seconds()}
                print(f"✅ API健康检查通过，响应时间: {result['response_time']:.3f}秒")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ API健康检查失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 API健康检查错误: {result['error']}")
        
        self.test_results.append({"test": "api_health", "result": result})
        return result
    
    def test_llm_service(self) -> Dict[str, Any]:
        """测试LLM服务"""
        print("🔍 测试LLM服务...")
        try:
            payload = {
                "message": "你好，请简单介绍一下数据合规",
                "max_tokens": 100,
                "temperature": 0.7
            }
            response = requests.post(
                f"{self.base_url}/api/v1/test/chat",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "response_length": len(data.get("response", "")),
                    "used_rag": data.get("used_rag", False)
                }
                print(f"✅ LLM服务测试通过，响应时间: {result['response_time']:.3f}秒，使用RAG: {result['used_rag']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ LLM服务测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 LLM服务测试错误: {result['error']}")
        
        self.test_results.append({"test": "llm_service", "result": result})
        return result
    
    def test_vector_store(self) -> Dict[str, Any]:
        """测试向量存储服务"""
        print("🔍 测试向量存储服务...")
        try:
            # 测试向量存储健康检查
            response = requests.get(f"{self.base_url}/api/v1/vector-store/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "collection_count": data.get("collection_count", 0),
                    "document_count": data.get("document_count", 0)
                }
                print(f"✅ 向量存储服务测试通过，文档数: {result['document_count']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 向量存储服务测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 向量存储服务测试错误: {result['error']}")
        
        self.test_results.append({"test": "vector_store", "result": result})
        return result
    
    def test_rag_optimization(self) -> Dict[str, Any]:
        """测试RAG优化服务"""
        print("🔍 测试RAG优化服务...")
        try:
            # 测试RAG优化健康检查
            response = requests.get(f"{self.base_url}/api/v1/rag-optimization/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "optimization_enabled": data.get("optimization_enabled", False)
                }
                print(f"✅ RAG优化服务测试通过，优化启用: {result['optimization_enabled']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ RAG优化服务测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 RAG优化服务测试错误: {result['error']}")
        
        self.test_results.append({"test": "rag_optimization", "result": result})
        return result
    
    def test_reranking_service(self) -> Dict[str, Any]:
        """测试重排序服务"""
        print("🔍 测试重排序服务...")
        try:
            # 测试重排序服务健康检查
            response = requests.get(f"{self.base_url}/api/v1/reranking/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "model_available": data.get("model_available", False)
                }
                print(f"✅ 重排序服务测试通过，模型可用: {result['model_available']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 重排序服务测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 重排序服务测试错误: {result['error']}")
        
        self.test_results.append({"test": "reranking_service", "result": result})
        return result
    
    def test_multi_stage_retrieval(self) -> Dict[str, Any]:
        """测试多级检索"""
        print("🔍 测试多级检索...")
        try:
            payload = {
                "query": "数据合规管理的最佳实践",
                "k": 10,
                "rerank_k": 5
            }
            response = requests.post(
                f"{self.base_url}/api/v1/multi-stage-retrieval/search",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "initial_results": len(data.get("initial_results", [])),
                    "reranked_results": len(data.get("reranked_results", []))
                }
                print(f"✅ 多级检索测试通过，初始结果: {result['initial_results']}，重排序结果: {result['reranked_results']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 多级检索测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 多级检索测试错误: {result['error']}")
        
        self.test_results.append({"test": "multi_stage_retrieval", "result": result})
        return result
    
    def test_rag_stage3_optimization(self) -> Dict[str, Any]:
        """测试RAG第三阶段优化"""
        print("🔍 测试RAG第三阶段优化...")
        try:
            # 测试RAG第三阶段健康检查
            response = requests.get(f"{self.base_url}/api/v1/rag-stage3/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "optimization_available": data.get("optimization_available", False)
                }
                print(f"✅ RAG第三阶段优化测试通过，优化可用: {result['optimization_available']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ RAG第三阶段优化测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 RAG第三阶段优化测试错误: {result['error']}")
        
        self.test_results.append({"test": "rag_stage3_optimization", "result": result})
        return result
    
    def test_compliance_demo(self) -> Dict[str, Any]:
        """测试合规演示功能"""
        print("🔍 测试合规演示功能...")
        try:
            # 测试合规演示健康检查
            response = requests.get(f"{self.base_url}/api/v1/compliance-demo/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "demo_available": data.get("demo_available", False)
                }
                print(f"✅ 合规演示功能测试通过，演示可用: {result['demo_available']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 合规演示功能测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 合规演示功能测试错误: {result['error']}")
        
        self.test_results.append({"test": "compliance_demo", "result": result})
        return result
    
    def test_audit_logs(self) -> Dict[str, Any]:
        """测试审计日志功能"""
        print("🔍 测试审计日志功能...")
        try:
            # 测试审计日志健康检查
            response = requests.get(f"{self.base_url}/api/v1/audit/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "audit_available": data.get("audit_available", False)
                }
                print(f"✅ 审计日志功能测试通过，审计可用: {result['audit_available']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 审计日志功能测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 审计日志功能测试错误: {result['error']}")
        
        self.test_results.append({"test": "audit_logs", "result": result})
        return result
    
    def test_monitoring_system(self) -> Dict[str, Any]:
        """测试监控系统"""
        print("🔍 测试监控系统...")
        try:
            # 测试监控系统健康检查
            response = requests.get(f"{self.base_url}/api/v1/monitoring/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                result = {
                    "status": "success",
                    "response_time": response.elapsed.total_seconds(),
                    "monitoring_available": data.get("monitoring_available", False)
                }
                print(f"✅ 监控系统测试通过，监控可用: {result['monitoring_available']}")
            else:
                result = {"status": "failed", "error": f"HTTP {response.status_code}"}
                print(f"❌ 监控系统测试失败: {result['error']}")
        except Exception as e:
            result = {"status": "error", "error": str(e)}
            print(f"💥 监控系统测试错误: {result['error']}")
        
        self.test_results.append({"test": "monitoring_system", "result": result})
        return result
    
    def run_all_tests(self) -> Dict[str, Any]:
        """运行所有集成测试"""
        print("🧪 开始运行RAG第五阶段集成测试...")
        print("=" * 60)
        
        start_time = time.time()
        
        # 运行所有测试
        tests = [
            self.test_api_health,
            self.test_llm_service,
            self.test_vector_store,
            self.test_rag_optimization,
            self.test_reranking_service,
            self.test_multi_stage_retrieval,
            self.test_rag_stage3_optimization,
            self.test_compliance_demo,
            self.test_audit_logs,
            self.test_monitoring_system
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
        print("📊 集成测试结果统计:")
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
    tester = RAGIntegrationTester()
    results = tester.run_all_tests()
    
    # 保存测试结果
    with open("/home/qwkj/drass/rag_stage5_integration_test_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 测试结果已保存到: rag_stage5_integration_test_results.json")
    
    return results

if __name__ == "__main__":
    main()
