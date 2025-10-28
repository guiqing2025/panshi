#!/usr/bin/env python3
"""
调试上传问题
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
from app.services.vector_store import vector_store_service
from app.services.document_service import document_service

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def debug_vector_store():
    """调试向量存储"""
    print("🔍 调试向量存储...")
    print("=" * 50)
    
    # 1. 检查初始化状态
    print("\n1. 检查初始化状态...")
    print(f"vector_store_service._initialized: {vector_store_service._initialized}")
    print(f"vector_store_service.vector_store: {vector_store_service.vector_store}")
    print(f"vector_store_service.collection_name: {vector_store_service.collection_name}")
    
    # 2. 尝试初始化
    print("\n2. 尝试初始化...")
    try:
        await vector_store_service.initialize()
        print("✅ 初始化完成")
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
    
    # 3. 检查初始化后状态
    print("\n3. 检查初始化后状态...")
    print(f"vector_store_service._initialized: {vector_store_service._initialized}")
    print(f"vector_store_service.vector_store: {vector_store_service.vector_store}")
    
    # 4. 测试添加文档
    print("\n4. 测试添加文档...")
    try:
        test_texts = ["测试文档内容"]
        test_metadatas = [{"test": "metadata"}]
        
        result = await vector_store_service.add_documents(
            texts=test_texts,
            metadatas=test_metadatas
        )
        
        print(f"添加文档结果: {result}")
        print(f"结果类型: {type(result)}")
        
        if result is False:
            print("❌ 返回了False")
        elif isinstance(result, list):
            print(f"✅ 返回了列表，长度: {len(result)}")
        else:
            print(f"⚠️ 返回了其他类型: {type(result)}")
            
    except Exception as e:
        print(f"❌ 添加文档异常: {e}")
    
    # 5. 检查文档服务
    print("\n5. 检查文档服务...")
    print(f"document_service: {document_service}")
    
    print("\n🎉 调试完成！")

if __name__ == "__main__":
    asyncio.run(debug_vector_store())
