"""
RAG第三阶段优化测试脚本
测试文档片段优化和上下文构建优化功能
"""

import asyncio
import json
import time
from typing import Dict, Any

# 测试文档
TEST_DOCUMENTS = [
    {
        "filename": "compliance_policy.md",
        "text": """
# 数据合规管理政策

## 1. 概述
数据合规管理是企业数据治理的重要组成部分，旨在确保数据处理活动符合相关法律法规要求。

## 2. 基本原则
- **合法性原则**：数据处理必须有法律依据
- **最小化原则**：只收集和处理必要的数据
- **目的限制原则**：数据处理必须符合明确的目的
- **准确性原则**：确保数据的准确性和及时性

## 3. 数据分类
### 3.1 个人数据
个人数据是指能够识别特定自然人的信息，包括：
- 姓名、身份证号、电话号码
- 邮箱地址、住址
- 生物识别信息
- 健康信息

### 3.2 敏感数据
敏感数据是指可能对个人造成重大影响的数据，包括：
- 种族、民族、宗教信仰
- 政治观点、工会会员身份
- 健康信息、性生活
- 犯罪记录

## 4. 合规要求
### 4.1 数据收集
- 必须获得数据主体的明确同意
- 提供清晰的数据收集目的说明
- 告知数据使用范围和期限
- 提供数据主体权利说明

### 4.2 数据存储
- 采用加密技术保护数据安全
- 实施访问控制和权限管理
- 定期备份重要数据
- 建立数据保留期限管理

### 4.3 数据处理
- 遵循最小化处理原则
- 实施数据质量监控
- 建立数据处理记录
- 定期进行合规性评估

## 5. 违规处理
### 5.1 违规识别
- 建立违规监测机制
- 定期进行合规性审计
- 建立举报渠道
- 实施风险评估

### 5.2 违规响应
- 立即停止违规行为
- 评估影响范围和程度
- 通知相关方和监管机构
- 制定补救措施

## 6. 培训与意识
- 定期组织合规培训
- 建立合规知识库
- 实施合规考核
- 加强合规文化建设
        """,
        "metadata": {
            "file_type": "markdown",
            "category": "policy",
            "version": "1.0",
            "created_at": "2025-01-22T00:00:00Z"
        }
    },
    {
        "filename": "data_processing_procedure.txt",
        "text": """
数据处理标准操作程序

1. 数据收集阶段
   1.1 确定数据收集目的
   1.2 评估数据收集必要性
   1.3 获得数据主体同意
   1.4 记录数据收集活动

2. 数据存储阶段
   2.1 选择安全存储位置
   2.2 实施数据加密
   2.3 设置访问权限
   2.4 建立备份机制

3. 数据处理阶段
   3.1 验证数据质量
   3.2 执行数据处理任务
   3.3 记录处理过程
   3.4 监控处理结果

4. 数据传输阶段
   4.1 选择安全传输方式
   4.2 验证传输完整性
   4.3 记录传输活动
   4.4 监控传输状态

5. 数据销毁阶段
   5.1 确认销毁条件
   5.2 选择销毁方法
   5.3 执行销毁操作
   5.4 记录销毁证明

注意事项：
- 所有操作必须符合相关法律法规
- 必须获得必要的授权和同意
- 必须记录所有操作过程
- 必须定期进行合规性检查
        """,
        "metadata": {
            "file_type": "text",
            "category": "procedure",
            "version": "1.0",
            "created_at": "2025-01-22T00:00:00Z"
        }
    }
]


