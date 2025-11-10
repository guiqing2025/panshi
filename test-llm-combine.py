#!/usr/bin/env python3
"""
测试LLM合并功能
"""
import asyncio
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'services', 'main-app'))

from app.services.simple_document_analysis_service import simple_document_analysis_service
from app.core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_llm_combine():
    """测试LLM合并功能"""
    
    # 检查配置
    combine_enabled = getattr(settings, 'LLM_COMBINE_ENABLED', False)
    combine_strategy = getattr(settings, 'LLM_COMBINE_STRATEGY', 'summarize')
    combine_providers = getattr(settings, 'LLM_COMBINE_PROVIDERS', [])
    
    print("=" * 60)
    print("LLM合并配置检查")
    print("=" * 60)
    print(f"LLM_COMBINE_ENABLED: {combine_enabled}")
    print(f"LLM_COMBINE_STRATEGY: {combine_strategy}")
    print(f"LLM_COMBINE_PROVIDERS: {combine_providers}")
    print()
    
    # 测试问题
    question = """我是公司的数据合规员，正在进行自己企业的数据合规工作。请根据文档中心的内容，拟定数据合规审计报告，数据不涉及跨境，只是跨企业之间流转。请根据附据合规情况打分。同时从数据授权、是否遵循最小化原则等必要条件出发，并给出完整的技术层面、法律层面的数据合规方案。"""
    
    print("=" * 60)
    print("测试问题")
    print("=" * 60)
    print(question)
    print()
    
    try:
        # 调用分析服务
        print("=" * 60)
        print("开始分析...")
        print("=" * 60)
        
        result = await simple_document_analysis_service.analyze_documents(
            question=question,
            user_id="test-user-id"
        )
        
        print("=" * 60)
        print("分析结果")
        print("=" * 60)
        print(f"回答长度: {len(result.get('answer', ''))} 字符")
        print(f"分析文档数: {result.get('docs_analyzed', 0)}")
        print(f"响应时间: {result.get('response_time', 0):.2f} 秒")
        print()
        
        # 显示回答的前500字符和后500字符
        answer = result.get('answer', '')
        if answer:
            print("=" * 60)
            print("回答内容预览（前500字符）")
            print("=" * 60)
            print(answer[:500])
            print()
            
            if len(answer) > 1000:
                print("=" * 60)
                print("回答内容预览（后500字符）")
                print("=" * 60)
                print(answer[-500:])
                print()
            
            # 检查是否只包含目录
            if "目录" in answer and len(answer) < 2000:
                print("⚠️ 警告：回答可能只包含目录，内容不完整！")
                print(f"回答长度: {len(answer)} 字符")
            
            # 检查是否包含"篇幅限制"等提示
            if "篇幅限制" in answer or "由于篇幅限制" in answer:
                print("⚠️ 警告：回答中包含'篇幅限制'提示，可能被截断！")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_llm_combine())

