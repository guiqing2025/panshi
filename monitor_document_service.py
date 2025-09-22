#!/usr/bin/env python3
"""
监控文档服务行为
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

async def monitor_document_service():
    """监控文档服务行为"""
    
    print("🔍 监控文档服务行为...")
    
    # 检查持久化文件
    print(f"\n📁 持久化文件状态:")
    if document_service.documents_file.exists():
        with open(document_service.documents_file, 'r') as f:
            persisted_docs = json.load(f)
        print(f"   持久化文档数量: {len(persisted_docs)}")
        for doc_id, doc_data in persisted_docs.items():
            print(f"   - {doc_id}: {doc_data.get('filename', 'Unknown')}")
    else:
        print("   持久化文档文件不存在")
    
    # 初始化服务
    print(f"\n🔄 初始化文档服务...")
    await document_service.initialize()
    
    print(f"\n📚 初始化后状态:")
    print(f"   内存中文档数量: {len(document_service.documents)}")
    for doc_id, doc in document_service.documents.items():
        print(f"   - {doc_id}: {doc.filename} (状态: {doc.status})")
    
    # 检查是否有文档重新出现
    test_doc_id = "f1ae6a5d-9260-4afd-8aee-cb6da5d164be"
    if test_doc_id in [str(doc_id) for doc_id in document_service.documents.keys()]:
        print(f"\n⚠️ 文档 {test_doc_id} 重新出现在内存中")
        doc = document_service.documents.get(UUID(test_doc_id))
        if doc:
            print(f"   文档信息: {doc.filename}")
            print(f"   文档状态: {doc.status}")
            print(f"   存储路径: {doc.storage_path}")
            print(f"   创建时间: {doc.created_at}")
            print(f"   更新时间: {doc.updated_at}")
    else:
        print(f"\n✅ 文档 {test_doc_id} 没有重新出现")
    
    # 检查是否有其他数据源
    print(f"\n🔍 检查其他可能的数据源:")
    
    # 检查是否有其他JSON文件
    json_files = list(Path("/home/qwkj/drass/services").rglob("*.json"))
    print(f"   找到 {len(json_files)} 个JSON文件")
    
    for json_file in json_files:
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
                if isinstance(data, dict) and test_doc_id in str(data):
                    print(f"   ⚠️ 在 {json_file} 中找到文档ID")
        except:
            pass
    
    # 检查是否有其他存储位置
    print(f"\n📂 检查其他存储位置:")
    storage_paths = [
        "/home/qwkj/drass/services/main-app/data/uploads",
        "/home/qwkj/drass/services/data/uploads",
        "/home/qwkj/drass/data/uploads"
    ]
    
    for path in storage_paths:
        if Path(path).exists():
            print(f"   存储路径存在: {path}")
            docs_file = Path(path) / "documents.json"
            if docs_file.exists():
                print(f"     文档文件存在: {docs_file}")
                try:
                    with open(docs_file, 'r') as f:
                        data = json.load(f)
                        if test_doc_id in data:
                            print(f"     ⚠️ 在此文件中找到文档ID")
                except:
                    pass
        else:
            print(f"   存储路径不存在: {path}")

if __name__ == "__main__":
    asyncio.run(monitor_document_service())
