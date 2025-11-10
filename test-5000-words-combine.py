#!/usr/bin/env python3
"""
测试合并模式下的5000字输出
"""
import asyncio
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'services', 'main-app'))

async def test_combine_mode():
    """测试合并模式"""
    from app.services.simple_document_analysis_service import simple_document_analysis_service
    from app.core.config import settings
    
    print("=" * 60)
    print("测试合并模式5000字输出")
    print("=" * 60)
    print()
    
    # 检查合并模式是否启用
    combine_enabled = getattr(settings, 'LLM_COMBINE_ENABLED', False)
    combine_strategy = getattr(settings, 'LLM_COMBINE_STRATEGY', 'summarize')
    
    print(f"LLM合并模式: {'已启用' if combine_enabled else '未启用'}")
    if combine_enabled:
        print(f"合并策略: {combine_strategy}")
    print()
    
    # 测试问题
    question = "请根据文档中心的内容，简要介绍数据合规的基本要求。"
    
    print(f"测试问题: {question}")
    print()
    print("开始分析...")
    print()
    
    try:
        result = await simple_document_analysis_service.analyze_documents(
            question=question,
            user_id="test-user-id"
        )
        
        answer = result.get('answer', '')
        answer_length = len(answer)
        
        print("=" * 60)
        print("测试结果")
        print("=" * 60)
        print(f"回答长度: {answer_length} 字符")
        print(f"要求长度: 5000 字符")
        print(f"是否达标: {'✅ 是' if answer_length >= 5000 else '❌ 否'}")
        print()
        print(f"分析的文档数量: {result.get('docs_analyzed', 0)}")
        print(f"响应时间: {result.get('response_time', 0):.2f} 秒")
        print()
        
        # 显示回答的前500字符
        print("回答预览（前500字符）:")
        print("-" * 60)
        print(answer[:500])
        print("-" * 60)
        print()
        
        if answer_length < 5000:
            print("⚠️ 警告: 回答长度不足5000字")
            print("可能原因:")
            print("  1. 文档内容不足")
            print("  2. LLM生成能力限制")
            print("  3. max_tokens设置过小")
            print("  4. 扩展逻辑未正确执行")
        else:
            print("✅ 回答长度达到要求")
        
        return answer_length >= 5000
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_combine_mode())
    sys.exit(0 if result else 1)

