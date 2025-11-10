#!/usr/bin/env python3
"""
直接测试后端聊天服务（绕过API认证）
"""
import sys
import asyncio
import os

# 添加后端路径
sys.path.insert(0, '/home/qwkj/drass/services/main-app')

async def test_chat_direct():
    """直接调用chat_service测试"""
    print("=" * 80)
    print("  直接测试后端聊天服务 - 本地LLM调用验证")
    print("=" * 80)
    
    # 导入服务
    from app.services.chat_service import chat_service
    from app.services.llm_service_enhanced import unified_llm_service
    
    print("\n步骤1: 初始化LLM服务...")
    try:
        if not unified_llm_service._initialized:
            await unified_llm_service.initialize()
        print("✅ LLM服务已初始化")
    except Exception as e:
        print(f"❌ LLM服务初始化失败: {e}")
        return
    
    print("\n步骤2: 调用聊天服务...")
    test_question = "详细介绍下银行电子凭证技术规范"
    print(f"问题: {test_question}")
    print(f"使用知识库: True")
    print(f"用户ID: test-user-id")
    
    import time
    start_time = time.time()
    
    try:
        result = await chat_service.process_chat(
            messages=[
                {"role": "user", "content": test_question}
            ],
            conversation_id="test-conversation-001",
            user_id="test-user-id",
            use_knowledge_base=True,
            knowledge_base_id="default"
        )
        
        elapsed_time = time.time() - start_time
        
        print(f"\n✅ 聊天服务调用成功（耗时: {elapsed_time:.2f}秒）")
        
        message = result.get("message", {})
        content = message.get("content", "")
        sources = result.get("sources", [])
        usage = result.get("usage", {})
        
        print(f"\n📝 回答内容:")
        print("=" * 80)
        print(content)
        print("=" * 80)
        
        print(f"\n📊 统计信息:")
        print(f"  - 回答总长度: {len(content)} 字符")
        print(f"  - 来源文档数: {len(sources)}")
        if usage:
            print(f"  - Token使用:")
            for key, value in usage.items():
                print(f"    {key}: {value}")
        
        if sources:
            print(f"\n📚 来源文档:")
            for i, source in enumerate(sources[:10], 1):
                doc_name = source.get('document_name', '未知文档')
                print(f"  {i}. {doc_name}")
        
        # 保存结果
        import json
        report = {
            "测试时间": time.strftime("%Y-%m-%d %H:%M:%S"),
            "测试问题": test_question,
            "成功": True,
            "响应时间": f"{elapsed_time:.2f}秒",
            "回答长度": len(content),
            "来源文档数": len(sources),
            "回答内容": content,
            "来源文档": [s.get('document_name') for s in sources],
            "Token使用": usage
        }
        
        report_file = f"/home/qwkj/drass/知识库聊天测试报告_直接调用_{time.strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"\n📄 测试报告已保存到: {report_file}")
        
        return True
        
    except Exception as e:
        elapsed_time = time.time() - start_time
        print(f"\n❌ 聊天服务调用失败（耗时: {elapsed_time:.2f}秒）")
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_chat_direct())




