#!/usr/bin/env python3
"""
测试对话API是否调用LLM
"""

import requests
import json
import sys

def test_chat_api():
    """测试对话API"""
    url = "http://localhost:8888/api/v1/chat"
    
    # 测试token（需要根据实际情况调整）
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer test-token"  # 可能需要有效的token
    }
    
    # 测试数据
    data = {
        "messages": [
            {
                "role": "user",
                "content": "你好，请简单介绍一下你自己。"
            }
        ],
        "use_knowledge_base": False,  # 先测试不使用知识库
        "max_tokens": 200
    }
    
    print("=" * 60)
    print("测试对话API")
    print("=" * 60)
    print(f"URL: {url}")
    print(f"请求数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
    print()
    
    try:
        print("发送请求...")
        response = requests.post(url, json=data, headers=headers, timeout=60)
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 请求成功")
            print(f"回答: {result.get('message', {}).get('content', '')[:200]}...")
            return True
        else:
            print(f"❌ 请求失败: {response.text}")
            return False
    except requests.exceptions.Timeout:
        print("❌ 请求超时（60秒）")
        return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

if __name__ == "__main__":
    success = test_chat_api()
    sys.exit(0 if success else 1)

