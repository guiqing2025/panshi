#!/usr/bin/env python3
"""
测试简单问答功能
"""

import requests
import json

def test_simple_question():
    """测试简单问答"""
    base_url = "http://localhost:8888"
    
    print("🚀 测试简单问答功能")
    print("=" * 40)
    
    # 1. 登录获取token
    print("1. 登录获取token...")
    try:
        login_data = {
            "username": "ragtest@example.com",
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
        print(f"❌ 登录失败: {e}")
        return
    
    # 2. 测试简单问答
    print("\n2. 测试简单问答...")
    headers = {"Authorization": f"Bearer {access_token}"}
    
    questions = [
        "什么是数据合规？",
        "数据保护的基本原则",
        "如何确保数据安全"
    ]
    
    for i, question in enumerate(questions, 1):
        print(f"\n问题 {i}: {question}")
        try:
            response = requests.post(
                f"{base_url}/api/v1/simple-chat/ask",
                json={"question": question, "use_knowledge_base": True},
                headers=headers,
                timeout=60  # 增加超时时间
            )
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 回答 ({result['response_time']:.2f}秒):")
                print(f"   {result['answer'][:150]}...")
                print(f"   检索文档: {result['docs_retrieved']}个")
            else:
                print(f"❌ 问答失败: {response.status_code} - {response.text}")
        except requests.exceptions.Timeout:
            print("❌ 问答超时")
        except Exception as e:
            print(f"❌ 问答失败: {e}")

if __name__ == "__main__":
    test_simple_question()
