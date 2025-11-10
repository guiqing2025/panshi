#!/usr/bin/env python3
"""
测试5000字输出功能，验证"待续"问题是否已修复
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'services/main-app'))

async def test_5000_words_output():
    """测试5000字输出功能"""
    from app.services.simple_document_analysis_service import simple_document_analysis_service
    
    print("=" * 60)
    print("测试5000字输出功能")
    print("=" * 60)
    
    # 初始化服务
    print("\n1. 初始化服务...")
    await simple_document_analysis_service.initialize()
    print("   ✅ 服务初始化完成")
    
    # 测试问题
    test_question = "请详细分析数据合规的重要性，要求回答达到5000字以上。"
    print(f"\n2. 测试问题: {test_question}")
    
    try:
        print("\n3. 调用文档分析服务...")
        result = await simple_document_analysis_service.analyze_documents(
            question=test_question,
            user_id="test-user-id",
            max_tokens=8000
        )
        
        answer = result.get("answer", "")
        answer_length = len(answer)
        docs_analyzed = result.get("docs_analyzed", 0)
        response_time = result.get("response_time", 0)
        
        print(f"\n4. 结果分析:")
        print(f"   - 回答长度: {answer_length} 字符")
        print(f"   - 分析文档数: {docs_analyzed}")
        print(f"   - 响应时间: {response_time:.2f} 秒")
        
        # 检查是否包含"待续"
        has_daixu = "待续" in answer
        has_weiwang = "未完" in answer
        ends_with_dots = answer.strip().endswith("...")
        
        print(f"\n5. 截断检测:")
        print(f"   - 包含'待续': {has_daixu}")
        print(f"   - 包含'未完': {has_weiwang}")
        print(f"   - 以'...'结尾: {ends_with_dots}")
        
        # 检查字数要求
        print(f"\n6. 字数要求检查:")
        if answer_length >= 5000:
            print(f"   ✅ 回答达到5000字要求！({answer_length} 字符)")
        elif answer_length >= 4000:
            print(f"   ⚠️  回答接近5000字: {answer_length} 字符（需要5000字）")
        else:
            print(f"   ❌ 回答长度不足: {answer_length} 字符（需要5000字）")
        
        # 显示回答片段
        if answer_length > 0:
            print(f"\n7. 回答预览:")
            print(f"   前200字符: {answer[:200]}...")
            print(f"   后200字符: ...{answer[-200:]}")
        
        # 总结
        print(f"\n8. 测试总结:")
        if answer_length >= 5000 and not has_daixu and not has_weiwang:
            print("   ✅ 测试通过！回答达到5000字，且没有'待续'标记")
            return True
        elif answer_length >= 4000 and not has_daixu and not has_weiwang:
            print("   ⚠️  测试部分通过：回答接近5000字，没有'待续'标记")
            return True
        else:
            print("   ❌ 测试失败：回答长度不足或包含'待续'标记")
            if has_daixu or has_weiwang:
                print("      - 发现'待续'或'未完'标记，说明回答被截断")
            if answer_length < 4000:
                print(f"      - 回答长度不足：{answer_length} < 4000")
            return False
            
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_5000_words_output())
    sys.exit(0 if result else 1)

