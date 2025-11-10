#!/usr/bin/env python3
"""
LLM连接测试脚本
测试本地LLM服务是否正常工作
"""

import asyncio
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'services', 'main-app'))

async def test_llm_connection():
    """测试LLM连接"""
    print("="*60)
    print("本地LLM连接测试")
    print("="*60)
    print()
    
    try:
        # 1. 测试LLM服务初始化
        print("1. 测试LLM服务初始化...")
        from app.services.llm_service_enhanced import unified_llm_service
        
        await unified_llm_service.initialize()
        print(f"   ✅ LLM服务初始化成功")
        print(f"   - 主要提供商: {unified_llm_service.primary_provider}")
        print(f"   - 可用提供商: {list(unified_llm_service.providers.keys())}")
        
        # 2. 测试简单调用
        print("\n2. 测试简单LLM调用...")
        response = await unified_llm_service.generate(
            messages=[{'role': 'user', 'content': '请用一句话介绍《个人信息保护法》'}],
            max_tokens=100,
            temperature=0.7
        )
        print(f"   ✅ LLM调用成功")
        print(f"   - 响应长度: {len(response.content)} 字符")
        print(f"   - 响应内容: {response.content[:150]}...")
        print(f"   - 使用token: {response.usage.total_tokens if response.usage else 'N/A'}")
        print(f"   - 响应时间: {response.response_time:.2f}秒")
        
        # 3. 测试法律应用服务
        print("\n3. 测试法律应用服务...")
        from app.services.legal_model_service import legal_model_service
        
        await legal_model_service.initialize()
        print("   ✅ 法律应用服务初始化成功")
        
        # 测试实体抽取
        text = "根据《个人信息保护法》第13条规定，处理个人信息应当取得个人同意。"
        entities = await legal_model_service.extract_legal_entities(text)
        print(f"   ✅ 实体抽取成功，提取到 {len(entities)} 个实体")
        if entities:
            print(f"   - 示例实体: {entities[0].entity_type} - {entities[0].name}")
        
        # 测试合规评估
        doc_content = "本文档包含用户身份证号：110101199001011234"
        assessment = await legal_model_service.assess_compliance(doc_content)
        print(f"   ✅ 合规评估成功")
        print(f"   - 风险评分: {assessment.risk_score}")
        print(f"   - 风险等级: {assessment.risk_level}")
        
        # 4. 测试LLM服务健康检查
        print("\n4. 测试LLM服务健康检查...")
        health = await unified_llm_service.health_check()
        print(f"   ✅ 健康检查: {health.get('status', 'unknown')}")
        
        print("\n" + "="*60)
        print("✅ 所有测试通过！本地LLM连接正常")
        print("="*60)
        print("\nLLM服务信息:")
        print(f"  - 提供商: {unified_llm_service.primary_provider}")
        print(f"  - API地址: http://localhost:8001/v1")
        print(f"  - 模型: vllm")
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_llm_connection())
    sys.exit(0 if result else 1)

