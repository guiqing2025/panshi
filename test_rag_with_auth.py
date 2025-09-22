#!/usr/bin/env python3
"""
带认证的RAG测试脚本
"""

import requests
import json

def test_rag_with_auth():
    """测试带认证的RAG系统"""
    base_url = "http://localhost:8888"
    
    print("🚀 测试带认证的RAG系统")
    print("=" * 40)
    
    # 1. 注册测试用户
    print("1. 注册测试用户...")
    try:
        register_data = {
            "email": "ragtest@example.com",
            "password": "test123456",
            "name": "RAG Test User"
        }
        response = requests.post(
            f"{base_url}/api/v1/auth/register",
            json=register_data,
            timeout=10
        )
        if response.status_code == 200:
            user_data = response.json()
            print(f"✅ 用户注册成功: {user_data['email']}")
        elif response.status_code == 400 and "already exists" in response.text:
            print("✅ 用户已存在，继续测试")
        else:
            print(f"❌ 用户注册失败: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ 用户注册失败: {e}")
    
    # 2. 登录获取token
    print("\n2. 登录获取token...")
    try:
        login_data = {
            "username": "ragtest@example.com",  # OAuth2使用username字段
            "password": "test123456"  # 注册时使用的密码
        }
        response = requests.post(
            f"{base_url}/api/v1/auth/login",
            data=login_data,  # 使用form-data
            timeout=10
        )
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data["access_token"]
            print(f"✅ 登录成功，获取token")
        else:
            print(f"❌ 登录失败: {response.status_code} - {response.text}")
            return
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return
    
    # 3. 测试知识库统计
    print("\n3. 测试知识库统计...")
    try:
        headers = {"Authorization": f"Bearer {access_token}"}
        response = requests.get(
            f"{base_url}/api/v1/simple-chat/knowledge-base/stats",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ 知识库统计: {stats}")
        else:
            print(f"❌ 知识库统计失败: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ 知识库统计失败: {e}")
    
    # 4. 测试问答
    print("\n4. 测试问答...")
    try:
        question = "什么是数据合规？"
        response = requests.post(
            f"{base_url}/api/v1/simple-chat/ask",
            json={"question": question, "use_knowledge_base": True},
            headers=headers,
            timeout=30
        )
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 问答测试成功:")
            print(f"   问题: {question}")
            print(f"   回答: {result['answer'][:200]}...")
            print(f"   响应时间: {result['response_time']:.2f}秒")
            print(f"   检索文档: {result['docs_retrieved']}个")
            if result['sources']:
                print(f"   来源: {result['sources'][0]['filename']}")
        else:
            print(f"❌ 问答测试失败: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ 问答测试失败: {e}")
    
    # 5. 测试文档搜索
    print("\n5. 测试文档搜索...")
    try:
        search_query = "数据保护"
        response = requests.post(
            f"{base_url}/api/v1/simple-chat/search",
            json={"question": search_query, "use_knowledge_base": True},
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            search_data = response.json()
            print(f"✅ 文档搜索成功:")
            print(f"   查询: {search_data['query']}")
            print(f"   找到文档: {search_data['total_found']}个")
            for i, result in enumerate(search_data['results'][:2]):
                print(f"   文档{i+1}: {result['filename']} (相似度: {result['score']:.3f})")
        else:
            print(f"❌ 文档搜索失败: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ 文档搜索失败: {e}")

if __name__ == "__main__":
    test_rag_with_auth()
