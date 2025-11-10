#!/usr/bin/env python3
"""
测试数据合规分析助手的Markdown格式输出
"""
import asyncio
import sys
import os
import re

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'services', 'main-app'))

from app.services.simple_document_analysis_service import simple_document_analysis_service
from app.core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_markdown_format(text: str) -> dict:
    """检查文本是否符合Markdown格式"""
    checks = {
        "has_headings": bool(re.search(r'^#{2,6}\s+', text, re.MULTILINE)),
        "has_bold": bool(re.search(r'\*\*[^*]+\*\*', text)),
        "has_lists": bool(re.search(r'^[\s]*[-*]\s+|^[\s]*\d+\.\s+', text, re.MULTILINE)),
        "has_code_blocks": bool(re.search(r'```', text)),
        "has_tables": bool(re.search(r'\|.*\|', text)),
        "has_chinese": bool(re.search(r'[\u4e00-\u9fff]', text)),
        "has_emoji": bool(re.search(r'[\U0001F600-\U0001F9FF]', text)),
        "has_html_tags": bool(re.search(r'<[^>]+>', text)),
        "length": len(text),
        "length_ok": len(text) >= 5000
    }
    return checks

async def test_markdown_format():
    """测试Markdown格式输出"""
    
    print("=" * 60)
    print("测试数据合规分析助手的Markdown格式输出")
    print("=" * 60)
    print()
    
    # 检查配置
    combine_enabled = getattr(settings, 'LLM_COMBINE_ENABLED', False)
    print(f"LLM合并模式: {'启用' if combine_enabled else '禁用（单模式）'}")
    print()
    
    # 初始化服务
    await simple_document_analysis_service.initialize()
    
    # 测试问题
    question = "请简要介绍数据合规的基本要求"
    
    print("=" * 60)
    print("测试问题")
    print("=" * 60)
    print(question)
    print()
    
    try:
        print("正在调用数据合规分析助手...")
        result = await simple_document_analysis_service.analyze_documents(question)
        
        answer = result.get('answer', '')
        answer_length = len(answer)
        
        print("=" * 60)
        print("回答长度检查")
        print("=" * 60)
        print(f"回答长度: {answer_length} 字符")
        print(f"是否>=5000字: {'✅ 是' if answer_length >= 5000 else '❌ 否'}")
        print()
        
        # 检查Markdown格式
        print("=" * 60)
        print("Markdown格式检查")
        print("=" * 60)
        checks = check_markdown_format(answer)
        
        print(f"包含标题（##、###）: {'✅' if checks['has_headings'] else '❌'}")
        print(f"包含粗体（**文本**）: {'✅' if checks['has_bold'] else '❌'}")
        print(f"包含列表（- 或 1.）: {'✅' if checks['has_lists'] else '❌'}")
        print(f"包含代码块（```）: {'✅' if checks['has_code_blocks'] else '⚠️ 可选'}")
        print(f"包含表格（|）: {'✅' if checks['has_tables'] else '⚠️ 可选'}")
        print(f"包含中文: {'✅' if checks['has_chinese'] else '❌'}")
        print(f"包含emoji: {'❌ 不应该有' if checks['has_emoji'] else '✅ 正确'}")
        print(f"包含HTML标签: {'❌ 不应该有' if checks['has_html_tags'] else '✅ 正确'}")
        print()
        
        # 显示回答预览
        print("=" * 60)
        print("回答预览（前500字符）")
        print("=" * 60)
        print(answer[:500])
        print("...")
        print()
        
        # 检查标题格式
        headings = re.findall(r'^(#{2,6})\s+(.+)$', answer, re.MULTILINE)
        if headings:
            print("=" * 60)
            print(f"找到 {len(headings)} 个标题")
            print("=" * 60)
            for i, (level, title) in enumerate(headings[:5], 1):
                print(f"{i}. {level} {title}")
            if len(headings) > 5:
                print(f"... 还有 {len(headings) - 5} 个标题")
            print()
        
        # 总结
        print("=" * 60)
        print("格式检查总结")
        print("=" * 60)
        issues = []
        if not checks['has_headings']:
            issues.append("缺少Markdown标题（##、###）")
        if not checks['has_bold']:
            issues.append("缺少粗体格式（**文本**）")
        if not checks['has_lists']:
            issues.append("缺少列表格式（- 或 1.）")
        if not checks['has_chinese']:
            issues.append("缺少中文内容")
        if checks['has_emoji']:
            issues.append("包含emoji（不应该有）")
        if checks['has_html_tags']:
            issues.append("包含HTML标签（不应该有）")
        if not checks['length_ok']:
            issues.append(f"回答长度不足（当前: {answer_length}，需要: >=5000）")
        
        if issues:
            print("❌ 发现问题：")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("✅ 格式检查通过！")
            print("  - 包含Markdown标题")
            print("  - 包含粗体格式")
            print("  - 包含列表格式")
            print("  - 包含中文内容")
            print("  - 无emoji和HTML标签")
            print("  - 字数>=5000")
        print()
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_markdown_format())
