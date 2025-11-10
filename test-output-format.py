#!/usr/bin/env python3
"""
测试数据合规分析助手的输出格式
- Markdown格式渲染
- 中文简体
- 5000字以上
"""
import asyncio
import sys
import os
import re

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'services', 'main-app'))

def check_chinese_ratio(text):
    """检查中文比例"""
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    total_chars = len(text)
    if total_chars == 0:
        return 0
    return chinese_chars / total_chars * 100

def check_markdown_format(text):
    """检查Markdown格式"""
    has_headers = bool(re.search(r'^#{1,6}\s+', text, re.MULTILINE))
    has_lists = bool(re.search(r'^[\s]*[-*+]\s+|^[\s]*\d+\.\s+', text, re.MULTILINE))
    has_bold = bool(re.search(r'\*\*.*?\*\*', text))
    has_code = bool(re.search(r'`.*?`|```', text))
    return {
        'has_headers': has_headers,
        'has_lists': has_lists,
        'has_bold': has_bold,
        'has_code': has_code,
        'is_markdown': has_headers or has_lists or has_bold
    }

async def test_output_format():
    """测试输出格式"""
    from app.services.simple_document_analysis_service import simple_document_analysis_service
    from app.core.config import settings
    
    print("=" * 70)
    print("测试数据合规分析助手输出格式")
    print("=" * 70)
    print()
    
    # 检查合并模式
    combine_enabled = getattr(settings, 'LLM_COMBINE_ENABLED', False)
    combine_strategy = getattr(settings, 'LLM_COMBINE_STRATEGY', 'summarize')
    
    print(f"📊 配置信息:")
    print(f"   LLM合并模式: {'✅ 已启用' if combine_enabled else '❌ 未启用'}")
    if combine_enabled:
        print(f"   合并策略: {combine_strategy}")
    print()
    
    # 测试问题
    question = "请根据文档中心的内容，简要介绍数据合规的基本要求。"
    
    print(f"❓ 测试问题: {question}")
    print()
    print("⏳ 开始分析...")
    print()
    
    try:
        result = await simple_document_analysis_service.analyze_documents(
            question=question,
            user_id="test-user-id"
        )
        
        answer = result.get('answer', '')
        answer_length = len(answer)
        
        # 检查中文比例
        chinese_ratio = check_chinese_ratio(answer)
        
        # 检查Markdown格式
        markdown_check = check_markdown_format(answer)
        
        print("=" * 70)
        print("📋 测试结果")
        print("=" * 70)
        print()
        
        # 字数检查
        print(f"📏 字数检查:")
        print(f"   回答长度: {answer_length} 字符")
        print(f"   要求长度: 5000 字符")
        if answer_length >= 5000:
            print(f"   状态: ✅ 达标 ({answer_length} >= 5000)")
        else:
            print(f"   状态: ❌ 未达标 ({answer_length} < 5000)")
        print()
        
        # 语言检查
        print(f"🌐 语言检查:")
        print(f"   中文比例: {chinese_ratio:.1f}%")
        if chinese_ratio >= 80:
            print(f"   状态: ✅ 中文简体（比例 >= 80%）")
        elif chinese_ratio >= 50:
            print(f"   状态: ⚠️  中文比例较低（50% <= 比例 < 80%）")
        else:
            print(f"   状态: ❌ 非中文简体（比例 < 50%）")
        print()
        
        # Markdown格式检查
        print(f"📝 Markdown格式检查:")
        print(f"   包含标题: {'✅' if markdown_check['has_headers'] else '❌'}")
        print(f"   包含列表: {'✅' if markdown_check['has_lists'] else '❌'}")
        print(f"   包含粗体: {'✅' if markdown_check['has_bold'] else '❌'}")
        print(f"   包含代码: {'✅' if markdown_check['has_code'] else '❌'}")
        if markdown_check['is_markdown']:
            print(f"   状态: ✅ 包含Markdown格式")
        else:
            print(f"   状态: ⚠️  未检测到明显的Markdown格式")
        print()
        
        # 其他信息
        print(f"📊 其他信息:")
        print(f"   分析的文档数量: {result.get('docs_analyzed', 0)}")
        print(f"   响应时间: {result.get('response_time', 0):.2f} 秒")
        print()
        
        # 显示回答预览
        print("=" * 70)
        print("📄 回答预览（前800字符）")
        print("=" * 70)
        print(answer[:800])
        print("...")
        print()
        
        # 总结
        print("=" * 70)
        print("📊 测试总结")
        print("=" * 70)
        
        all_passed = True
        issues = []
        
        if answer_length < 5000:
            all_passed = False
            issues.append("❌ 字数不足5000字")
        
        if chinese_ratio < 80:
            all_passed = False
            issues.append(f"❌ 中文比例不足（当前: {chinese_ratio:.1f}%）")
        
        if not markdown_check['is_markdown']:
            all_passed = False
            issues.append("❌ 未检测到Markdown格式")
        
        if all_passed:
            print("✅ 所有检查通过！")
            print("   - 字数: ✅ 达标")
            print("   - 语言: ✅ 中文简体")
            print("   - 格式: ✅ Markdown格式")
        else:
            print("❌ 部分检查未通过：")
            for issue in issues:
                print(f"   {issue}")
        
        print()
        
        return all_passed
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_output_format())
    sys.exit(0 if result else 1)