async def test_document_chunk_optimizer():
    """测试文档分块优化器"""
    print("=" * 60)
    print("测试文档分块优化器")
    print("=" * 60)
    
    try:
        import sys
        sys.path.append('/home/qwkj/drass/services/main-app')
        from app.services.document_chunk_optimizer import DocumentChunkOptimizer
        
        optimizer = DocumentChunkOptimizer(
            chunk_size=800,
            chunk_overlap=100,
            max_context_tokens=3000
        )
        
        test_doc = TEST_DOCUMENTS[0]
        query = "数据合规管理的基本原则是什么？"
        
        print(f"测试文档: {test_doc['filename']}")
        print(f"查询: {query}")
        print(f"文档长度: {len(test_doc['text'])} 字符")
        
        result = await optimizer.optimize_document_chunks(
            test_doc['text'],
            test_doc['metadata'],
            query
        )
        
        if result['success']:
            print(f"✅ 分块优化成功")
            print(f"生成分块数量: {len(result['chunks'])}")
            print(f"上下文窗口数量: {len(result['context_windows'])}")
            
            stats = result['stats']
            print(f"平均质量分数: {stats['avg_quality_score']:.3f}")
            print(f"平均相关性分数: {stats['avg_relevance_score']:.3f}")
            print(f"处理时间: {stats['processing_time']:.2f}秒")
            
            # 显示前3个分块
            print("\n前3个分块:")
            for i, chunk in enumerate(result['chunks'][:3]):
                print(f"分块 {i+1}:")
                print(f"  ID: {chunk.chunk_id}")
                print(f"  质量分数: {chunk.quality_score:.3f}")
                print(f"  相关性分数: {chunk.relevance_score:.3f}")
                print(f"  内容长度: {len(chunk.content)} 字符")
                print(f"  内容预览: {chunk.content[:100]}...")
                print()
            
            return True
        else:
            print(f"❌ 分块优化失败: {result.get('error', '未知错误')}")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


async def test_context_builder_optimizer():
    """测试上下文构建优化器"""
    print("=" * 60)
    print("测试上下文构建优化器")
    print("=" * 60)
    
    try:
        import sys
        sys.path.append('/home/qwkj/drass/services/main-app')
        from app.services.context_builder_optimizer import ContextBuilderOptimizer
        
        optimizer = ContextBuilderOptimizer(
            max_total_tokens=3000,
            max_segment_tokens=800
        )
        
        # 创建模拟分块
        from app.services.document_chunk_optimizer import DocumentChunk, ChunkType
        
        mock_chunks = []
        for i, doc in enumerate(TEST_DOCUMENTS):
            chunk = DocumentChunk(
                content=doc['text'],
                chunk_id=f"chunk_{i}",
                start_index=0,
                end_index=len(doc['text']),
                chunk_type=ChunkType.MAIN,
                quality_score=0.8,
                relevance_score=0.7,
                metadata=doc['metadata']
            )
            mock_chunks.append(chunk)
        
        query = "数据合规管理的主要要求是什么？"
        
        print(f"测试分块数量: {len(mock_chunks)}")
        print(f"查询: {query}")
        
        result = await optimizer.optimize_context_building(mock_chunks, query)
        
        if result['success']:
            print(f"✅ 上下文构建优化成功")
            
            optimized_context = result['optimized_context']
            print(f"上下文片段数量: {len(optimized_context.segments)}")
            print(f"总token数: {optimized_context.total_tokens}")
            print(f"上下文质量分数: {optimized_context.quality_score:.3f}")
            print(f"上下文相关性分数: {optimized_context.relevance_score:.3f}")
            print(f"信息密度: {optimized_context.information_density:.3f}")
            
            stats = result['stats']
            print(f"信息单元总数: {stats['total_information_units']}")
            print(f"去重后单元数: {stats['deduplicated_units']}")
            print(f"上下文片段数: {stats['context_segments']}")
            print(f"最终片段数: {stats['final_segments']}")
            print(f"处理时间: {stats['processing_time']:.2f}秒")
            
            # 显示格式化上下文
            formatted_context = optimizer.format_context_for_llm(optimized_context)
            print(f"\n格式化上下文预览:")
            print(formatted_context[:500] + "..." if len(formatted_context) > 500 else formatted_context)
            
            return True
        else:
            print(f"❌ 上下文构建优化失败: {result.get('error', '未知错误')}")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


