#!/usr/bin/env python3
"""
RAG第五阶段 - 性能测试套件
测试系统性能：响应时间、并发处理、压力测试、性能基准
"""

import asyncio
import json
import time
import requests
import threading
import concurrent.futures
import statistics
import sys
import os
from typing import Dict, List, Any, Tuple

class RAGPerformanceTester:
    """RAG性能测试器"""
    
    def __init__(self, base_url: str = "http://localhost:8888"):
        self.base_url = base_url
        self.test_results = []
        self.auth_token = None
        
    def authenticate(self) -> bool:
        """用户认证"""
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
                return True
            return False
        except Exception:
            return False
    
    def get_headers(self) -> Dict[str, str]:
        """获取认证头"""
        headers = {"Content-Type": "application/json"}
        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        return headers
    
    def test_api_response_time(self) -> Dict[str, Any]:
        """测试API响应时间"""
        print("🔍 测试API响应时间...")
        
        test_cases = [
            {"endpoint": "/health", "method": "GET", "name": "健康检查"},
            {"endpoint": "/api/v1/test/chat", "method": "POST", "name": "聊天API", "data": {"message": "你好", "max_tokens": 50}},
            {"endpoint": "/api/v1/vector-store/health", "method": "GET", "name": "向量存储健康检查"},
            {"endpoint": "/api/v1/rag-optimization/health", "method": "GET", "name": "RAG优化健康检查"},
        ]
        
        response_times = []
        results = []
        
        for test_case in test_cases:
            try:
                start_time = time.time()
                
                if test_case["method"] == "GET":
                    response = requests.get(
                        f"{self.base_url}{test_case['endpoint']}",
                        headers=self.get_headers(),
                        timeout=30
                    )
                else:
                    response = requests.post(
                        f"{self.base_url}{test_case['endpoint']}",
                        json=test_case.get("data", {}),
                        headers=self.get_headers(),
                        timeout=30
                    )
                
                end_time = time.time()
                response_time = end_time - start_time
                response_times.append(response_time)
                
                result = {
                    "name": test_case["name"],
                    "endpoint": test_case["endpoint"],
                    "status_code": response.status_code,
                    "response_time": response_time,
                    "success": response.status_code == 200
                }
                results.append(result)
                
                status_icon = "✅" if result["success"] else "❌"
                print(f"  {status_icon} {test_case['name']}: {response_time:.3f}秒")
                
            except Exception as e:
                result = {
                    "name": test_case["name"],
                    "endpoint": test_case["endpoint"],
                    "error": str(e),
                    "success": False
                }
                results.append(result)
                print(f"  💥 {test_case['name']}: 错误 - {e}")
        
        # 统计结果
        successful_tests = [r for r in results if r["success"]]
        avg_response_time = statistics.mean([r["response_time"] for r in successful_tests]) if successful_tests else 0
        max_response_time = max([r["response_time"] for r in successful_tests]) if successful_tests else 0
        min_response_time = min([r["response_time"] for r in successful_tests]) if successful_tests else 0
        
        test_result = {
            "status": "success" if len(successful_tests) > 0 else "failed",
            "total_tests": len(test_cases),
            "successful_tests": len(successful_tests),
            "avg_response_time": avg_response_time,
            "max_response_time": max_response_time,
            "min_response_time": min_response_time,
            "results": results
        }
        
        print(f"✅ API响应时间测试完成，平均响应时间: {avg_response_time:.3f}秒")
        self.test_results.append({"test": "api_response_time", "result": test_result})
        return test_result
    
    def test_concurrent_requests(self, num_requests: int = 10) -> Dict[str, Any]:
        """测试并发请求"""
        print(f"🔍 测试并发请求 ({num_requests}个请求)...")
        
        def make_request(request_id: int) -> Dict[str, Any]:
            """单个请求"""
            try:
                start_time = time.time()
                payload = {
                    "message": f"测试请求 {request_id}",
                    "max_tokens": 50
                }
                response = requests.post(
                    f"{self.base_url}/api/v1/test/chat",
                    json=payload,
                    timeout=60
                )
                end_time = time.time()
                
                return {
                    "request_id": request_id,
                    "status_code": response.status_code,
                    "response_time": end_time - start_time,
                    "success": response.status_code == 200
                }
            except Exception as e:
                return {
                    "request_id": request_id,
                    "error": str(e),
                    "success": False
                }
        
        # 并发执行请求
        start_time = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=num_requests) as executor:
            futures = [executor.submit(make_request, i) for i in range(num_requests)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        end_time = time.time()
        
        # 统计结果
        successful_requests = [r for r in results if r["success"]]
        total_time = end_time - start_time
        avg_response_time = statistics.mean([r["response_time"] for r in successful_requests]) if successful_requests else 0
        max_response_time = max([r["response_time"] for r in successful_requests]) if successful_requests else 0
        min_response_time = min([r["response_time"] for r in successful_requests]) if successful_requests else 0
        
        test_result = {
            "status": "success" if len(successful_requests) > 0 else "failed",
            "total_requests": num_requests,
            "successful_requests": len(successful_requests),
            "failed_requests": num_requests - len(successful_requests),
            "total_time": total_time,
            "avg_response_time": avg_response_time,
            "max_response_time": max_response_time,
            "min_response_time": min_response_time,
            "requests_per_second": num_requests / total_time if total_time > 0 else 0,
            "results": results
        }
        
        print(f"✅ 并发请求测试完成，成功率: {len(successful_requests)/num_requests*100:.1f}%")
        self.test_results.append({"test": "concurrent_requests", "result": test_result})
        return test_result
    
    def test_rag_performance(self) -> Dict[str, Any]:
        """测试RAG性能"""
        print("🔍 测试RAG性能...")
        
        test_queries = [
            "什么是数据合规？",
            "数据合规管理的核心原则有哪些？",
            "如何实施数据合规管理？",
            "数据合规的风险控制措施",
            "数据合规的法律法规要求"
        ]
        
        results = []
        
        for i, query in enumerate(test_queries):
            try:
                start_time = time.time()
                payload = {
                    "message": query,
                    "use_rag": True,
                    "max_tokens": 200
                }
                response = requests.post(
                    f"{self.base_url}/api/v1/test/chat",
                    json=payload,
                    timeout=120
                )
                end_time = time.time()
                
                result = {
                    "query_id": i + 1,
                    "query": query,
                    "status_code": response.status_code,
                    "response_time": end_time - start_time,
                    "success": response.status_code == 200,
                    "response_length": len(response.json().get("response", "")) if response.status_code == 200 else 0
                }
                results.append(result)
                
                status_icon = "✅" if result["success"] else "❌"
                print(f"  {status_icon} 查询 {i+1}: {result['response_time']:.3f}秒")
                
            except Exception as e:
                result = {
                    "query_id": i + 1,
                    "query": query,
                    "error": str(e),
                    "success": False
                }
                results.append(result)
                print(f"  💥 查询 {i+1}: 错误 - {e}")
        
        # 统计结果
        successful_queries = [r for r in results if r["success"]]
        avg_response_time = statistics.mean([r["response_time"] for r in successful_queries]) if successful_queries else 0
        avg_response_length = statistics.mean([r["response_length"] for r in successful_queries]) if successful_queries else 0
        
        test_result = {
            "status": "success" if len(successful_queries) > 0 else "failed",
            "total_queries": len(test_queries),
            "successful_queries": len(successful_queries),
            "avg_response_time": avg_response_time,
            "avg_response_length": avg_response_length,
            "results": results
        }
        
        print(f"✅ RAG性能测试完成，平均响应时间: {avg_response_time:.3f}秒")
        self.test_results.append({"test": "rag_performance", "result": test_result})
        return test_result
    
    def test_vector_search_performance(self) -> Dict[str, Any]:
        """测试向量搜索性能"""
        print("🔍 测试向量搜索性能...")
        
        test_queries = [
            "数据合规",
            "个人信息保护",
            "数据安全",
            "合规管理",
            "风险评估"
        ]
        
        results = []
        
        for i, query in enumerate(test_queries):
            try:
                start_time = time.time()
                payload = {
                    "query": query,
                    "k": 5
                }
                response = requests.post(
                    f"{self.base_url}/api/v1/vector-store/search",
                    json=payload,
                    headers=self.get_headers(),
                    timeout=30
                )
                end_time = time.time()
                
                result = {
                    "query_id": i + 1,
                    "query": query,
                    "status_code": response.status_code,
                    "response_time": end_time - start_time,
                    "success": response.status_code == 200,
                    "results_count": len(response.json().get("results", [])) if response.status_code == 200 else 0
                }
                results.append(result)
                
                status_icon = "✅" if result["success"] else "❌"
                print(f"  {status_icon} 搜索 {i+1}: {result['response_time']:.3f}秒")
                
            except Exception as e:
                result = {
                    "query_id": i + 1,
                    "query": query,
                    "error": str(e),
                    "success": False
                }
                results.append(result)
                print(f"  💥 搜索 {i+1}: 错误 - {e}")
        
        # 统计结果
        successful_searches = [r for r in results if r["success"]]
        avg_response_time = statistics.mean([r["response_time"] for r in successful_searches]) if successful_searches else 0
        avg_results_count = statistics.mean([r["results_count"] for r in successful_searches]) if successful_searches else 0
        
        test_result = {
            "status": "success" if len(successful_searches) > 0 else "failed",
            "total_searches": len(test_queries),
            "successful_searches": len(successful_searches),
            "avg_response_time": avg_response_time,
            "avg_results_count": avg_results_count,
            "results": results
        }
        
        print(f"✅ 向量搜索性能测试完成，平均响应时间: {avg_response_time:.3f}秒")
        self.test_results.append({"test": "vector_search_performance", "result": test_result})
        return test_result
    
    def test_memory_usage(self) -> Dict[str, Any]:
        """测试内存使用情况"""
        print("🔍 测试内存使用情况...")
        
        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            
            # 获取系统内存信息
            system_memory = psutil.virtual_memory()
            
            result = {
                "status": "success",
                "process_memory_mb": memory_info.rss / 1024 / 1024,
                "process_memory_percent": process.memory_percent(),
                "system_memory_total_gb": system_memory.total / 1024 / 1024 / 1024,
                "system_memory_available_gb": system_memory.available / 1024 / 1024 / 1024,
                "system_memory_percent": system_memory.percent
            }
            
            print(f"✅ 内存使用测试完成，进程内存: {result['process_memory_mb']:.1f}MB")
            
        except ImportError:
            result = {
                "status": "failed",
                "error": "psutil not available"
            }
            print("❌ 内存使用测试失败: psutil不可用")
        except Exception as e:
            result = {
                "status": "error",
                "error": str(e)
            }
            print(f"💥 内存使用测试错误: {e}")
        
        self.test_results.append({"test": "memory_usage", "result": result})
        return result
    
    def test_load_testing(self, duration_seconds: int = 60, requests_per_second: int = 5) -> Dict[str, Any]:
        """负载测试"""
        print(f"🔍 负载测试 ({duration_seconds}秒, {requests_per_second}请求/秒)...")
        
        def make_request() -> Dict[str, Any]:
            """单个请求"""
            try:
                start_time = time.time()
                payload = {
                    "message": "负载测试请求",
                    "max_tokens": 100
                }
                response = requests.post(
                    f"{self.base_url}/api/v1/test/chat",
                    json=payload,
                    timeout=30
                )
                end_time = time.time()
                
                return {
                    "status_code": response.status_code,
                    "response_time": end_time - start_time,
                    "success": response.status_code == 200,
                    "timestamp": time.time()
                }
            except Exception as e:
                return {
                    "error": str(e),
                    "success": False,
                    "timestamp": time.time()
                }
        
        # 执行负载测试
        start_time = time.time()
        results = []
        request_interval = 1.0 / requests_per_second
        
        while time.time() - start_time < duration_seconds:
            request_start = time.time()
            result = make_request()
            results.append(result)
            
            # 控制请求频率
            elapsed = time.time() - request_start
            if elapsed < request_interval:
                time.sleep(request_interval - elapsed)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # 统计结果
        successful_requests = [r for r in results if r["success"]]
        failed_requests = [r for r in results if not r["success"]]
        
        if successful_requests:
            response_times = [r["response_time"] for r in successful_requests]
            avg_response_time = statistics.mean(response_times)
            max_response_time = max(response_times)
            min_response_time = min(response_times)
            p95_response_time = statistics.quantiles(response_times, n=20)[18] if len(response_times) > 20 else max(response_times)
        else:
            avg_response_time = max_response_time = min_response_time = p95_response_time = 0
        
        test_result = {
            "status": "success" if len(successful_requests) > 0 else "failed",
            "duration_seconds": total_time,
            "total_requests": len(results),
            "successful_requests": len(successful_requests),
            "failed_requests": len(failed_requests),
            "requests_per_second": len(results) / total_time,
            "avg_response_time": avg_response_time,
            "max_response_time": max_response_time,
            "min_response_time": min_response_time,
            "p95_response_time": p95_response_time,
            "success_rate": len(successful_requests) / len(results) * 100 if results else 0
        }
        
        print(f"✅ 负载测试完成，成功率: {test_result['success_rate']:.1f}%")
        self.test_results.append({"test": "load_testing", "result": test_result})
        return test_result
    
    def run_all_tests(self) -> Dict[str, Any]:
        """运行所有性能测试"""
        print("🧪 开始运行RAG第五阶段性能测试...")
        print("=" * 60)
        
        start_time = time.time()
        
        # 认证
        if not self.authenticate():
            print("⚠️ 认证失败，部分测试可能无法执行")
        
        # 运行所有测试
        tests = [
            self.test_api_response_time,
            self.test_concurrent_requests,
            self.test_rag_performance,
            self.test_vector_search_performance,
            self.test_memory_usage,
            lambda: self.test_load_testing(duration_seconds=30, requests_per_second=3)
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
        print("📊 性能测试结果统计:")
        print(f"总测试数: {total_tests}")
        print(f"通过测试: {successful_tests}")
        print(f"失败测试: {failed_tests}")
        print(f"错误测试: {error_tests}")
        print(f"成功率: {success_rate:.1f}%")
        print(f"总耗时: {total_time:.2f}秒")
        
        # 性能指标汇总
        print("\n📈 性能指标汇总:")
        for test_result in self.test_results:
            test_name = test_result["test"]
            result = test_result["result"]
            if result["status"] == "success":
                if "avg_response_time" in result:
                    print(f"  {test_name}: 平均响应时间 {result['avg_response_time']:.3f}秒")
                elif "response_time" in result:
                    print(f"  {test_name}: 响应时间 {result['response_time']:.3f}秒")
        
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
    tester = RAGPerformanceTester()
    results = tester.run_all_tests()
    
    # 保存测试结果
    with open("/home/qwkj/drass/rag_stage5_performance_test_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 测试结果已保存到: rag_stage5_performance_test_results.json")
    
    return results

if __name__ == "__main__":
    main()
