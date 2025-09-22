#!/usr/bin/env python3
"""
快速测试问答功能
"""

import requests
import json

def test_quick_question():
    """快速测试问答"""
    base_url = "http://localhost:8888"
    
    print("🚀 快速测试问答功能")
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
    
    # 测试一个非常简单的问题
    question = "你好"
    print(f"问题: {question}")
    
    try:
        response = requests.post(
            f"{base_url}/api/v1/simple-chat/ask",
            json={"question": question, "use_knowledge_base": True},
            headers=headers,
            timeout=120  # 增加超时时间到2分钟
        )
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 回答成功 ({result['response_time']:.2f}秒):")
            print(f"   回答: {result['answer']}")
            print(f"   检索文档: {result['docs_retrieved']}个")
            if result.get('sources'):
                print(f"   来源: {result['sources'][0]['filename']}")
        else:
            print(f"❌ 问答失败: {response.status_code}")
            print(f"   错误: {response.text}")
    except requests.exceptions.Timeout:
        print("❌ 问答超时（2分钟）")
    except Exception as e:
        print(f"❌ 问答失败: {e}")

if __name__ == "__main__":
    test_quick_question()
