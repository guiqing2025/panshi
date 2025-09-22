#!/usr/bin/env python3
"""
测试嵌入服务连接和功能
"""

import requests
import json
import time
from typing import List, Dict, Any

class EmbeddingServiceTester:
    def __init__(self, base_url: str = "http://localhost:8010", api_key: str = "123456"):
        self.base_url = base_url
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def test_single_embedding(self, text: str) -> Dict[str, Any]:
        """测试单个文本的向量化"""
        print(f"测试单个文本向量化: '{text}'")
        
        payload = {
            "model": "Qwen3-Embedding-8B",
            "input": text
        }
        
        start_time = time.time()
        response = requests.post(f"{self.base_url}/v1/embeddings", 
                               headers=self.headers, 
                               json=payload)
        end_time = time.time()
        
        if response.status_code == 200:
            data = response.json()
            embedding = data["data"][0]["embedding"]
            print(f"✅ 成功 - 向量维度: {len(embedding)}, 响应时间: {end_time - start_time:.3f}秒")
            return {
                "success": True,
                "dimension": len(embedding),
                "response_time": end_time - start_time,
                "embedding": embedding[:5]  # 只显示前5个值
            }
        else:
            print(f"❌ 失败 - 状态码: {response.status_code}, 错误: {response.text}")
            return {"success": False, "error": response.text}
    
    def test_batch_embedding(self, texts: List[str]) -> Dict[str, Any]:
        """测试批量文本向量化"""
        print(f"测试批量文本向量化: {len(texts)}个文本")
        
        payload = {
            "model": "Qwen3-Embedding-8B",
            "input": texts
        }
        
        start_time = time.time()
        response = requests.post(f"{self.base_url}/v1/embeddings", 
                               headers=self.headers, 
                               json=payload)
        end_time = time.time()
        
        if response.status_code == 200:
            data = response.json()
            embeddings = data["data"]
            print(f"✅ 成功 - 处理了{len(embeddings)}个文本, 响应时间: {end_time - start_time:.3f}秒")
            return {
                "success": True,
                "count": len(embeddings),
                "response_time": end_time - start_time,
                "dimensions": [len(emb["embedding"]) for emb in embeddings]
            }
        else:
            print(f"❌ 失败 - 状态码: {response.status_code}, 错误: {response.text}")
            return {"success": False, "error": response.text}
    
    def test_vector_consistency(self, text: str, num_tests: int = 3) -> Dict[str, Any]:
        """测试向量一致性"""
        print(f"测试向量一致性: '{text}' (测试{num_tests}次)")
        
        embeddings = []
        for i in range(num_tests):
            result = self.test_single_embedding(text)
            if result["success"]:
                embeddings.append(result["embedding"])
            else:
                return {"success": False, "error": "向量化失败"}
        
        # 检查向量是否一致
        first_embedding = embeddings[0]
        consistent = all(emb == first_embedding for emb in embeddings)
        
        if consistent:
            print("✅ 向量一致性测试通过")
            return {"success": True, "consistent": True}
        else:
            print("❌ 向量一致性测试失败")
            return {"success": True, "consistent": False}
    
    def test_performance(self, texts: List[str]) -> Dict[str, Any]:
        """测试性能"""
        print(f"性能测试: {len(texts)}个文本")
        
        start_time = time.time()
        result = self.test_batch_embedding(texts)
        end_time = time.time()
        
        if result["success"]:
            total_time = end_time - start_time
            texts_per_second = len(texts) / total_time
            print(f"✅ 性能测试完成 - 总时间: {total_time:.3f}秒, 速度: {texts_per_second:.2f}文本/秒")
            return {
                "success": True,
                "total_time": total_time,
                "texts_per_second": texts_per_second
            }
        else:
            return result

def main():
    print("=" * 60)
    print("嵌入服务连接测试")
    print("=" * 60)
    
    tester = EmbeddingServiceTester()
    
    # 测试1: 单个文本向量化
    print("\n1. 单个文本向量化测试")
    result1 = tester.test_single_embedding("测试文本向量化")
    
    # 测试2: 批量文本向量化
    print("\n2. 批量文本向量化测试")
    test_texts = [
        "数据合规管理",
        "个人信息保护",
        "GDPR合规要求",
        "数据安全措施",
        "隐私政策制定"
    ]
    result2 = tester.test_batch_embedding(test_texts)
    
    # 测试3: 向量一致性
    print("\n3. 向量一致性测试")
    result3 = tester.test_vector_consistency("一致性测试文本")
    
    # 测试4: 性能测试
    print("\n4. 性能测试")
    performance_texts = [f"性能测试文本{i}" for i in range(10)]
    result4 = tester.test_performance(performance_texts)
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    tests = [
        ("单个文本向量化", result1),
        ("批量文本向量化", result2),
        ("向量一致性", result3),
        ("性能测试", result4)
    ]
    
    passed = 0
    for test_name, result in tests:
        if result.get("success", False):
            print(f"✅ {test_name}: 通过")
            passed += 1
        else:
            print(f"❌ {test_name}: 失败")
    
    print(f"\n通过率: {passed}/{len(tests)} ({passed/len(tests)*100:.1f}%)")
    
    if passed == len(tests):
        print("🎉 所有测试通过！嵌入服务连接正常。")
    else:
        print("⚠️ 部分测试失败，需要检查嵌入服务配置。")

if __name__ == "__main__":
    main()
