#!/usr/bin/env python3
"""
最终测试 - 验证完整的RAG系统
"""

import requests
import json

def final_test():
    """最终测试"""
    base_url = "http://localhost:8888"
    
    print("🎯 最终测试 - 验证完整的RAG系统")
    print("=" * 50)
    
    # 1. 检查API健康状态
    print("1. 检查API健康状态...")
    try:
        response = requests.get(f"{base_url}/health", timeout=10)
        if response.status_code == 200:
            health = response.json()
            print(f"✅ API状态: {health['status']}")
            print(f"   向量存储: {health['services']['vector_store']['status']}")
            print(f"   LLM服务: {health['services']['llm']['status']}")
        else:
            print(f"❌ API健康检查失败: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ API连接失败: {e}")
        return
    
    # 2. 注册和登录
    print("\n2. 用户认证...")
    try:
        # 注册用户
        register_data = {
            "email": "finaltest@example.com",
            "password": "test123456",
            "name": "Final Test User"
        }
        response = requests.post(
            f"{base_url}/api/v1/auth/register",
            json=register_data,
            timeout=10
        )
        if response.status_code == 200:
            print("✅ 用户注册成功")
        elif "already exists" in response.text:
            print("✅ 用户已存在")
        
        # 登录
        login_data = {
            "username": "finaltest@example.com",
            "password": "test123456"
        }
        response = requests.post(
            f"{base_url}/api/v1/auth/login",
            data=login_data,
            timeout=10
        )
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data["access_token"]
            print("✅ 登录成功")
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ 认证失败: {e}")
        return
    
    # 3. 测试知识库统计
    print("\n3. 知识库统计...")
    headers = {"Authorization": f"Bearer {access_token}"}
    try:
        response = requests.get(
            f"{base_url}/api/v1/simple-chat/knowledge-base/stats",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ 知识库状态: {stats['status']}")
            print(f"   文档数量: {stats['document_count']}")
            print(f"   集合名称: {stats['collection_name']}")
        else:
            print(f"❌ 知识库统计失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 知识库统计失败: {e}")
    
    # 4. 测试文档搜索
    print("\n4. 文档搜索测试...")
    try:
        response = requests.post(
            f"{base_url}/api/v1/simple-chat/search",
            json={"question": "数据合规", "use_knowledge_base": True},
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            search_data = response.json()
            print(f"✅ 搜索成功: 找到 {search_data['total_found']} 个文档")
            for i, result in enumerate(search_data['results'][:2]):
                print(f"   文档{i+1}: {result['filename']} (相似度: {result['score']:.3f})")
        else:
            print(f"❌ 文档搜索失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 文档搜索失败: {e}")
    
    # 5. 测试问答功能
    print("\n5. 问答功能测试...")
    test_questions = [
        "什么是数据合规？",
        "数据保护的基本原则有哪些？"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n问题 {i}: {question}")
        try:
            response = requests.post(
                f"{base_url}/api/v1/simple-chat/ask",
                json={"question": question, "use_knowledge_base": True},
                headers=headers,
                timeout=120  # 2分钟超时
            )
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 回答成功 ({result['response_time']:.2f}秒):")
                print(f"   回答: {result['answer'][:100]}...")
                print(f"   检索文档: {result['docs_retrieved']}个")
                
                # 检查是否还有 [object Object] 问题
                if '[object Object]' in result['answer']:
                    print("❌ 仍然存在 [object Object] 问题")
                else:
                    print("✅ 回答格式正常")
            else:
                print(f"❌ 问答失败: {response.status_code}")
                print(f"   错误: {response.text}")
        except requests.exceptions.Timeout:
            print("❌ 问答超时")
        except Exception as e:
            print(f"❌ 问答失败: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 最终测试完成！")

if __name__ == "__main__":
    final_test()
