#!/usr/bin/env python3
"""
RAG第三阶段优化测试脚本
测试文档片段优化和上下文构建优化功能
"""

import asyncio
import json
import time
from datetime import datetime
from typing import Dict, Any

# 测试数据
TEST_DOCUMENTS = [
    {
        "content": """
        数据合规管理是企业数据治理的重要组成部分。企业需要建立完善的数据合规管理体系，
        确保数据处理活动符合相关法律法规要求。数据合规管理包括数据收集、存储、使用、
        传输和销毁等各个环节的合规性管理。
        
        在数据收集阶段，企业应当明确数据收集的目的和范围，获得数据主体的同意，
        并确保收集的数据是必要和相关的。在数据存储阶段，企业应当采取适当的技术
        和组织措施保护数据安全，防止数据泄露、丢失或损坏。
        
        数据使用阶段需要确保数据的使用符合收集时的目的，不得超出授权范围。
        数据传输阶段应当采用加密等安全措施，确保数据在传输过程中的安全性。
        数据销毁阶段应当采用安全的方式销毁不再需要的数据。
        """,
        "metadata": {
            "document_type": "compliance_guide",
            "title": "数据合规管理指南",
            "author": "合规部门"
        }
    },
    {
        "content": """
        个人信息保护法要求企业在处理个人信息时应当遵循合法、正当、必要的原则。
        企业应当制定个人信息保护政策，明确个人信息处理的目的、方式和范围。
        
        对于敏感个人信息，企业应当取得个人的单独同意，并告知处理敏感个人信息的
        必要性以及对个人权益的影响。企业还应当采取相应的加密、去标识化等安全技术措施。
        
        企业应当建立个人信息保护影响评估制度，对个人信息处理活动进行风险评估，
        并采取相应的保护措施。对于可能对个人权益造成重大影响的个人信息处理活动，
        企业应当进行个人信息保护影响评估。
        """,
        "metadata": {
            "document_type": "legal_requirement",
            "title": "个人信息保护法要求",
            "author": "法务部门"
        }
    }
]

async def test_document_chunk_optimizer():
    """测试文档片段优化器"""
    print("=" * 60)
    print("测试文档片段优化器")
    print("=" * 60)
    
    try:
        from services.main_app.app.services.document_chunk_optimizer import document_chunk_optimizer
        
        test_content = TEST_DOCUMENTS[0]["content"]
        test_metadata = TEST_DOCUMENTS[0]["metadata"]
        test_query = "数据合规管理的基本要求是什么？"
        
        print(f"测试内容长度: {len(test_content)} 字符")
        print(f"测试查询: {test_query}")
        print()
        
        start_time = time.time()
        result = await document_chunk_optimizer.optimize_document(
            content=test_content,
            metadata=test_metadata,
            query=test_query
        )
        processing_time = time.time() - start_time
        
        print(f"处理时间: {processing_time:.2f} 秒")
        print(f"优化成功: {result.get('success', False)}")
        
        if result.get('success'):
            print(f"原始片段数: {result.get('original_chunks', 0)}")
            print(f"有效片段数: {result.get('valid_chunks', 0)}")
            
            context_window = result.get('context_window', {})
            print(f"上下文窗口ID: {context_window.get('id', 'N/A')}")
            print(f"上下文长度: {context_window.get('total_length', 0)} 字符")
            print(f"相关性分数: {context_window.get('relevance_score', 0.0):.3f}")
            print(f"质量分数: {context_window.get('quality_score', 0.0):.3f}")
            
            print("\n前3个片段摘要:")
            for i, chunk in enumerate(result.get('chunks', [])[:3]):
                print(f"  片段 {i+1}: {chunk.get('content', '')[:100]}...")
                print(f"    相关性: {chunk.get('relevance_score', 0.0):.3f}")
                print(f"    质量: {chunk.get('quality_score', 0.0):.3f}")
        else:
            print(f"错误: {result.get('error', '未知错误')}")
        
        return result.get('success', False)
        
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return False

