#!/usr/bin/env python3
"""
修复文档删除问题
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

async def fix_document_delete():
    """修复文档删除问题"""
    
    print("🔧 修复文档删除问题...")
    
    # 初始化服务
    await document_service.initialize()
    
    # 要删除的文档ID
    test_doc_id = "f1ae6a5d-9260-4afd-8aee-cb6da5d164be"
    user_id = "test-user-id"
    
    print(f"\n📋 修复前状态:")
    print(f"   文档ID: {test_doc_id}")
    print(f"   用户ID: {user_id}")
    print(f"   内存中文档数量: {len(document_service.documents)}")
    
    # 检查文档是否存在
    doc = document_service.documents.get(UUID(test_doc_id))
    if doc:
        print(f"   文档存在: {doc.filename}")
        print(f"   文档状态: {doc.status}")
        print(f"   存储路径: {doc.storage_path}")
        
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
    else:
        print("   文档不存在")
    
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
        # 手动删除文件
        try:
            os.remove(doc.storage_path)
            print("   ✅ 手动删除文件成功")
        except Exception as e:
            print(f"   ❌ 手动删除文件失败: {e}")
    else:
        print("   ✅ 文件已从文件系统中删除")
    
    # 强制保存持久化文件
    print(f"\n💾 强制保存持久化文件...")
    try:
        await document_service._save_documents()
        print("   ✅ 持久化文件保存成功")
    except Exception as e:
        print(f"   ❌ 持久化文件保存失败: {e}")
    
    # 最终验证
    print(f"\n🔍 最终验证:")
    print(f"   内存中文档数量: {len(document_service.documents)}")
    
    # 检查文档是否重新出现
    doc_final = document_service.documents.get(UUID(test_doc_id))
    if doc_final:
        print("   ⚠️ 文档重新出现在内存中")
    else:
        print("   ✅ 文档没有重新出现")
    
    # 检查持久化文件
    if document_service.documents_file.exists():
        with open(document_service.documents_file, 'r') as f:
            persisted_docs = json.load(f)
        if test_doc_id in persisted_docs:
            print("   ⚠️ 文档重新出现在持久化文件中")
        else:
            print("   ✅ 文档没有重新出现在持久化文件中")

if __name__ == "__main__":
    asyncio.run(fix_document_delete())
