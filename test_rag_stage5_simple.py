#!/usr/bin/env python3
"""
RAG第五阶段 - 简化测试套件
测试核心功能：VLLM服务、嵌入服务、重排序服务、ChromaDB
"""

import json
import time
import requests
import sys
import os

def test_vllm_service():
    """测试VLLM服务"""
    print("🔍 测试VLLM服务...")
    try:
        response = requests.post(
            "http://localhost:8001/v1/chat/completions",
            headers={
                "Authorization": "Bearer 123456",
                "Content-Type": "application/json"
            },
            json={
                "model": "vllm",
                "messages": [{"role": "user", "content": "你好"}],
                "max_tokens": 50
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            result = {
                "status": "success",
                "response_time": response.elapsed.total_seconds(),
                "has_response": len(data.get("choices", [])) > 0
            }
            print(f"✅ VLLM服务测试通过，响应时间: {result['response_time']:.3f}秒")
        else:
            result = {"status": "failed", "error": f"HTTP {response.status_code}"}
            print(f"❌ VLLM服务测试失败: {result['error']}")
    except Exception as e:
        result = {"status": "error", "error": str(e)}
        print(f"💥 VLLM服务测试错误: {result['error']}")
    
    return result

def test_embedding_service():
    """测试嵌入服务"""
    print("🔍 测试嵌入服务...")
    try:
        response = requests.post(
            "http://localhost:8010/v1/embeddings",
            headers={
                "Authorization": "Bearer 123456",
                "Content-Type": "application/json"
            },
            json={
                "model": "Qwen3-Embedding-8B",
                "input": "测试文本"
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            embedding = data.get("data", [{}])[0].get("embedding", [])
            result = {
                "status": "success",
                "response_time": response.elapsed.total_seconds(),
                "embedding_dimension": len(embedding)
            }
            print(f"✅ 嵌入服务测试通过，向量维度: {result['embedding_dimension']}")
        else:
            result = {"status": "failed", "error": f"HTTP {response.status_code}"}
            print(f"❌ 嵌入服务测试失败: {result['error']}")
    except Exception as e:
        result = {"status": "error", "error": str(e)}
        print(f"💥 嵌入服务测试错误: {result['error']}")
    
    return result

def test_reranking_service():
    """测试重排序服务"""
    print("🔍 测试重排序服务...")
    try:
        response = requests.post(
            "http://localhost:8012/v1/rerank",
            headers={
                "Authorization": "Bearer 123456",
                "Content-Type": "application/json"
            },
            json={
                "model": "Qwen3-Reranker-8B",
                "query": "测试查询",
                "documents": ["文档1", "文档2", "文档3"]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])
            result = {
                "status": "success",
                "response_time": response.elapsed.total_seconds(),
                "reranked_count": len(results)
            }
            print(f"✅ 重排序服务测试通过，重排序结果: {result['reranked_count']}")
        else:
            result = {"status": "failed", "error": f"HTTP {response.status_code}"}
            print(f"❌ 重排序服务测试失败: {result['error']}")
    except Exception as e:
        result = {"status": "error", "error": str(e)}
        print(f"💥 重排序服务测试错误: {result['error']}")
    
    return result

def test_chromadb_service():
    """测试ChromaDB服务"""
    print("🔍 测试ChromaDB服务...")
    try:
        response = requests.get(
            "http://localhost:8005/api/v1/heartbeat",
            timeout=10
        )
        
        if response.status_code == 200:
            result = {
                "status": "success",
                "response_time": response.elapsed.total_seconds()
            }
            print(f"✅ ChromaDB服务测试通过，响应时间: {result['response_time']:.3f}秒")
        else:
            result = {"status": "failed", "error": f"HTTP {response.status_code}"}
            print(f"❌ ChromaDB服务测试失败: {result['error']}")
    except Exception as e:
        result = {"status": "error", "error": str(e)}
        print(f"💥 ChromaDB服务测试错误: {result['error']}")
    
    return result

def test_backend_api():
    """测试后端API"""
    print("🔍 测试后端API...")
    try:
        response = requests.get(
            "http://localhost:8888/health",
            timeout=10
        )
        
        if response.status_code == 200:
            result = {
                "status": "success",
                "response_time": response.elapsed.total_seconds()
            }
            print(f"✅ 后端API测试通过，响应时间: {result['response_time']:.3f}秒")
        else:
            result = {"status": "failed", "error": f"HTTP {response.status_code}"}
            print(f"❌ 后端API测试失败: {result['error']}")
    except Exception as e:
        result = {"status": "error", "error": str(e)}
        print(f"💥 后端API测试错误: {result['error']}")
    
    return result

def main():
    """主函数"""
    print("🧪 开始运行RAG第五阶段简化测试...")
    print("=" * 60)
    
    start_time = time.time()
    
    # 运行所有测试
    tests = [
        ("VLLM服务", test_vllm_service),
        ("嵌入服务", test_embedding_service),
        ("重排序服务", test_reranking_service),
        ("ChromaDB服务", test_chromadb_service),
        ("后端API", test_backend_api)
    ]
    
    results = []
    for test_name, test_func in tests:
        result = test_func()
        results.append({
            "test": test_name,
            "result": result
        })
    
    end_time = time.time()
    total_time = end_time - start_time
    
    # 统计结果
    total_tests = len(results)
    successful_tests = sum(1 for r in results if r["result"]["status"] == "success")
    failed_tests = sum(1 for r in results if r["result"]["status"] == "failed")
    error_tests = sum(1 for r in results if r["result"]["status"] == "error")
    success_rate = (successful_tests / total_tests * 100) if total_tests > 0 else 0
    
    print("\n" + "=" * 60)
    print("📊 简化测试结果统计:")
    print(f"总测试数: {total_tests}")
    print(f"通过测试: {successful_tests}")
    print(f"失败测试: {failed_tests}")
    print(f"错误测试: {error_tests}")
    print(f"成功率: {success_rate:.1f}%")
    print(f"总耗时: {total_time:.2f}秒")
    
    # 详细结果
    print("\n📋 详细测试结果:")
    for result in results:
        test_name = result["test"]
        result_data = result["result"]
        status_icon = "✅" if result_data["status"] == "success" else "❌" if result_data["status"] == "failed" else "💥"
        print(f"{status_icon} {test_name}: {result_data['status']}")
        if "error" in result_data:
            print(f"   错误: {result_data['error']}")
    
    # 保存结果
    test_summary = {
        "total_tests": total_tests,
        "successful": successful_tests,
        "failed": failed_tests,
        "errors": error_tests,
        "success_rate": success_rate,
        "total_time": total_time,
        "test_results": results
    }
    
    with open("/home/qwkj/drass/rag_stage5_simple_test_results.json", "w", encoding="utf-8") as f:
        json.dump(test_summary, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 测试结果已保存到: rag_stage5_simple_test_results.json")
    
    return test_summary

if __name__ == "__main__":
    main()
