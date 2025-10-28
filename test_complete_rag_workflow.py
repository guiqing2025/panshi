#!/usr/bin/env python3
"""
完整的RAG工作流程测试
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
import requests
import json
import time

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_complete_rag_workflow():
    """测试完整的RAG工作流程"""
    
    print("🚀 开始完整的RAG工作流程测试...")
    print("=" * 60)
    
    # 测试问题列表
    test_questions = [
        "什么是数据合规？",
        "数据出境需要哪些合规要求？",
        "个人信息保护法的主要内容是什么？",
        "数据分类分级制度如何实施？",
        "企业如何建立数据合规体系？"
    ]
    
    results = []
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n📝 测试问题 {i}: {question}")
        print("-" * 50)
        
        try:
            start_time = time.time()
            
            # 调用RAG API
            response = requests.post(
                "http://localhost:8888/api/v1/test/chat-simple",
                json={
                    "message": question,
                    "use_rag": True
                },
                timeout=300  # 5分钟超时
            )
            
            end_time = time.time()
            response_time = end_time - start_time
            
            if response.status_code == 200:
                data = response.json()
                
                result = {
                    "question": question,
                    "success": True,
                    "response_time": response_time,
                    "answer_length": len(data.get("response", "")),
                    "docs_retrieved": data.get("optimization_info", {}).get("docs_retrieved", 0),
                    "answer_preview": data.get("response", "")[:200] + "..." if len(data.get("response", "")) > 200 else data.get("response", "")
                }
                
                print(f"✅ 成功")
                print(f"   响应时间: {response_time:.2f}秒")
                print(f"   检索文档数: {result['docs_retrieved']}")
                print(f"   回答长度: {result['answer_length']}字符")
                print(f"   回答预览: {result['answer_preview']}")
                
            else:
                result = {
                    "question": question,
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response.text}",
                    "response_time": response_time
                }
                print(f"❌ 失败: {result['error']}")
                
        except Exception as e:
            result = {
                "question": question,
                "success": False,
                "error": str(e),
                "response_time": time.time() - start_time if 'start_time' in locals() else 0
            }
            print(f"❌ 异常: {result['error']}")
        
        results.append(result)
        
        # 添加延迟避免过载
        await asyncio.sleep(2)
    
    # 生成测试报告
    print("\n" + "=" * 60)
    print("📊 测试报告")
    print("=" * 60)
    
    successful_tests = [r for r in results if r["success"]]
    failed_tests = [r for r in results if not r["success"]]
    
    print(f"总测试数: {len(results)}")
    print(f"成功: {len(successful_tests)}")
    print(f"失败: {len(failed_tests)}")
    print(f"成功率: {len(successful_tests)/len(results)*100:.1f}%")
    
    if successful_tests:
        avg_response_time = sum(r["response_time"] for r in successful_tests) / len(successful_tests)
        avg_docs_retrieved = sum(r["docs_retrieved"] for r in successful_tests) / len(successful_tests)
        avg_answer_length = sum(r["answer_length"] for r in successful_tests) / len(successful_tests)
        
        print(f"平均响应时间: {avg_response_time:.2f}秒")
        print(f"平均检索文档数: {avg_docs_retrieved:.1f}")
        print(f"平均回答长度: {avg_answer_length:.0f}字符")
    
    if failed_tests:
        print(f"\n❌ 失败的测试:")
        for test in failed_tests:
            print(f"   - {test['question']}: {test['error']}")
    
    # 保存详细结果
    with open("/home/qwkj/drass/rag_test_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 详细结果已保存到: /home/qwkj/drass/rag_test_results.json")
    
    return len(successful_tests) == len(results)

if __name__ == "__main__":
    success = asyncio.run(test_complete_rag_workflow())
    if success:
        print("\n🎉 所有测试通过！RAG功能完全正常！")
    else:
        print("\n⚠️ 部分测试失败，需要进一步检查。")
