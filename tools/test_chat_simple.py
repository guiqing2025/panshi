#!/usr/bin/env python3
"""
简单测试对话模块 - 仅测试知识库读取和LLM连接
"""

import sys
import asyncio
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "services" / "main-app"))

async def test_llm_connection():
    """测试LLM连接"""
    print("=" * 60)
    print("测试: LLM服务连接")
    print("=" * 60)
    
    try:
        from app.services.llm_service_enhanced import unified_llm_service
        
        # 初始化服务
        await unified_llm_service.initialize()
        print("✅ LLM服务初始化成功")
        
        # 简单测试
        response = await unified_llm_service.generate(
            messages=[{"role": "user", "content": "你好，请用一句话介绍你自己。"}],
            max_tokens=100
        )
        
        content = response.content if hasattr(response, 'content') else str(response)
        print(f"✅ LLM响应成功")
        print(f"   回答: {content[:100]}...")
        return True
    except Exception as e:
        print(f"❌ LLM连接失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_knowledge_reader():
    """测试知识库读取"""
    print("\n" + "=" * 60)
    print("测试: 知识库文档读取")
    print("=" * 60)
    
    try:
        from app.services.knowledge_reader_service import knowledge_reader_service
        
        content = knowledge_reader_service.read_knowledge_base_documents(
            user_id="test-user-id",
            base_id="default",
            max_chars=5000
        )
        
        if content:
            print(f"✅ 知识库读取成功")
            print(f"   内容长度: {len(content)} 字符")
            print(f"   前200字符: {content[:200]}...")
            return True
        else:
            print("⚠️  知识库为空")
            return False
    except Exception as e:
        print(f"❌ 知识库读取失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("简单功能测试")
    print("=" * 60 + "\n")
    
    results = []
    
    # 测试LLM连接
    results.append(await test_llm_connection())
    
    # 测试知识库读取
    results.append(await test_knowledge_reader())
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"成功: {sum(results)}/{len(results)}")
    
    if all(results):
        print("\n✅ 基础功能正常，对话模块应该可以工作！")
    else:
        print("\n⚠️  部分功能异常，请检查配置。")

if __name__ == "__main__":
    asyncio.run(main())

