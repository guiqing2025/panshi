#!/usr/bin/env python3
"""
快速RAG检索测试脚本
用于快速验证文档检索是否正常工作
"""

import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "services" / "main-app"))

from app.services.simple_rag_service import simple_rag_service


async def quick_test():
    """快速测试"""
    print("=" * 60)
    print("快速RAG检索测试")
    print("=" * 60)
    
    # 初始化
    print("\n1. 初始化服务...")
    await simple_rag_service.initialize()
    print("   ✅ 初始化完成")
    
    # 测试查询
    test_query = "JR_T_0196 多方安全计算"
    user_id = "test-user-id"
    
    print(f"\n2. 测试查询: {test_query}")
    print(f"   用户ID: {user_id}")
    
    # 测试search_documents
    print("\n3. 测试search_documents...")
    results = await simple_rag_service.search_documents(
        test_query,
        k=5,
        user_id=user_id
    )
    
    if len(results) > 0:
        print(f"   ✅ 成功检索到 {len(results)} 个文档")
        print(f"   前3个文档:")
        for i, r in enumerate(results[:3], 1):
            filename = r.get('filename', 'N/A')
            print(f"      {i}. {filename[:60]}")
    else:
        print(f"   ❌ 未检索到文档")
        return False
    
    # 测试ask_question
    print("\n4. 测试ask_question...")
    question = "JR_T_0196文档的主要内容是什么？"
    result = await simple_rag_service.ask_question(question, user_id=user_id)
    
    docs_retrieved = result.get('docs_retrieved', 0)
    if docs_retrieved > 0:
        print(f"   ✅ 成功检索到 {docs_retrieved} 个文档")
        answer = result.get('answer', '')
        print(f"   回答长度: {len(answer)} 字符")
        if len(answer) > 100:
            print(f"   回答预览: {answer[:150]}...")
        return True
    else:
        print(f"   ❌ 未检索到文档")
        if result.get('error'):
            print(f"   错误: {result.get('error')[:200]}")
        return False


if __name__ == "__main__":
    success = asyncio.run(quick_test())
    if success:
        print("\n" + "=" * 60)
        print("✅ 测试通过！文档检索功能正常。")
        print("=" * 60)
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("❌ 测试失败！请检查上述输出。")
        print("=" * 60)
        sys.exit(1)

