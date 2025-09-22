#!/usr/bin/env python3
"""
重新处理知识库文档，确保它们被正确向量化存储到ChromaDB中
"""

import os
import sys
import asyncio
import json
from pathlib import Path

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.vector_store import vector_store_service
from app.services.embedding_service import embedding_service
from app.services.document_service import document_service

async def reprocess_documents():
    """重新处理所有文档，确保向量化存储"""
    
    print("🔄 开始重新处理知识库文档...")
    
    # 初始化服务
    await vector_store_service.initialize()
    await embedding_service.initialize()
    await document_service.initialize()
    
    # 获取所有文档
    documents = await document_service.get_user_documents(user_id="test-user-id", skip=0, limit=100)
    
    print(f"📚 找到 {len(documents)} 个文档需要处理")
    
    processed_count = 0
    failed_count = 0
    
    for doc in documents:
        try:
            print(f"\n📄 处理文档: {doc.filename}")
            print(f"   ID: {doc.id}")
            print(f"   类型: {doc.file_type}")
            print(f"   状态: {doc.status}")
            
            # 检查文档文件是否存在
            doc_path = Path(doc.storage_path) if hasattr(doc, 'storage_path') else None
            if not doc_path or not doc_path.exists():
                print(f"   ❌ 文档文件不存在: {doc_path}")
                failed_count += 1
                continue
            
            # 读取文档内容
            try:
                with open(doc_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                print(f"   ✅ 成功读取文档内容 ({len(content)} 字符)")
            except Exception as e:
                print(f"   ❌ 读取文档失败: {e}")
                failed_count += 1
                continue
            
            # 生成嵌入向量
            try:
                embedding = await embedding_service.embed_query(content)
                print(f"   ✅ 成功生成嵌入向量 ({len(embedding)} 维)")
            except Exception as e:
                print(f"   ❌ 生成嵌入向量失败: {e}")
                failed_count += 1
                continue
            
            # 存储到向量数据库
            try:
                metadata = {
                    "document_id": str(doc.id),
                    "filename": doc.filename,
                    "file_type": doc.file_type,
                    "user_id": "test-user-id",
                    "created_at": doc.created_at.isoformat() if hasattr(doc, 'created_at') else None
                }
                
                await vector_store_service.add_documents(
                    texts=[content],
                    metadatas=[metadata],
                    ids=[str(doc.id)]
                )
                print(f"   ✅ 成功存储到向量数据库")
                processed_count += 1
                
            except Exception as e:
                print(f"   ❌ 存储到向量数据库失败: {e}")
                failed_count += 1
                continue
                
        except Exception as e:
            print(f"   ❌ 处理文档时发生错误: {e}")
            failed_count += 1
            continue
    
    print(f"\n📊 处理完成:")
    print(f"   ✅ 成功处理: {processed_count} 个文档")
    print(f"   ❌ 处理失败: {failed_count} 个文档")
    
    # 验证向量存储
    try:
        # 测试检索
        test_query = "数据合规"
        results = await vector_store_service.search(test_query, k=3)
        print(f"\n🔍 测试检索结果:")
        print(f"   查询: {test_query}")
        print(f"   检索到: {len(results)} 个相关文档")
        
        for i, result in enumerate(results):
            print(f"   {i+1}. {result.metadata.get('filename', 'Unknown')} (相似度: {getattr(result, 'score', 0):.3f})")
            
    except Exception as e:
        print(f"   ❌ 测试检索失败: {e}")

if __name__ == "__main__":
    asyncio.run(reprocess_documents())