async def test_rag_stage3_optimizer():
    """测试RAG第三阶段优化器"""
    print("=" * 60)
    print("测试RAG第三阶段优化器")
    print("=" * 60)
    
    try:
        import sys
        sys.path.append('/home/qwkj/drass/services/main-app')
        from app.services.rag_stage3_optimizer import RAGStage3Optimizer
        
        optimizer = RAGStage3Optimizer(
            chunk_size=800,
            chunk_overlap=100,
            max_context_tokens=3000,
            max_segment_tokens=800
        )
        
        test_doc = TEST_DOCUMENTS[0]
        query = "数据合规管理的基本原则和要求是什么？"
        
        print(f"测试文档: {test_doc['filename']}")
        print(f"查询: {query}")
        print(f"文档长度: {len(test_doc['text'])} 字符")
        
        result = await optimizer.optimize_rag_stage3(
            test_doc['text'],
            test_doc['metadata'],
            query
        )
        
        if result['success']:
            print(f"✅ RAG第三阶段优化成功")
            
            print(f"生成分块数量: {len(result['chunks'])}")
            print(f"上下文片段数量: {len(result['optimized_context'].segments)}")
            print(f"总token数: {result['optimized_context'].total_tokens}")
            print(f"上下文质量分数: {result['optimized_context'].quality_score:.3f}")
            print(f"上下文相关性分数: {result['optimized_context'].relevance_score:.3f}")
            print(f"信息密度: {result['optimized_context'].information_density:.3f}")
            
            stats = result['stats']
            print(f"总处理时间: {stats['total_processing_time']:.2f}秒")
            print(f"最终上下文token数: {stats['final_context_tokens']}")
            print(f"最终上下文质量: {stats['final_context_quality']:.3f}")
            print(f"最终上下文相关性: {stats['final_context_relevance']:.3f}")
            
            # 显示优化建议
            if result['recommendations']:
                print(f"\n优化建议:")
                for i, rec in enumerate(result['recommendations'], 1):
                    print(f"  {i}. {rec}")
            
            # 显示格式化上下文
            print(f"\n格式化上下文预览:")
            formatted_context = result['formatted_context']
            print(formatted_context[:800] + "..." if len(formatted_context) > 800 else formatted_context)
            
            return True
        else:
            print(f"❌ RAG第三阶段优化失败: {result.get('error', '未知错误')}")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


async def test_batch_optimization():
    """测试批量优化"""
    print("=" * 60)
    print("测试批量优化")
    print("=" * 60)
    
    try:
        import sys
        sys.path.append('/home/qwkj/drass/services/main-app')
        from app.services.rag_stage3_optimizer import RAGStage3Optimizer
        
        optimizer = RAGStage3Optimizer(
            chunk_size=600,
            chunk_overlap=80,
            max_context_tokens=2500,
            max_segment_tokens=600
        )
        
        query = "数据合规管理的主要流程和要求是什么？"
        
        print(f"测试文档数量: {len(TEST_DOCUMENTS)}")
        print(f"查询: {query}")
        
        result = await optimizer.batch_optimize_documents(TEST_DOCUMENTS, query)
        
        if result['success']:
            print(f"✅ 批量优化成功")
            
            batch_stats = result['batch_stats']
            print(f"总文档数: {batch_stats['total_documents']}")
            print(f"成功文档数: {batch_stats['successful_documents']}")
            print(f"失败文档数: {batch_stats['failed_documents']}")
            print(f"成功率: {batch_stats['success_rate']:.1%}")
            print(f"总分块数: {batch_stats['total_chunks']}")
            print(f"总上下文token数: {batch_stats['total_context_tokens']}")
            print(f"平均每文档分块数: {batch_stats['avg_chunks_per_doc']:.1f}")
            print(f"平均每文档上下文token数: {batch_stats['avg_context_tokens_per_doc']:.1f}")
            print(f"总处理时间: {batch_stats['total_processing_time']:.2f}秒")
            print(f"平均每文档处理时间: {batch_stats['avg_processing_time_per_doc']:.2f}秒")
            
            # 显示每个文档的结果
            print(f"\n各文档优化结果:")
            for i, doc_result in enumerate(result['results']):
                print(f"文档 {i+1}: {doc_result['filename']}")
                if doc_result['result']['success']:
                    chunks_count = len(doc_result['result'].get('chunks', []))
                    context_tokens = doc_result['result'].get('stats', {}).get('final_context_tokens', 0)
                    print(f"  分块数: {chunks_count}, 上下文token数: {context_tokens}")
                else:
                    print(f"  优化失败: {doc_result['result'].get('error', '未知错误')}")
            
            return True
        else:
            print(f"❌ 批量优化失败: {result.get('error', '未知错误')}")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