async def test_context_builder_optimizer():
    """测试上下文构建优化器"""
    print("\n" + "=" * 60)
    print("测试上下文构建优化器")
    print("=" * 60)
    
    try:
        from services.main_app.app.services.context_builder_optimizer import context_builder_optimizer
        
        # 模拟chunks数据
        test_chunks = [
            {
                "id": "chunk_1",
                "content": "数据合规管理是企业数据治理的重要组成部分。企业需要建立完善的数据合规管理体系。",
                "metadata": {"document_id": "doc_1"},
                "relevance_score": 0.8,
                "quality_score": 0.9
            },
            {
                "id": "chunk_2", 
                "content": "在数据收集阶段，企业应当明确数据收集的目的和范围，获得数据主体的同意。",
                "metadata": {"document_id": "doc_1"},
                "relevance_score": 0.7,
                "quality_score": 0.8
            },
            {
                "id": "chunk_3",
                "content": "数据存储阶段应当采取适当的技术和组织措施保护数据安全。",
                "metadata": {"document_id": "doc_1"},
                "relevance_score": 0.6,
                "quality_score": 0.7
            }
        ]
        
        test_query = "数据合规管理的基本要求是什么？"
        
        print(f"测试chunks数量: {len(test_chunks)}")
        print(f"测试查询: {test_query}")
        print()
        
        start_time = time.time()
        result = await context_builder_optimizer.optimize_context(test_chunks, test_query)
        processing_time = time.time() - start_time
        
        print(f"处理时间: {processing_time:.2f} 秒")
        print(f"优化成功: {result.get('success', False)}")
        
        if result.get('success'):
            print(f"原始片段数: {result.get('original_segments', 0)}")
            print(f"去重后片段数: {result.get('unique_segments', 0)}")
            print(f"上下文片段数: {result.get('context_segments', 0)}")
            
            quality_assessment = result.get('quality_assessment', {})
            print(f"总体质量分数: {quality_assessment.get('overall_score', 0.0):.3f}")
            print(f"相关性分数: {quality_assessment.get('relevance_score', 0.0):.3f}")
            print(f"连贯性分数: {quality_assessment.get('coherence_score', 0.0):.3f}")
            print(f"完整性分数: {quality_assessment.get('completeness_score', 0.0):.3f}")
            print(f"多样性分数: {quality_assessment.get('diversity_score', 0.0):.3f}")
            
            recommendations = quality_assessment.get('recommendations', [])
            if recommendations:
                print("\n优化建议:")
                for rec in recommendations:
                    print(f"  - {rec}")
            
            context_content = result.get('context_content', '')
            if context_content:
                print(f"\n上下文内容长度: {len(context_content)} 字符")
                print("上下文内容预览:")
                print(context_content[:300] + "..." if len(context_content) > 300 else context_content)
        else:
            print(f"错误: {result.get('error', '未知错误')}")
        
        return result.get('success', False)
        
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return False

async def test_rag_stage3_optimizer():
    """测试RAG第三阶段优化器"""
    print("\n" + "=" * 60)
    print("测试RAG第三阶段优化器")
    print("=" * 60)
    
    try:
        from services.main_app.app.services.rag_stage3_optimizer import rag_stage3_optimizer
        
        test_content = TEST_DOCUMENTS[0]["content"]
        test_metadata = TEST_DOCUMENTS[0]["metadata"]
        test_query = "数据合规管理的基本要求是什么？"
        
        print(f"测试内容长度: {len(test_content)} 字符")
        print(f"测试查询: {test_query}")
        print()
        
        start_time = time.time()
        result = await rag_stage3_optimizer.optimize_document(
            content=test_content,
            metadata=test_metadata,
            query=test_query
        )
        processing_time = time.time() - start_time
        
        print(f"总处理时间: {processing_time:.2f} 秒")
        print(f"优化成功: {result.get('success', False)}")
        
        if result.get('success'):
            print(f"总体质量分数: {result.get('overall_quality', 0.0):.3f}")
            
            # 文档片段优化结果
            doc_chunking = result.get('document_chunking', {})
            print(f"\n文档片段优化:")
            print(f"  原始片段数: {doc_chunking.get('original_chunks', 0)}")
            print(f"  有效片段数: {doc_chunking.get('valid_chunks', 0)}")
            
            # 上下文构建优化结果
            context_building = result.get('context_building', {})
            print(f"\n上下文构建优化:")
            print(f"  原始片段数: {context_building.get('original_segments', 0)}")
            print(f"  去重后片段数: {context_building.get('unique_segments', 0)}")
            print(f"  上下文片段数: {context_building.get('context_segments', 0)}")
            
            quality_assessment = context_building.get('quality_assessment', {})
            print(f"  总体质量分数: {quality_assessment.get('overall_score', 0.0):.3f}")
            
            recommendations = quality_assessment.get('recommendations', [])
            if recommendations:
                print(f"\n优化建议:")
                for rec in recommendations:
                    print(f"  - {rec}")
        else:
            print(f"错误: {result.get('error', '未知错误')}")
            print(f"失败阶段: {result.get('stage', '未知')}")
        
        return result.get('success', False)
        
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return False

