#!/usr/bin/env python3
"""
调试向量存储服务
"""

import asyncio
import sys
import os

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def debug_vector_store():
    """调试向量存储服务"""
    print("=== 向量存储服务调试 ===")
    
    try:
        # 导入向量存储服务
        from app.services.vector_store import vector_store_service
        print("✅ 成功导入向量存储服务")
        
        # 检查初始化状态
        print(f"初始化状态: {vector_store_service._initialized}")
        print(f"集合名称: {vector_store_service.collection_name}")
        print(f"向量存储对象: {vector_store_service.vector_store}")
        
        # 尝试初始化
        print("\n--- 尝试初始化向量存储服务 ---")
        await vector_store_service.initialize()
        print(f"初始化后状态: {vector_store_service._initialized}")
        print(f"向量存储对象: {vector_store_service.vector_store}")
        
        # 检查健康状态
        print("\n--- 检查健康状态 ---")
        health = await vector_store_service.health_check()
        print(f"健康状态: {health}")
        
        # 尝试添加测试文档
        print("\n--- 尝试添加测试文档 ---")
        test_docs = ["这是一个测试文档", "这是另一个测试文档"]
        test_metadatas = [{"source": "test1"}, {"source": "test2"}]
        
        result = await vector_store_service.add_documents(test_docs, test_metadatas)
        print(f"添加文档结果: {result}")
        
        # 尝试搜索
        print("\n--- 尝试搜索 ---")
        search_results = await vector_store_service.search("测试", k=5)
        print(f"搜索结果: {search_results}")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_vector_store())