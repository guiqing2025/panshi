#!/usr/bin/env python3
"""
简单的RAG设置脚本，直接处理现有文档文件
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.vector_store import vector_store_service
from app.services.embedding_service import embedding_service

async def setup_rag():
    """设置RAG系统，处理现有文档"""
    
    print("🔄 开始设置RAG系统...")
    
    # 初始化服务
    await vector_store_service.initialize()
    await embedding_service.initialize()
    
    # 文档目录
    docs_dir = Path("/home/qwkj/drass/services/main-app/data/uploads/test-user-id/2025/09/20/")
    
    if not docs_dir.exists():
        print(f"❌ 文档目录不存在: {docs_dir}")
        return
    
    # 获取所有文档文件
    doc_files = list(docs_dir.glob("*.md")) + list(docs_dir.glob("*.txt"))
    print(f"📚 找到 {len(doc_files)} 个文档文件")
    
    processed_count = 0
    
    for doc_file in doc_files:
        try:
            print(f"\n📄 处理文档: {doc_file.name}")
            
            # 读取文档内容
            with open(doc_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"   ✅ 读取内容 ({len(content)} 字符)")
            
            # 生成嵌入向量
            embedding = await embedding_service.embed_query(content)
            print(f"   ✅ 生成嵌入向量 ({len(embedding)} 维)")
            
            # 存储到向量数据库
            metadata = {
                "filename": doc_file.name,
                "file_type": doc_file.suffix[1:],  # 去掉点号
                "user_id": "test-user-id",
                "file_path": str(doc_file)
            }
            
            await vector_store_service.add_documents(
                texts=[content],
                metadatas=[metadata],
                ids=[doc_file.stem]  # 使用文件名（不含扩展名）作为ID
            )
            print(f"   ✅ 存储到向量数据库")
            processed_count += 1
            
        except Exception as e:
            print(f"   ❌ 处理失败: {e}")
            continue
    
    print(f"\n📊 处理完成: 成功处理 {processed_count} 个文档")
    
    # 测试检索
    try:
        print(f"\n🔍 测试RAG检索...")
        test_queries = [
            "数据合规",
            "财富保险",
            "合规管理"
        ]
        
        for query in test_queries:
            print(f"\n   查询: {query}")
            results = await vector_store_service.search(query, k=2)
            print(f"   检索到: {len(results)} 个相关文档")
            
            for i, result in enumerate(results):
                if isinstance(result, dict):
                    filename = result.get('metadata', {}).get('filename', 'Unknown')
                    print(f"   {i+1}. {filename}")
                else:
                    print(f"   {i+1}. {result}")
                    
    except Exception as e:
        print(f"   ❌ 测试检索失败: {e}")

if __name__ == "__main__":
    asyncio.run(setup_rag())