async def test_batch_optimization():
    """测试批量优化"""
    print("\n" + "=" * 60)
    print("测试批量优化")
    print("=" * 60)
    
    try:
        from services.main_app.app.services.rag_stage3_optimizer import rag_stage3_optimizer
        
        test_query = "数据合规和个人信息保护的要求是什么？"
        
        print(f"测试文档数量: {len(TEST_DOCUMENTS)}")
        print(f"测试查询: {test_query}")
        print()
        
        start_time = time.time()
        result = await rag_stage3_optimizer.optimize_batch(TEST_DOCUMENTS, test_query)
        processing_time = time.time() - start_time
        
        print(f"总处理时间: {processing_time:.2f} 秒")
        print(f"批量优化成功: {result.get('success', False)}")
        
        if result.get('success'):
            print(f"总文档数: {result.get('total_documents', 0)}")
            print(f"成功文档数: {result.get('successful_documents', 0)}")
            print(f"成功率: {result.get('success_rate', 0.0):.1%}")
            print(f"平均处理时间: {result.get('average_processing_time', 0.0):.2f} 秒")
            
            # 显示每个文档的结果摘要
            results = result.get('results', [])
            print(f"\n各文档优化结果:")
            for i, doc_result in enumerate(results):
                print(f"  文档 {i+1}: {'成功' if doc_result.get('success') else '失败'}")
                if doc_result.get('success'):
                    print(f"    处理时间: {doc_result.get('processing_time', 0.0):.2f} 秒")
                    print(f"    总体质量: {doc_result.get('overall_quality', 0.0):.3f}")
        else:
            print(f"错误: {result.get('error', '未知错误')}")
        
        return result.get('success', False)
        
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return False

async def test_optimization_suggestions():
    """测试优化建议"""
    print("\n" + "=" * 60)
    print("测试优化建议")
    print("=" * 60)
    
    try:
        from services.main_app.app.services.rag_stage3_optimizer import rag_stage3_optimizer
        
        test_content = "这是一个简短的测试文档。"
        test_query = "数据合规管理的基本要求是什么？"
        
        print(f"测试内容: {test_content}")
        print(f"测试查询: {test_query}")
        print()
        
        start_time = time.time()
        result = await rag_stage3_optimizer.get_optimization_suggestions(
            content=test_content,
            query=test_query
        )
        processing_time = time.time() - start_time
        
        print(f"处理时间: {processing_time:.2f} 秒")
        print(f"获取建议成功: {result.get('success', False)}")
        
        if result.get('success'):
            suggestions = result.get('suggestions', [])
            print(f"优化建议数量: {len(suggestions)}")
            
            if suggestions:
                print("优化建议:")
                for i, suggestion in enumerate(suggestions, 1):
                    print(f"  {i}. {suggestion}")
            else:
                print("无优化建议")
        else:
            print(f"错误: {result.get('error', '未知错误')}")
        
        return result.get('success', False)
        
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return False

async def main():
    """主测试函数"""
    print("RAG第三阶段优化功能测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_results = []
    
    # 运行所有测试
    tests = [
        ("文档片段优化器", test_document_chunk_optimizer),
        ("上下文构建优化器", test_context_builder_optimizer),
        ("RAG第三阶段优化器", test_rag_stage3_optimizer),
        ("批量优化", test_batch_optimization),
        ("优化建议", test_optimization_suggestions),
    ]
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            test_results.append((test_name, result))
        except Exception as e:
            print(f"\n{test_name} 测试异常: {str(e)}")
            test_results.append((test_name, False))
    
    # 输出测试结果摘要
    print("\n" + "=" * 60)
    print("测试结果摘要")
    print("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {passed}/{total} 测试通过 ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🎉 所有测试通过！RAG第三阶段优化功能正常工作。")
    else:
        print("⚠️ 部分测试失败，请检查相关功能。")
    
    return passed == total

if __name__ == "__main__":
    asyncio.run(main())
