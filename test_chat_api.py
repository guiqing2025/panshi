#!/usr/bin/env python3
"""
测试聊天API调用本地LLM
"""
import requests
import json
import sys

# 配置
BACKEND_URL = "http://localhost:8000"
LLM_URL = "http://localhost:8001/v1"

def test_llm_direct():
    """直接测试LLM服务"""
    print("=" * 60)
    print("测试1: 直接调用LLM服务")
    print("=" * 60)
    
    try:
        response = requests.post(
            f"{LLM_URL}/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer 123456"
            },
            json={
                "model": "vllm",
                "messages": [{"role": "user", "content": "你好"}],
                "max_tokens": 100
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ LLM服务响应成功")
            print(f"响应内容: {data.get('choices', [{}])[0].get('message', {}).get('content', '')[:200]}")
            return True
        else:
            print(f"❌ LLM服务响应失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return False
    except Exception as e:
        print(f"❌ LLM服务调用异常: {e}")
        return False

def test_backend_health():
    """测试后端健康检查"""
    print("\n" + "=" * 60)
    print("测试2: 后端健康检查")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ 后端服务正常")
            print(f"LLM服务状态: {data.get('services', {}).get('llm', {}).get('status', 'unknown')}")
            return True
        else:
            print(f"❌ 后端服务异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 后端服务连接失败: {e}")
        return False

def test_login():
    """测试登录获取token"""
    print("\n" + "=" * 60)
    print("测试3: 登录获取认证token")
    print("=" * 60)
    
    try:
        # 尝试使用测试账号登录
        response = requests.post(
            f"{BACKEND_URL}/api/v1/auth/login",
            data={
                "username": "test@example.com",
                "password": "test123"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print("✅ 登录成功")
            print(f"Token: {token[:50]}...")
            return token
        else:
            print(f"⚠️  登录失败: {response.status_code}")
            print(f"响应: {response.text}")
            print("提示: 可能需要先注册账号")
            return None
    except Exception as e:
        print(f"❌ 登录请求异常: {e}")
        return None

def test_chat_with_auth(token):
    """使用认证token测试聊天API"""
    print("\n" + "=" * 60)
    print("测试4: 使用认证token调用聊天API")
    print("=" * 60)
    
    if not token:
        print("⚠️  跳过测试（无认证token）")
        return False
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/v1/chat",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}"
            },
            json={
                "messages": [
                    {"role": "user", "content": "你好"}
                ],
                "use_knowledge_base": False
            },
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 聊天API调用成功")
            message = data.get("message", {})
            content = message.get("content", "")
            print(f"响应内容: {content[:200]}")
            return True
        else:
            print(f"❌ 聊天API调用失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 聊天API调用异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("\n" + "=" * 60)
    print("数据合规分析助手 - 聊天API测试")
    print("=" * 60 + "\n")
    
    # 测试1: 直接调用LLM
    llm_ok = test_llm_direct()
    
    # 测试2: 后端健康检查
    backend_ok = test_backend_health()
    
    # 测试3: 登录
    token = test_login()
    
    # 测试4: 使用token调用聊天API
    if token:
        chat_ok = test_chat_with_auth(token)
    else:
        chat_ok = False
        print("\n⚠️  无法测试聊天API（需要有效的认证token）")
        print("提示: 请在前端先注册/登录账号")
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"LLM服务: {'✅ 正常' if llm_ok else '❌ 异常'}")
    print(f"后端服务: {'✅ 正常' if backend_ok else '❌ 异常'}")
    print(f"认证: {'✅ 成功' if token else '⚠️  需要登录'}")
    print(f"聊天API: {'✅ 正常' if chat_ok else '❌ 异常'}")
    
    if llm_ok and backend_ok:
        print("\n✅ 基础服务正常，问题可能在于:")
        print("   1. 前端未正确传递认证token")
        print("   2. 前端请求格式不正确")
        print("   3. 浏览器缓存了旧代码")
    elif not llm_ok:
        print("\n❌ LLM服务异常，请检查vLLM服务是否正常运行")
    elif not backend_ok:
        print("\n❌ 后端服务异常，请检查后端服务是否正常运行")

if __name__ == "__main__":
    main()

