#!/usr/bin/env python3
"""
调试文档服务状态
"""

import os
import sys
import asyncio
import json
from pathlib import Path

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.document_service import document_service

async def debug_document_service():
    """调试文档服务状态"""
    
    print("🔍 调试文档服务状态...")
    
    # 初始化服务
    await document_service.initialize()
    
    print(f"\n📊 文档服务状态:")
    print(f"   初始化状态: {document_service._initialized}")
    print(f"   存储路径: {document_service.storage_path}")
    print(f"   文档文件: {document_service.documents_file}")
    print(f"   文件夹文件: {document_service.folders_file}")
    
    print(f"\n📚 内存中的文档:")
    print(f"   文档数量: {len(document_service.documents)}")
    for doc_id, doc in document_service.documents.items():
        print(f"   - {doc_id}: {doc.filename} (用户: {doc.user_id}, 状态: {doc.status})")
    
    print(f"\n📁 内存中的文件夹:")
    print(f"   文件夹数量: {len(document_service.folders)}")
    for folder_id, folder in document_service.folders.items():
        print(f"   - {folder_id}: {folder.name} (用户: {folder.user_id})")
    
    # 检查持久化文件
    print(f"\n💾 持久化文件状态:")
    if document_service.documents_file.exists():
        with open(document_service.documents_file, 'r') as f:
            persisted_docs = json.load(f)
        print(f"   持久化文档数量: {len(persisted_docs)}")
        for doc_id, doc_data in persisted_docs.items():
            print(f"   - {doc_id}: {doc_data.get('filename', 'Unknown')} (用户: {doc_data.get('user_id', 'Unknown')})")
    else:
        print("   持久化文档文件不存在")
    
    if document_service.folders_file.exists():
        with open(document_service.folders_file, 'r') as f:
            persisted_folders = json.load(f)
        print(f"   持久化文件夹数量: {len(persisted_folders)}")
    else:
        print("   持久化文件夹文件不存在")
    
    # 测试获取用户文档
    print(f"\n👤 测试用户文档获取:")
    try:
        user_docs = await document_service.get_user_documents(
            user_id="test-user-id",
            skip=0,
            limit=10
        )
        print(f"   获取到 {len(user_docs)} 个用户文档")
        for doc in user_docs:
            print(f"   - {doc.id}: {doc.filename} (状态: {doc.status})")
    except Exception as e:
        print(f"   获取用户文档失败: {e}")

if __name__ == "__main__":
    asyncio.run(debug_document_service())
