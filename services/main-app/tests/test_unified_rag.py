"""
统一RAG服务测试
"""

import pytest
import asyncio
from app.services.unified_rag_service import (
    unified_rag_service,
    RAGRequest,
    RAGResponse
)


@pytest.mark.asyncio
async def test_unified_rag_initialization():
    """测试UnifiedRAGService初始化"""
    try:
        await unified_rag_service.initialize()
        assert unified_rag_service._initialized == True
        print("✅ UnifiedRAGService初始化成功")
    except Exception as e:
        print(f"❌ UnifiedRAGService初始化失败: {e}")
        raise


@pytest.mark.asyncio
async def test_unified_rag_query():
    """测试UnifiedRAGService查询"""
    try:
        # 确保服务已初始化
        if not unified_rag_service._initialized:
            await unified_rag_service.initialize()
        
        # 创建测试请求
        request = RAGRequest(
            query="什么是数据合规？",
            top_k=10,
            rerank_k=3,
            use_reranking=True
        )
        
        # 执行查询
        response = await unified_rag_service.query(request)
        
        # 验证响应
        assert response is not None
        assert isinstance(response, RAGResponse)
        assert response.query == request.query
        assert len(response.stages_completed) > 0
        
        print(f"✅ RAG查询成功")
        print(f"   - 响应长度: {len(response.response)}")
        print(f"   - 检索文档数: {response.documents_retrieved}")
        print(f"   - 使用文档数: {response.documents_used}")
        print(f"   - 总耗时: {response.total_time_ms:.2f}ms")
        print(f"   - 阶段: {response.stages_completed}")
        
    except Exception as e:
        print(f"❌ RAG查询失败: {e}")
        raise


@pytest.mark.asyncio
async def test_unified_rag_without_reranking():
    """测试不使用Reranking的查询"""
    try:
        if not unified_rag_service._initialized:
            await unified_rag_service.initialize()
        
        request = RAGRequest(
            query="测试查询",
            top_k=10,
            rerank_k=5,
            use_reranking=False  # 不使用Reranking
        )
        
        response = await unified_rag_service.query(request)
        
        assert response is not None
        assert "reranking" not in response.stages_completed or response.reranking_time_ms == 0.0
        
        print("✅ 不使用Reranking的查询成功")
        
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        raise


@pytest.mark.asyncio
async def test_unified_rag_stats():
    """测试统计信息"""
    try:
        stats = unified_rag_service.get_stats()
        
        assert stats is not None
        assert "total_queries" in stats
        assert "initialized" in stats
        
        print("✅ 统计信息获取成功")
        print(f"   - 总查询数: {stats.get('total_queries', 0)}")
        print(f"   - 成功查询数: {stats.get('successful_queries', 0)}")
        
    except Exception as e:
        print(f"❌ 获取统计信息失败: {e}")
        raise


if __name__ == "__main__":
    # 运行测试
    asyncio.run(test_unified_rag_initialization())
    asyncio.run(test_unified_rag_query())
    asyncio.run(test_unified_rag_without_reranking())
    asyncio.run(test_unified_rag_stats())
    print("\n✅ 所有测试完成")

