#!/usr/bin/env python3
"""
重排序服务测试脚本
测试Qwen3-Reranker-8B模型的重排序功能
"""

import asyncio
import sys
import os
import json
from datetime import datetime

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.reranking_service import RerankingService


async def test_reranking_service():
    """测试重排序服务"""
    print("=" * 60)
    print("重排序服务测试")
    print("=" * 60)
    
    # 创建重排序服务实例
    reranking_service = RerankingService()
    
    try:
        # 1. 健康检查
        print("\n1. 健康检查...")
        health = await reranking_service.health_check()
        print(f"   状态: {health['status']}")
        print(f"   模型可用: {health.get('model_available', False)}")
        print(f"   响应时间: {health.get('response_time_ms', 0):.2f}ms")
        
        if health['status'] != 'healthy':
            print("   ❌ 重排序服务不健康，跳过测试")
            return False
        
        # 2. 基础重排序测试
        print("\n2. 基础重排序测试...")
        query = "数据合规管理"
        documents = [
            "数据合规是指组织在处理个人数据时必须遵守的法律法规要求",
            "数据保护法规定了个人数据的收集、使用和存储标准",
            "今天天气很好，适合外出散步",
            "GDPR是欧盟的数据保护法规，对全球企业都有影响",
            "机器学习算法可以用于数据分析和预测"
        ]
        
        result = await reranking_service.rerank_documents(
            query=query,
            documents=documents,
            top_k=3,
            normalize_scores=True
        )
        
        print(f"   查询: {query}")
        print(f"   原始文档数: {len(documents)}")
        print(f"   重排序后文档数: {len(result.reranked_documents)}")
        print(f"   处理时间: {result.processing_time_ms:.2f}ms")
        print(f"   使用模型: {result.model_used}")
        print(f"   是否缓存: {result.is_cached}")
        
        print("\n   重排序结果:")
        for i, (doc, score, idx) in enumerate(zip(result.reranked_documents, result.scores, result.indices)):
            print(f"   {i+1}. 分数: {score:.4f}, 原索引: {idx}")
            print(f"      文档: {doc[:80]}...")
        
        # 3. 批量重排序测试
        print("\n3. 批量重排序测试...")
        queries = [
            "数据保护法规",
            "机器学习应用"
        ]
        documents_list = [
            documents,
            documents
        ]
        
        batch_results = await reranking_service.batch_rerank(
            queries=queries,
            documents_list=documents_list,
            top_k=2,
            normalize_scores=True
        )
        
        print(f"   批量查询数: {len(queries)}")
        print(f"   批量结果数: {len(batch_results)}")
        
        for i, (query, result) in enumerate(zip(queries, batch_results)):
            print(f"\n   查询 {i+1}: {query}")
            print(f"   处理时间: {result.processing_time_ms:.2f}ms")
            print(f"   结果数: {len(result.reranked_documents)}")
            for j, (doc, score) in enumerate(zip(result.reranked_documents, result.scores)):
                print(f"     {j+1}. 分数: {score:.4f} - {doc[:60]}...")
        
        # 4. 性能统计
        print("\n4. 性能统计...")
        stats = reranking_service.get_stats()
        print(f"   总请求数: {stats['total_requests']}")
        print(f"   成功请求数: {stats['successful_requests']}")
        print(f"   失败请求数: {stats['failed_requests']}")
        print(f"   成功率: {stats['success_rate']:.2f}%")
        print(f"   平均响应时间: {stats['avg_response_time']:.2f}ms")
        
        print("\n✅ 重排序服务测试完成")
        return True
        
    except Exception as e:
        print(f"\n❌ 重排序服务测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # 关闭服务
        await reranking_service.close()


async def test_reranking_api():
    """测试重排序API端点"""
    print("\n" + "=" * 60)
    print("重排序API端点测试")
    print("=" * 60)
    
    import httpx
    
    try:
        async with httpx.AsyncClient() as client:
            # 测试重排序API
            print("\n1. 测试重排序API...")
            
            request_data = {
                "query": "数据合规管理",
                "documents": [
                    "数据合规是指组织在处理个人数据时必须遵守的法律法规要求",
                    "今天天气很好，适合外出散步",
                    "GDPR是欧盟的数据保护法规，对全球企业都有影响"
                ],
                "top_k": 2,
                "normalize_scores": True
            }
            
            response = await client.post(
                "http://localhost:8012/v1/rerank",
                json=request_data,
                headers={
                    "Authorization": "Bearer 123456",
                    "Content-Type": "application/json"
                },
                timeout=30.0
            )
            
            print(f"   状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"   响应时间: {response.elapsed.total_seconds() * 1000:.2f}ms")
                print(f"   结果数: {len(result.get('results', []))}")
                
                print("\n   API重排序结果:")
                for i, item in enumerate(result.get('results', [])):
                    score = item.get('relevance_score', 0)
                    doc_text = item.get('document', {}).get('text', '')
                    print(f"   {i+1}. 分数: {score:.4f}")
                    print(f"      文档: {doc_text[:80]}...")
                
                print("\n✅ 重排序API测试完成")
                return True
            else:
                print(f"   ❌ API请求失败: {response.status_code}")
                print(f"   响应: {response.text}")
                return False
                
    except Exception as e:
        print(f"\n❌ 重排序API测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """主函数"""
    print(f"重排序服务测试开始 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 测试重排序服务
    service_success = await test_reranking_service()
    
    # 测试重排序API
    api_success = await test_reranking_api()
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"重排序服务测试: {'✅ 通过' if service_success else '❌ 失败'}")
    print(f"重排序API测试: {'✅ 通过' if api_success else '❌ 失败'}")
    
    if service_success and api_success:
        print("\n🎉 所有测试通过！重排序服务正常工作")
        return True
    else:
        print("\n⚠️ 部分测试失败，请检查重排序服务配置")
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
