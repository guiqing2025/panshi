#!/usr/bin/env python3
"""
RAG第二阶段集成测试
测试重排序服务集成和多级检索策略实现
"""

import asyncio
import sys
import os
import json
from datetime import datetime

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.reranking_service import reranking_service
from app.services.multi_stage_retrieval import multi_stage_retrieval
from app.services.reranking_optimizer import reranking_optimizer
from app.services.reranking_monitor import reranking_monitor
from app.chains.enhanced_rag_chain import enhanced_rag_chain
from app.services.rag_optimization_service import rag_optimization_service


async def test_reranking_service():
    """测试重排序服务"""
    print("=" * 60)
    print("重排序服务测试")
    print("=" * 60)
    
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
        
        print("\n   重排序结果:")
        for i, (doc, score, idx) in enumerate(zip(result.reranked_documents, result.scores, result.indices)):
            print(f"   {i+1}. 分数: {score:.4f}, 原索引: {idx}")
            print(f"      文档: {doc[:80]}...")
        
        # 3. 性能统计
        print("\n3. 性能统计...")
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
        await reranking_service.close()


async def test_multi_stage_retrieval():
    """测试多级检索"""
    print("\n" + "=" * 60)
    print("多级检索测试")
    print("=" * 60)
    
    try:
        # 1. 组合检索测试
        print("\n1. 组合检索测试...")
        
        from app.services.multi_stage_retrieval import RetrievalRequest
        
        request = RetrievalRequest(
            query="数据合规管理",
            top_k=10,
            similarity_threshold=0.7,
            rerank_top_k=5,
            use_reranking=True
        )
        
        result = await multi_stage_retrieval.combined_retrieval(request)
        
        print(f"   查询: {result.query}")
        print(f"   检索文档数: {len(result.documents)}")
        print(f"   检索阶段: {result.retrieval_stage}")
        print(f"   处理时间: {result.processing_time_ms:.2f}ms")
        print(f"   重排序使用: {result.reranking_used}")
        print(f"   重排序时间: {result.reranking_time_ms:.2f}ms")
        
        print("\n   检索结果:")
        for i, (doc, score, idx) in enumerate(zip(result.documents, result.scores, result.indices)):
            print(f"   {i+1}. 分数: {score:.4f}, 索引: {idx}")
            print(f"      文档: {doc[:80]}...")
        
        # 2. 自适应检索测试
        print("\n2. 自适应检索测试...")
        
        adaptive_result = await multi_stage_retrieval.adaptive_retrieval(
            query="什么是数据保护法规？",
            top_k=5
        )
        
        print(f"   查询: {adaptive_result.query}")
        print(f"   检索文档数: {len(adaptive_result.documents)}")
        print(f"   检索阶段: {adaptive_result.retrieval_stage}")
        print(f"   处理时间: {adaptive_result.processing_time_ms:.2f}ms")
        
        # 3. 性能统计
        print("\n3. 性能统计...")
        stats = multi_stage_retrieval.get_stats()
        print(f"   总请求数: {stats['total_requests']}")
        print(f"   组合检索请求数: {stats['combined_retrieval_requests']}")
        print(f"   成功率: {stats['success_rate']:.2f}%")
        print(f"   平均响应时间: {stats['avg_response_time']:.2f}ms")
        
        print("\n✅ 多级检索测试完成")
        return True
        
    except Exception as e:
        print(f"\n❌ 多级检索测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_reranking_optimizer():
    """测试重排序优化器"""
    print("\n" + "=" * 60)
    print("重排序优化器测试")
    print("=" * 60)
    
    try:
        # 1. 记录性能指标
        print("\n1. 记录性能指标...")
        
        from app.services.reranking_optimizer import OptimizationConfig
        
        config = OptimizationConfig(
            top_k=10,
            similarity_threshold=0.7,
            rerank_top_k=5
        )
        
        await reranking_optimizer.record_performance(
            query="数据合规管理",
            response_time_ms=1500.0,
            config=config,
            accuracy_score=0.8,
            relevance_score=0.9
        )
        
        print("   性能指标记录完成")
        
        # 2. 分析性能趋势
        print("\n2. 分析性能趋势...")
        trends = reranking_optimizer.analyze_performance_trends(days=7)
        print(f"   趋势: {trends['trend']}")
        print(f"   平均响应时间: {trends['avg_response_time']:.2f}ms")
        print(f"   平均准确度: {trends['avg_accuracy']:.2f}")
        print(f"   平均相关性: {trends['avg_relevance']:.2f}")
        print(f"   总查询数: {trends['total_queries']}")
        
        # 3. 获取最优配置
        print("\n3. 获取最优配置...")
        optimal_config = reranking_optimizer.get_optimal_config("general")
        print(f"   最优top_k: {optimal_config.top_k}")
        print(f"   最优相似度阈值: {optimal_config.similarity_threshold}")
        print(f"   最优重排序top_k: {optimal_config.rerank_top_k}")
        
        # 4. 生成优化建议
        print("\n4. 生成优化建议...")
        recommendations = reranking_optimizer.generate_optimization_recommendations()
        print(f"   建议数量: {len(recommendations)}")
        for i, rec in enumerate(recommendations[:3]):
            print(f"   {i+1}. {rec}")
        
        print("\n✅ 重排序优化器测试完成")
        return True
        
    except Exception as e:
        print(f"\n❌ 重排序优化器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_reranking_monitor():
    """测试重排序监控"""
    print("\n" + "=" * 60)
    print("重排序监控测试")
    print("=" * 60)
    
    try:
        # 1. 启动监控
        print("\n1. 启动监控...")
        await reranking_monitor.start_monitoring()
        print("   监控服务已启动")
        
        # 等待一段时间收集数据
        await asyncio.sleep(2)
        
        # 2. 获取健康状态
        print("\n2. 获取健康状态...")
        health_status = reranking_monitor.get_health_status()
        if health_status:
            print(f"   服务状态: {health_status.status}")
            print(f"   响应时间: {health_status.response_time_ms:.2f}ms")
            print(f"   错误率: {health_status.error_rate:.2f}")
        else:
            print("   暂无健康状态数据")
        
        # 3. 获取性能指标
        print("\n3. 获取性能指标...")
        performance_metrics = reranking_monitor.get_performance_metrics(hours=1)
        print(f"   性能指标数量: {len(performance_metrics)}")
        if performance_metrics:
            latest = performance_metrics[-1]
            print(f"   最新响应时间: {latest.response_time_ms:.2f}ms")
            print(f"   最新吞吐量: {latest.throughput_per_second:.2f}/s")
            print(f"   最新内存使用: {latest.memory_usage_mb:.2f}MB")
        
        # 4. 获取告警摘要
        print("\n4. 获取告警摘要...")
        alert_summary = reranking_monitor.get_alert_summary()
        print(f"   总告警数: {alert_summary['total_alerts']}")
        print(f"   活跃告警数: {alert_summary['active_alerts']}")
        print(f"   已确认告警数: {alert_summary['acknowledged_alerts']}")
        print(f"   已解决告警数: {alert_summary['resolved_alerts']}")
        
        # 5. 获取监控仪表盘数据
        print("\n5. 获取监控仪表盘数据...")
        dashboard_data = reranking_monitor.get_monitoring_dashboard_data()
        print(f"   监控配置: {dashboard_data['monitoring_config']}")
        print(f"   最后更新: {dashboard_data['last_updated']}")
        
        # 6. 停止监控
        print("\n6. 停止监控...")
        await reranking_monitor.stop_monitoring()
        print("   监控服务已停止")
        
        print("\n✅ 重排序监控测试完成")
        return True
        
    except Exception as e:
        print(f"\n❌ 重排序监控测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_enhanced_rag_chain():
    """测试增强RAG链"""
    print("\n" + "=" * 60)
    print("增强RAG链测试")
    print("=" * 60)
    
    try:
        # 1. 快速响应测试
        print("\n1. 快速响应测试...")
        quick_result = await enhanced_rag_chain.quick_response("什么是数据合规？")
        print(f"   查询: {quick_result.query}")
        print(f"   使用RAG: {quick_result.used_rag}")
        print(f"   检索文档数: {quick_result.documents_retrieved}")
        print(f"   总时间: {quick_result.total_time_ms:.2f}ms")
        print(f"   置信度: {quick_result.confidence_score:.2f}")
        print(f"   响应: {quick_result.response[:100]}...")
        
        # 2. 标准响应测试
        print("\n2. 标准响应测试...")
        standard_result = await enhanced_rag_chain.standard_response("数据保护法规有哪些要求？")
        print(f"   查询: {standard_result.query}")
        print(f"   使用RAG: {standard_result.used_rag}")
        print(f"   重排序使用: {standard_result.reranking_used}")
        print(f"   检索文档数: {standard_result.documents_retrieved}")
        print(f"   重排序文档数: {standard_result.documents_reranked}")
        print(f"   总时间: {standard_result.total_time_ms:.2f}ms")
        print(f"   置信度: {standard_result.confidence_score:.2f}")
        
        # 3. 性能统计
        print("\n3. 性能统计...")
        stats = enhanced_rag_chain.get_stats()
        print(f"   总请求数: {stats['total_requests']}")
        print(f"   成功请求数: {stats['successful_requests']}")
        print(f"   失败请求数: {stats['failed_requests']}")
        print(f"   成功率: {stats['success_rate']:.2f}%")
        print(f"   平均响应时间: {stats['avg_response_time']:.2f}ms")
        print(f"   平均检索时间: {stats['avg_retrieval_time']:.2f}ms")
        print(f"   平均重排序时间: {stats['avg_reranking_time']:.2f}ms")
        print(f"   平均LLM时间: {stats['avg_llm_time']:.2f}ms")
        
        print("\n✅ 增强RAG链测试完成")
        return True
        
    except Exception as e:
        print(f"\n❌ 增强RAG链测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_rag_optimization_service():
    """测试RAG优化服务"""
    print("\n" + "=" * 60)
    print("RAG优化服务测试")
    print("=" * 60)
    
    try:
        # 1. 初始化服务
        print("\n1. 初始化服务...")
        await rag_optimization_service.initialize()
        print("   RAG优化服务初始化完成")
        
        # 2. 快速模式测试
        print("\n2. 快速模式测试...")
        from app.services.rag_optimization_service import RAGOptimizationRequest
        
        quick_request = RAGOptimizationRequest(
            query="什么是数据合规？",
            mode="quick",
            use_reranking=False,
            adaptive_strategy=False
        )
        
        quick_result = await rag_optimization_service.optimize_query(quick_request)
        print(f"   查询: {quick_result.query}")
        print(f"   模式: {quick_result.mode}")
        print(f"   使用RAG: {quick_result.used_rag}")
        print(f"   重排序使用: {quick_result.reranking_used}")
        print(f"   置信度: {quick_result.confidence_score:.2f}")
        print(f"   响应: {quick_result.response[:100]}...")
        
        # 3. 标准模式测试
        print("\n3. 标准模式测试...")
        standard_request = RAGOptimizationRequest(
            query="数据保护法规有哪些要求？",
            mode="standard",
            use_reranking=True,
            adaptive_strategy=True
        )
        
        standard_result = await rag_optimization_service.optimize_query(standard_request)
        print(f"   查询: {standard_result.query}")
        print(f"   模式: {standard_result.mode}")
        print(f"   使用RAG: {standard_result.used_rag}")
        print(f"   重排序使用: {standard_result.reranking_used}")
        print(f"   自适应策略: {standard_result.adaptive_strategy_used}")
        print(f"   置信度: {standard_result.confidence_score:.2f}")
        
        # 4. 获取健康状态
        print("\n4. 获取健康状态...")
        health_status = await rag_optimization_service.get_health_status()
        print(f"   服务状态: {health_status['service_status']}")
        print(f"   监控活跃: {health_status['monitoring_active']}")
        print(f"   服务初始化: {health_status['service_initialized']}")
        print(f"   活跃告警: {health_status['active_alerts']}")
        
        # 5. 获取优化建议
        print("\n5. 获取优化建议...")
        recommendations = await rag_optimization_service.get_optimization_recommendations()
        print(f"   性能趋势: {recommendations['performance_trends']['trend']}")
        print(f"   建议数量: {len(recommendations['recommendations'])}")
        
        # 6. 获取统计信息
        print("\n6. 获取统计信息...")
        stats = rag_optimization_service.get_stats()
        print(f"   总请求数: {stats['total_requests']}")
        print(f"   成功请求数: {stats['successful_requests']}")
        print(f"   成功率: {stats['success_rate']:.2f}%")
        print(f"   模式分布: {stats['mode_distribution']}")
        print(f"   自适应策略使用率: {stats['adaptive_strategy_usage']:.2f}%")
        
        # 7. 关闭服务
        print("\n7. 关闭服务...")
        await rag_optimization_service.shutdown()
        print("   RAG优化服务已关闭")
        
        print("\n✅ RAG优化服务测试完成")
        return True
        
    except Exception as e:
        print(f"\n❌ RAG优化服务测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """主函数"""
    print(f"RAG第二阶段集成测试开始 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_results = []
    
    # 测试重排序服务
    test_results.append(await test_reranking_service())
    
    # 测试多级检索
    test_results.append(await test_multi_stage_retrieval())
    
    # 测试重排序优化器
    test_results.append(await test_reranking_optimizer())
    
    # 测试重排序监控
    test_results.append(await test_reranking_monitor())
    
    # 测试增强RAG链
    test_results.append(await test_enhanced_rag_chain())
    
    # 测试RAG优化服务
    test_results.append(await test_rag_optimization_service())
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    passed_tests = sum(test_results)
    total_tests = len(test_results)
    
    print(f"总测试数: {total_tests}")
    print(f"通过测试: {passed_tests}")
    print(f"失败测试: {total_tests - passed_tests}")
    print(f"成功率: {(passed_tests / total_tests) * 100:.1f}%")
    
    if passed_tests == total_tests:
        print("\n🎉 所有测试通过！RAG第二阶段功能正常工作")
        return True
    else:
        print(f"\n⚠️ {total_tests - passed_tests}个测试失败，请检查相关功能")
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)