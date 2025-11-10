#!/usr/bin/env python3
"""直接测试LLM合并模式（模拟API调用）"""

import asyncio
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'services', 'main-app'))

async def test_llm_combine_direct():
    """直接测试LLM合并模式"""
    print("=" * 60)
    print("直接测试LLM合并模式")
    print("=" * 60)
    
    try:
        # 导入服务
        from app.services.simple_document_analysis_service import simple_document_analysis_service
        from app.core.config import settings
        
        # 检查合并模式是否启用
        combine_enabled = getattr(settings, 'LLM_COMBINE_ENABLED', False)
        combine_strategy = getattr(settings, 'LLM_COMBINE_STRATEGY', 'summarize')
        combine_providers = getattr(settings, 'LLM_COMBINE_PROVIDERS', [])
        
        print(f"\n1. 检查合并模式配置:")
        print(f"   LLM_COMBINE_ENABLED: {combine_enabled}")
        print(f"   LLM_COMBINE_STRATEGY: {combine_strategy}")
        print(f"   LLM_COMBINE_PROVIDERS: {combine_providers}")
        
        if not combine_enabled:
            print(f"\n⚠️  合并模式未启用！")
            print(f"   请运行: ./enable-llm-combine.sh")
            return
        
        # 初始化服务
        print(f"\n2. 初始化服务...")
        await simple_document_analysis_service.initialize()
        print(f"   ✅ 服务初始化完成")
        
        # 测试问题
        question = "请简单介绍一下数据合规的基本概念，大约500字即可。"
        print(f"\n3. 测试问题:")
        print(f"   {question}")
        
        # 调用分析服务
        print(f"\n4. 调用分析服务（合并模式）...")
        import time
        start_time = time.time()
        
        result = await simple_document_analysis_service.analyze_documents(
            question=question,
            user_id="test-user-id"
        )
        
        elapsed_time = time.time() - start_time
        
        # 检查结果
        answer = result.get("answer", "")
        answer_length = len(answer)
        
        print(f"\n✅ 请求成功！")
        print(f"   耗时: {elapsed_time:.2f} 秒")
        print(f"   回答长度: {answer_length} 字符")
        print(f"   已分析文档数: {result.get('docs_analyzed', 0)}")
        
        # 检查是否达到5000字
        if answer_length >= 5000:
            print(f"   ✅ 回答长度达到要求（>=5000字）")
        else:
            print(f"   ⚠️  回答长度不足5000字（当前: {answer_length}字）")
        
        # 检查是否包含emoji
        import re
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"
            "\U0001F300-\U0001F5FF"
            "\U0001F680-\U0001F6FF"
            "]+",
            flags=re.UNICODE
        )
        if emoji_pattern.search(answer):
            print(f"   ⚠️  回答中包含emoji")
        else:
            print(f"   ✅ 回答中没有emoji")
        
        # 检查是否包含无效标记
        if answer.strip() in ["", "## 0", "###<>", "##", "###"]:
            print(f"   ❌ 回答内容无效（可能是截断）")
        else:
            print(f"   ✅ 回答内容有效")
        
        # 显示回答预览
        print(f"\n5. 回答预览（前500字符）:")
        print("-" * 60)
        print(answer[:500])
        print("-" * 60)
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_llm_combine_direct())
