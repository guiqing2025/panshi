#!/usr/bin/env python3
"""
直接测试简化的RAG API
"""

import requests
import json

def test_simple_api():
    """测试简化的API"""
    base_url = "http://localhost:8888"
    
    print("🚀 测试简化的RAG API")
    print("=" * 40)
    
    # 1. 测试健康检查
    try:
        response = requests.get(f"{base_url}/health", timeout=10)
        if response.status_code == 200:
            print("✅ API健康检查通过")
        else:
            print(f"❌ API健康检查失败: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ API连接失败: {e}")
        return
    
    # 2. 测试知识库统计
    try:
        response = requests.get(f"{base_url}/api/v1/simple-chat/knowledge-base/stats", timeout=10)
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ 知识库统计: {stats}")
        else:
            print(f"❌ 知识库统计失败: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ 知识库统计失败: {e}")
    
    # 3. 测试问答
    try:
        question = "什么是数据合规？"
        response = requests.post(
            f"{base_url}/api/v1/simple-chat/ask",
            json={"question": question, "use_knowledge_base": True},
            timeout=30
        )
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 问答测试成功:")
            print(f"   问题: {question}")
            print(f"   回答: {result['answer'][:100]}...")
            print(f"   响应时间: {result['response_time']:.2f}秒")
            print(f"   检索文档: {result['docs_retrieved']}个")
        else:
            print(f"❌ 问答测试失败: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ 问答测试失败: {e}")

if __name__ == "__main__":
    test_simple_api()
