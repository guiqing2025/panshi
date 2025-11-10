#!/usr/bin/env python3
"""
简化的LLM集成测试脚本
直接测试后端能否调用本地LLM
"""

import asyncio
import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "services" / "main-app"))

async def test_llm_service():
    """测试LLM服务"""
    print("=" * 60)
    print("测试后端LLM服务集成")
    print("=" * 60)
    print()
    
    try:
        from app.services.llm_service_enhanced import unified_llm_service
        
        print("1. 初始化LLM服务...")
        await unified_llm_service.initialize()
        print("   ✅ LLM服务初始化成功")
        print(f"   主Provider: {unified_llm_service.primary_provider}")
        print(f"   可用Providers: {list(unified_llm_service.providers.keys())}")
        print()
        
        print("2. 测试简单对话（不使用知识库）...")
        test_messages = [
            {"role": "user", "content": "你好，请简单介绍一下你自己"}
        ]
        
        print(f"   发送消息: {test_messages[0]['content']}")
        print("   等待LLM响应（可能需要一些时间）...")
        
        response = await unified_llm_service.generate(
            messages=test_messages,
            max_tokens=200,
            temperature=0.7
        )
        
        print("   ✅ LLM响应成功")
        print(f"   模型: {response.model}")
        print(f"   Provider: {response.provider}")
        print(f"   响应时间: {response.response_time:.2f}秒")
        print(f"   内容长度: {len(response.content)}字符")
        print(f"   回复内容: {response.content[:200]}...")
        print()
        
        if response.usage:
            print(f"   Token使用: {response.usage}")
        print()
        
        print("3. 测试通过chat_service调用...")
        from app.services.chat_service import chat_service
        
        chat_response = await chat_service.process_chat(
            messages=test_messages,
            conversation_id="test-conversation",
            user_id="test-user-id",
            use_knowledge_base=False,
            max_tokens=200
        )
        
        print("   ✅ chat_service调用成功")
        print(f"   回复: {chat_response['message']['content'][:200]}...")
        print()
        
        print("=" * 60)
        print("✅ 所有测试通过！")
        print("=" * 60)
        print()
        print("系统已成功配置，可以调用本地LLM（DeepSeek R1 0528）")
        print("前端可以通过 /api/v1/chat 接口正常使用")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        try:
            await unified_llm_service.close()
        except:
            pass

if __name__ == "__main__":
    result = asyncio.run(test_llm_service())
    sys.exit(0 if result else 1)

