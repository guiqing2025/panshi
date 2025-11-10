#!/usr/bin/env python3
"""
直接测试vLLM服务
"""

import httpx
import asyncio

async def test_vllm():
    """测试vLLM服务"""
    base_url = "http://localhost:8001/v1"
    api_key = "123456"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # 测试模型列表
        print("测试1: 获取模型列表")
        try:
            response = await client.get(
                f"{base_url}/models",
                headers={"Authorization": f"Bearer {api_key}"}
            )
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                models = response.json()
                print(f"✅ 模型列表获取成功")
                print(f"   模型: {models}")
            else:
                print(f"❌ 失败: {response.text}")
        except Exception as e:
            print(f"❌ 错误: {e}")
        
        # 测试对话
        print("\n测试2: 发送对话请求")
        try:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "vllm",
                    "messages": [
                        {"role": "user", "content": "你好，请用一句话介绍你自己。"}
                    ],
                    "max_tokens": 100
                }
            )
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                print(f"✅ 对话成功")
                print(f"   回答: {content}")
            else:
                print(f"❌ 失败: {response.text}")
        except Exception as e:
            print(f"❌ 错误: {e}")

if __name__ == "__main__":
    asyncio.run(test_vllm())

