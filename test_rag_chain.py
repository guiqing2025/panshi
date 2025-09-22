#!/usr/bin/env python3
"""
测试RAG链
"""

import asyncio
import sys
import os

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def test_rag_chain():
    """测试RAG链"""
    print("=== RAG链测试 ===")
    
    try:
        # 导入RAG优化服务
        from app.services.rag_optimization_service import rag_optimization_service
        print("✅ 成功导入RAG优化服务")
        
        # 检查初始化状态
        print(f"初始化状态: {rag_optimization_service._initialized}")
        print(f"RAG链数量: {len(rag_optimization_service.rag_chains)}")
        
        # 尝试初始化
        print("\n--- 尝试初始化RAG优化服务 ---")
        await rag_optimization_service.initialize()
        print(f"初始化后状态: {rag_optimization_service._initialized}")
        print(f"RAG链数量: {len(rag_optimization_service.rag_chains)}")
        
        # 检查健康状态
        print("\n--- 检查健康状态 ---")
        health = await rag_optimization_service.health_check()
        print(f"健康状态: {health}")
        
        # 尝试查询
        print("\n--- 尝试RAG查询 ---")
        query = "基于知识库的文档，介绍一下万年青星河"
        result = await rag_optimization_service.optimized_query(query, response_type="standard")
        print(f"查询结果: {result}")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_rag_chain())
