#!/usr/bin/env python3
"""
完整的文档删除测试
"""

import os
import sys
import asyncio
import json
from uuid import UUID
from pathlib import Path

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.document_service import document_service

async def complete_delete_test():
    """完整的文档删除测试"""
    
    print("🧪 完整文档删除测试...")
    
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
        print(f"   存储路径: {doc.storage_path}")
        
        # 检查文件是否存在
        if Path(doc.storage_path).exists():
            print(f"   文件存在: {doc.storage_path}")
        else:
            print(f"   文件不存在: {doc.storage_path}")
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
    if document_service.documents_file.exists():
        with open(document_service.documents_file, 'r') as f:
            persisted_docs = json.load(f)
        if test_doc_id in persisted_docs:
            print("   ⚠️ 文档仍然存在于持久化文件中")
        else:
            print("   ✅ 文档已从持久化文件中删除")
    
    # 检查文件系统中的文件
    if doc and Path(doc.storage_path).exists():
        print("   ⚠️ 文件仍然存在于文件系统中")
    else:
        print("   ✅ 文件已从文件系统中删除")
    
    # 等待一段时间，然后再次检查
    print(f"\n⏳ 等待5秒后再次检查...")
    await asyncio.sleep(5)
    
    # 重新初始化服务（模拟服务重启）
    print(f"\n🔄 重新初始化服务...")
    document_service._initialized = False
    document_service.documents.clear()
    document_service.folders.clear()
    await document_service.initialize()
    
    print(f"\n📋 重新初始化后状态:")
    print(f"   内存中文档数量: {len(document_service.documents)}")
    
    # 检查文档是否重新出现
    doc_reloaded = document_service.documents.get(UUID(test_doc_id))
    if doc_reloaded:
        print("   ⚠️ 文档重新出现在内存中")
        print(f"   文档状态: {doc_reloaded.status}")
    else:
        print("   ✅ 文档没有重新出现")

if __name__ == "__main__":
    asyncio.run(complete_delete_test())
