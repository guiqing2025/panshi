#!/usr/bin/env python3
"""
RAG第二阶段简化测试
"""

import asyncio
import sys
import os

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def test_reranking_service():
    """测试重排序服务"""
    print("🔍 测试重排序服务...")
    try:
        from app.services.reranking_service import reranking_service
        
        # 健康检查
        health = await reranking_service.health_check()
        print(f"  健康状态: {health.get('status', 'unknown')}")
        print(f"  模型可用: {health.get('model_available', False)}")
        
        # 重排序测试
        query = "数据合规管理"
        documents = [
            "数据合规是指组织在处理数据时必须遵守相关法律法规",
            "今天天气很好，适合出门散步",
            "合规管理包括数据收集、存储、使用和销毁的全过程"
        ]
        
        result = await reranking_service.rerank_documents(query, documents, top_k=2)
        print(f"  重排序结果: {len(result.reranked_documents)}个文档")
        print(f"  处理时间: {result.processing_time_ms:.2f}ms")
        
        await reranking_service.close()
        return True
    except Exception as e:
        print(f"  ❌ 重排序服务测试失败: {e}")
        return False

async def test_multi_stage_retrieval():
    """测试多级检索"""
    print("🔍 测试多级检索...")
    try:
        from app.services.multi_stage_retrieval import multi_stage_retrieval
        from app.services.vector_store import vector_store_service
        
        # 初始化向量存储
        await vector_store_service.initialize()
        multi_stage_retrieval.vector_store = vector_store_service
        
        # 多级检索测试
        query = "数据合规管理"
        documents, stats = await multi_stage_retrieval.multi_stage_retrieval(query)
        
        print(f"  检索到文档: {len(documents)}个")
        print(f"  粗检索: {stats.get('coarse_docs', 0)}个")
        print(f"  精检索: {stats.get('fine_docs', 0)}个")
        print(f"  总耗时: {stats.get('total_time', 0):.3f}秒")
        
        return True
    except Exception as e:
        print(f"  ❌ 多级检索测试失败: {e}")
        return False

async def test_reranking_optimizer():
    """测试重排序优化器"""
    print("🔍 测试重排序优化器...")
    try:
        from app.services.reranking_optimizer import reranking_optimizer, PerformanceMetrics
        
        # 记录性能数据
        metrics = PerformanceMetrics(
            response_time=1.5,
            success_rate=0.9,
            relevance_score=0.8,
            throughput=10.0
        )
        
        reranking_optimizer.record_performance(
            config=reranking_optimizer.current_config,
            metrics=metrics,
            query_complexity="medium"
        )
        
        # 获取优化建议
        suggestions = reranking_optimizer.suggest_optimization("medium")
        print(f"  优化建议状态: {suggestions.get('status', 'unknown')}")
        
        # 获取最优配置
        optimal_config = reranking_optimizer.get_optimal_config("medium")
        print(f"  最优配置top_k: {optimal_config.top_k}")
        
        return True
    except Exception as e:
        print(f"  ❌ 重排序优化器测试失败: {e}")
        return False

async def test_reranking_monitor():
    """测试重排序监控"""
    print("🔍 测试重排序监控...")
    try:
        from app.services.reranking_monitor import reranking_monitor
        
        # 启动监控
        await reranking_monitor.start_monitoring()
        
        # 等待监控运行
        await asyncio.sleep(1)
        
        # 获取健康状态
        health = await reranking_monitor.get_health_status()
        print(f"  监控健康状态: {health.get('status', 'unknown')}")
        
        # 获取性能摘要
        performance = await reranking_monitor.get_performance_summary()
        print(f"  性能状态: {performance.get('status', 'unknown')}")
        
        # 获取告警
        alerts = await reranking_monitor.get_alerts()
        print(f"  告警数量: {len(alerts)}")
        
        # 停止监控
        await reranking_monitor.stop_monitoring()
        
        return True
    except Exception as e:
        print(f"  ❌ 重排序监控测试失败: {e}")
        return False

async def main():
    """主函数"""
    print("🚀 开始RAG第二阶段简化测试\n")
    
    tests = [
        ("重排序服务", test_reranking_service),
        ("多级检索", test_multi_stage_retrieval),
        ("重排序优化器", test_reranking_optimizer),
        ("重排序监控", test_reranking_monitor)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"📋 测试: {test_name}")
        try:
            success = await test_func()
            if success:
                print(f"  ✅ {test_name} 测试通过\n")
                passed += 1
            else:
                print(f"  ❌ {test_name} 测试失败\n")
        except Exception as e:
            print(f"  ❌ {test_name} 测试异常: {e}\n")
    
    print("📊 测试结果摘要:")
    print(f"  总测试数: {total}")
    print(f"  通过: {passed}")
    print(f"  失败: {total - passed}")
    print(f"  成功率: {passed/total*100:.1f}%")
    
    if passed == total:
        print("\n🎉 所有测试通过！RAG第二阶段集成成功！")
    else:
        print(f"\n⚠️ 有 {total - passed} 个测试失败，需要进一步检查")

if __name__ == "__main__":
    asyncio.run(main())
