#!/usr/bin/env python3
"""
测试文档删除功能
"""

import os
import sys
import asyncio
from uuid import UUID

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.document_service import document_service

async def test_delete_document():
    """测试文档删除功能"""
    
    print("🧪 测试文档删除功能...")
    
    # 初始化服务
    await document_service.initialize()
    
    # 获取要删除的文档ID
    test_doc_id = "f1ae6a5d-9260-4afd-8aee-cb6da5d164be"
    user_id = "test-user-id"
    
    print(f"\n📋 删除前状态:")
    print(f"   文档ID: {test_doc_id}")
    print(f"   用户ID: {user_id}")
    print(f"   内存中文档数量: {len(document_service.documents)}")
    
    # 检查文档是否存在
    doc = document_service.documents.get(UUID(test_doc_id))
    if doc:
        print(f"   文档存在: {doc.filename}")
        print(f"   文档用户ID: {doc.user_id}")
        print(f"   文档状态: {doc.status}")
    else:
        print("   文档不存在")
        return
    
    # 执行删除
    print(f"\n🗑️ 执行删除操作...")
    try:
        success = await document_service.delete_document(
            user_id=user_id,
            document_id=UUID(test_doc_id)
        )
        
        if success:
            print("   ✅ 删除成功")
        else:
            print("   ❌ 删除失败")
            
    except Exception as e:
        print(f"   ❌ 删除异常: {e}")
    
    # 检查删除后状态
    print(f"\n📋 删除后状态:")
    print(f"   内存中文档数量: {len(document_service.documents)}")
    
    # 检查文档是否还存在
    doc_after = document_service.documents.get(UUID(test_doc_id))
    if doc_after:
        print("   ⚠️ 文档仍然存在于内存中")
    else:
        print("   ✅ 文档已从内存中删除")
    
    # 检查持久化文件
    import json
    if document_service.documents_file.exists():
        with open(document_service.documents_file, 'r') as f:
            persisted_docs = json.load(f)
        if test_doc_id in persisted_docs:
            print("   ⚠️ 文档仍然存在于持久化文件中")
        else:
            print("   ✅ 文档已从持久化文件中删除")

if __name__ == "__main__":
    asyncio.run(test_delete_document())
