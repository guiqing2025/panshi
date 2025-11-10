#!/usr/bin/env python3
"""
测试对话模块功能
"""

import sys
import asyncio
import json
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "services" / "main-app"))

from app.services.chat_service import chat_service
from app.services.knowledge_reader_service import knowledge_reader_service
from app.core.logging import get_logger

logger = get_logger(__name__)

async def test_knowledge_reader():
    """测试知识库读取功能"""
    print("=" * 60)
    print("测试1: 知识库文档读取")
    print("=" * 60)
    
    user_id = "test-user-id"
    base_id = "default"
    
    # 读取知识库内容
    content = knowledge_reader_service.read_knowledge_base_documents(
        user_id=user_id,
        base_id=base_id,
        max_chars=10000  # 限制为10000字符用于测试
    )
    
    if content:
        print(f"✅ 成功读取知识库文档")
        print(f"   内容长度: {len(content)} 字符")
        print(f"   前500字符预览:")
        print("-" * 60)
        print(content[:500])
        print("-" * 60)
        return True
    else:
        print("❌ 知识库为空或读取失败")
        return False

async def test_chat_without_knowledge():
    """测试不使用知识库的对话"""
    print("\n" + "=" * 60)
    print("测试2: 不使用知识库的对话")
    print("=" * 60)
    
    messages = [
        {
            "role": "user",
            "content": "你好，请简单介绍一下你自己。"
        }
    ]
    
    try:
        result = await chat_service.process_chat(
            messages=messages,
            conversation_id="test-conv-1",
            user_id="test-user-id",
            use_knowledge_base=False,
            max_tokens=500
        )
        
        print("✅ 对话成功")
        print(f"   回答: {result['message']['content'][:200]}...")
        print(f"   来源数量: {len(result.get('sources', []))}")
        return True
    except Exception as e:
        print(f"❌ 对话失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_chat_with_knowledge():
    """测试使用知识库的对话"""
    print("\n" + "=" * 60)
    print("测试3: 使用知识库的对话")
    print("=" * 60)
    
    messages = [
        {
            "role": "user",
            "content": "请介绍一下金融行业网络安全等级保护实施指引中关于审计指引的主要内容。"
        }
    ]
    
    try:
        result = await chat_service.process_chat(
            messages=messages,
            conversation_id="test-conv-2",
            user_id="test-user-id",
            use_knowledge_base=True,
            knowledge_base_id="default",
            max_tokens=2000
        )
        
        print("✅ 对话成功")
        print(f"   回答长度: {len(result['message']['content'])} 字符")
        print(f"   回答预览:")
        print("-" * 60)
        print(result['message']['content'][:500])
        print("-" * 60)
        print(f"   来源数量: {len(result.get('sources', []))}")
        if result.get('sources'):
            print("   来源文档:")
            for i, source in enumerate(result['sources'][:3], 1):
                print(f"     {i}. {source.get('document_name', '未知')}")
        return True
    except Exception as e:
        print(f"❌ 对话失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("开始测试对话模块功能")
    print("=" * 60 + "\n")
    
    # 检查chat_service是否可用
    print("✅ Chat service 已导入\n")
    
    results = []
    
    # 测试1: 知识库读取
    results.append(await test_knowledge_reader())
    
    # 测试2: 不使用知识库的对话
    results.append(await test_chat_without_knowledge())
    
    # 测试3: 使用知识库的对话
    results.append(await test_chat_with_knowledge())
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"总测试数: {len(results)}")
    print(f"成功: {sum(results)}")
    print(f"失败: {len(results) - sum(results)}")
    
    if all(results):
        print("\n✅ 所有测试通过！对话模块功能正常。")
    else:
        print("\n⚠️  部分测试失败，请检查配置和日志。")

if __name__ == "__main__":
    asyncio.run(main())