async def test_api_endpoints():
    """测试API端点"""
    print("=" * 60)
    print("测试API端点")
    print("=" * 60)
    
    try:
        import httpx
        
        base_url = "http://localhost:8888/api/v1/rag-stage3"
        
        # 测试健康检查
        print("测试健康检查...")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/health")
            if response.status_code == 200:
                print("✅ 健康检查通过")
                health_data = response.json()
                print(f"服务状态: {health_data['status']}")
                print(f"服务名称: {health_data['service']}")
            else:
                print(f"❌ 健康检查失败: {response.status_code}")
                return False
        
        # 测试文档优化
        print("\n测试文档优化...")
        test_doc = TEST_DOCUMENTS[0]
        optimization_request = {
            "text": test_doc['text'],
            "metadata": test_doc['metadata'],
            "query": "数据合规管理的基本原则是什么？"
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{base_url}/optimize-document",
                json=optimization_request
            )
            
            if response.status_code == 200:
                print("✅ 文档优化API测试通过")
                result = response.json()
                print(f"优化成功: {result['success']}")
                print(f"分块数量: {len(result.get('chunks', []))}")
                print(f"上下文片段数量: {len(result.get('optimized_context', {}).get('segments', []))}")
            else:
                print(f"❌ 文档优化API测试失败: {response.status_code}")
                print(f"错误信息: {response.text}")
                return False
        
        # 测试配置获取
        print("\n测试配置获取...")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/config")
            if response.status_code == 200:
                print("✅ 配置获取测试通过")
                config = response.json()
                print(f"分块大小: {config['chunk_size']}")
                print(f"分块重叠: {config['chunk_overlap']}")
                print(f"最大上下文token数: {config['max_context_tokens']}")
            else:
                print(f"❌ 配置获取测试失败: {response.status_code}")
                return False
        
        # 测试统计信息
        print("\n测试统计信息...")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/stats")
            if response.status_code == 200:
                print("✅ 统计信息测试通过")
                stats = response.json()
                print(f"总优化次数: {stats['total_optimizations']}")
                print(f"成功率: {stats['success_rate']:.1%}")
                print(f"平均处理时间: {stats['avg_processing_time']:.2f}秒")
            else:
                print(f"❌ 统计信息测试失败: {response.status_code}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ API测试失败: {e}")
        return False


async def main():
    """主测试函数"""
    print("RAG第三阶段优化测试开始")
    print("=" * 80)
    
    test_results = []
    
    # 测试文档分块优化器
    result1 = await test_document_chunk_optimizer()
    test_results.append(("文档分块优化器", result1))
    
    # 测试上下文构建优化器
    result2 = await test_context_builder_optimizer()
    test_results.append(("上下文构建优化器", result2))
    
    # 测试RAG第三阶段优化器
    result3 = await test_rag_stage3_optimizer()
    test_results.append(("RAG第三阶段优化器", result3))
    
    # 测试批量优化
    result4 = await test_batch_optimization()
    test_results.append(("批量优化", result4))
    
    # 测试API端点
    result5 = await test_api_endpoints()
    test_results.append(("API端点", result5))
    
    # 输出测试结果
    print("\n" + "=" * 80)
    print("测试结果汇总")
    print("=" * 80)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {passed}/{total} 个测试通过")
    print(f"成功率: {passed/total:.1%}")
    
    if passed == total:
        print("\n🎉 所有测试通过！RAG第三阶段优化功能正常工作。")
    else:
        print(f"\n⚠️ 有 {total-passed} 个测试失败，需要检查相关功能。")
    
    return passed == total


if __name__ == "__main__":
    asyncio.run(main())
