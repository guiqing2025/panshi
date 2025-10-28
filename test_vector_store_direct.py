#!/usr/bin/env python3
"""
直接测试向量存储功能
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
from app.services.vector_store import vector_store_service

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_vector_store():
    """测试向量存储功能"""
    print("🧪 开始测试向量存储...")
    print("=" * 50)
    
    # 1. 初始化向量存储
    print("\n1. 初始化向量存储...")
    try:
        await vector_store_service.initialize()
        print("✅ 向量存储初始化成功")
    except Exception as e:
        print(f"❌ 向量存储初始化失败: {e}")
        return
    
    # 2. 检查初始化状态
    print("\n2. 检查初始化状态...")
    if vector_store_service.vector_store:
        print("✅ 向量存储对象存在")
        print(f"集合名称: {vector_store_service.collection_name}")
    else:
        print("❌ 向量存储对象不存在")
        # 尝试重新初始化
        print("尝试重新初始化...")
        vector_store_service._initialize_store()
        if vector_store_service.vector_store:
            print("✅ 重新初始化成功")
        else:
            print("❌ 重新初始化失败")
            return
    
    # 3. 测试添加文档
    print("\n3. 测试添加文档...")
    test_texts = [
        "数据合规是指组织在处理、存储、传输和使用数据时，遵守相关法律法规、行业标准和内部政策的过程。",
        "个人信息保护法明确个人信息处理的基本原则，规定个人信息处理者的义务，建立个人信息保护制度。",
        "数据安全法建立数据分类分级保护制度，规范数据处理活动，加强数据安全监管。"
    ]
    
    test_metadatas = [
        {"document_id": "test-1", "chunk_index": 0, "filename": "test1.md"},
        {"document_id": "test-2", "chunk_index": 0, "filename": "test2.md"},
        {"document_id": "test-3", "chunk_index": 0, "filename": "test3.md"}
    ]
    
    try:
        vector_ids = await vector_store_service.add_documents(
            texts=test_texts,
            metadatas=test_metadatas
        )
        print(f"✅ 成功添加 {len(vector_ids)} 个文档")
        print(f"向量ID: {vector_ids}")
    except Exception as e:
        print(f"❌ 添加文档失败: {e}")
        return
    
    # 4. 测试搜索
    print("\n4. 测试搜索...")
    try:
        results = await vector_store_service.search(
            query="什么是数据合规？",
            k=3
        )
        print(f"✅ 搜索成功，找到 {len(results)} 个结果")
        for i, result in enumerate(results):
            print(f"  结果 {i+1}: {result.get('page_content', '')[:100]}...")
    except Exception as e:
        print(f"❌ 搜索失败: {e}")
    
    # 5. 获取统计信息
    print("\n5. 获取统计信息...")
    try:
        stats = await vector_store_service.get_stats()
        print(f"✅ 统计信息: {stats}")
    except Exception as e:
        print(f"❌ 获取统计信息失败: {e}")
    
    print("\n🎉 向量存储测试完成！")

if __name__ == "__main__":
    asyncio.run(test_vector_store())
