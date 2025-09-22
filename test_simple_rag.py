#!/usr/bin/env python3
"""
测试简化的RAG问答系统
"""

import asyncio
import httpx
import json
import time

# 测试配置
API_BASE = "http://localhost:8888"
TEST_QUESTIONS = [
    "什么是数据合规？",
    "数据保护的基本原则有哪些？",
    "如何确保数据安全？",
    "GDPR的主要要求是什么？",
    "数据泄露应该如何处理？"
]

async def test_simple_rag():
    """测试简化的RAG系统"""
    print("🚀 开始测试简化的RAG问答系统")
    print("=" * 50)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # 1. 检查API健康状态
        print("1. 检查API健康状态...")
        try:
            response = await client.get(f"{API_BASE}/health")
            if response.status_code == 200:
                health_data = response.json()
                print(f"✅ API状态: {health_data['status']}")
                print(f"   向量存储: {health_data['services']['vector_store']['status']}")
                print(f"   LLM服务: {health_data['services']['llm']['status']}")
            else:
                print(f"❌ API健康检查失败: {response.status_code}")
                return
        except Exception as e:
            print(f"❌ API连接失败: {e}")
            return
        
        # 2. 获取知识库统计信息
        print("\n2. 获取知识库统计信息...")
        try:
            response = await client.get(f"{API_BASE}/api/v1/simple-chat/knowledge-base/stats")
            if response.status_code == 200:
                stats = response.json()
                print(f"✅ 知识库状态: {stats.get('status', 'unknown')}")
                print(f"   文档数量: {stats.get('document_count', 'unknown')}")
                print(f"   集合名称: {stats.get('collection_name', 'unknown')}")
                print(f"   嵌入模型: {stats.get('embedding_model', 'unknown')}")
            else:
                print(f"❌ 获取知识库统计失败: {response.status_code}")
        except Exception as e:
            print(f"❌ 获取知识库统计失败: {e}")
        
        # 3. 测试文档搜索
        print("\n3. 测试文档搜索...")
        try:
            search_query = "数据合规"
            response = await client.post(
                f"{API_BASE}/api/v1/simple-chat/search",
                json={"question": search_query, "use_knowledge_base": True}
            )
            if response.status_code == 200:
                search_data = response.json()
                print(f"✅ 搜索查询: {search_data['query']}")
                print(f"   找到文档: {search_data['total_found']}个")
                for i, result in enumerate(search_data['results'][:2]):  # 只显示前2个
                    print(f"   文档{i+1}: {result['filename']} (相似度: {result['score']:.3f})")
            else:
                print(f"❌ 文档搜索失败: {response.status_code}")
        except Exception as e:
            print(f"❌ 文档搜索失败: {e}")
        
        # 4. 测试问答功能
        print("\n4. 测试问答功能...")
        for i, question in enumerate(TEST_QUESTIONS, 1):
            print(f"\n问题 {i}: {question}")
            try:
                start_time = time.time()
                response = await client.post(
                    f"{API_BASE}/api/v1/simple-chat/ask",
                    json={"question": question, "use_knowledge_base": True}
                )
                end_time = time.time()
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ 回答 ({data['response_time']:.2f}秒):")
                    print(f"   {data['answer'][:200]}{'...' if len(data['answer']) > 200 else ''}")
                    print(f"   检索文档: {data['docs_retrieved']}个")
                    if data['sources']:
                        print(f"   来源: {data['sources'][0]['filename']}")
                else:
                    print(f"❌ 问答失败: {response.status_code}")
                    print(f"   错误: {response.text}")
            except Exception as e:
                print(f"❌ 问答失败: {e}")
        
        print("\n" + "=" * 50)
        print("🎉 测试完成！")

if __name__ == "__main__":
    asyncio.run(test_simple_rag())