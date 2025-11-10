#!/usr/bin/env python3
import requests
import json

# 先登录获取token
print("1. 尝试登录...")
try:
    login_resp = requests.post(
        "http://localhost:8000/api/v1/auth/login",
        data={"username": "test@example.com", "password": "test123"},
        timeout=10
    )
    if login_resp.status_code == 200:
        token = login_resp.json()["access_token"]
        print(f"✅ 登录成功，token: {token[:30]}...")
    else:
        print(f"⚠️  登录失败: {login_resp.status_code}")
        print("提示: 需要先注册账号")
        token = None
except Exception as e:
    print(f"❌ 登录异常: {e}")
    token = None

# 如果有token，测试聊天
if token:
    print("\n2. 测试聊天API...")
    try:
        chat_resp = requests.post(
            "http://localhost:8000/api/v1/chat",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}"
            },
            json={
                "messages": [{"role": "user", "content": "你好"}],
                "use_knowledge_base": False
            },
            timeout=60
        )
        if chat_resp.status_code == 200:
            data = chat_resp.json()
            print("✅ 聊天API调用成功")
            print(f"响应: {data.get('message', {}).get('content', '')[:200]}")
        else:
            print(f"❌ 聊天API失败: {chat_resp.status_code}")
            print(f"错误: {chat_resp.text}")
    except Exception as e:
        print(f"❌ 聊天API异常: {e}")
        import traceback
        traceback.print_exc()
else:
    print("\n⚠️  无法测试聊天API（需要token）")
