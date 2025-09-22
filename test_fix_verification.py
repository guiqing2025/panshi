#!/usr/bin/env python3
"""
验证修复是否生效
"""

import requests
import json

def test_fix_verification():
    """验证修复"""
    base_url = "http://localhost:8888"
    
    print("🔧 验证修复是否生效")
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
    
    # 2. 测试问答
    print("\n2. 测试问答...")
    headers = {"Authorization": f"Bearer {access_token}"}
    
    question = "你好"
    print(f"问题: {question}")
    
    try:
        response = requests.post(
            f"{base_url}/api/v1/simple-chat/ask",
            json={"question": question, "use_knowledge_base": True},
            headers=headers,
            timeout=60
        )
        print(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 回答成功:")
            print(f"   回答内容: {result['answer']}")
            print(f"   回答类型: {type(result['answer'])}")
            print(f"   响应时间: {result['response_time']:.2f}秒")
            print(f"   检索文档: {result['docs_retrieved']}个")
            
            # 检查回答是否还是 [object Object]
            if result['answer'] == '[object Object]' or 'object Object' in str(result['answer']):
                print("❌ 修复未生效，仍然返回 [object Object]")
            else:
                print("✅ 修复生效，返回正常文本")
        else:
            print(f"❌ 问答失败: {response.status_code}")
            print(f"   错误: {response.text}")
    except requests.exceptions.Timeout:
        print("❌ 问答超时")
    except Exception as e:
        print(f"❌ 问答失败: {e}")

if __name__ == "__main__":
    test_fix_verification()
