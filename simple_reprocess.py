#!/usr/bin/env python3
"""
简化的文档重新处理脚本
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
from pathlib import Path
from app.core.config import settings
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import chromadb

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def simple_reprocess():
    """简化的文档重新处理"""
    
    print("🚀 开始简化的文档重新处理...")
    
    try:
        # 1. 创建向量存储
        print("\n1. 创建向量存储...")
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        client = chromadb.HttpClient(
            host=getattr(settings, 'CHROMA_SERVER_HOST', 'localhost'),
            port=getattr(settings, 'CHROMA_SERVER_PORT', 8005)
        )
        
        collection_name = getattr(settings, 'VECTOR_STORE_COLLECTION', 'compliance_docs')
        vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            client=client,
            collection_metadata={"hnsw:space": "cosine"}
        )
        print("✅ 向量存储创建成功")
        
        # 2. 查找文档
        print("\n2. 查找文档...")
        upload_dir = Path("/home/qwkj/drass/services/main-app/data/uploads")
        documents = []
        
        for file_path in upload_dir.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in ['.txt', '.md']:
                documents.append(file_path)
        
        print(f"✅ 找到 {len(documents)} 个文本文档")
        
        # 3. 处理文档
        print("\n3. 处理文档...")
        processed_count = 0
        failed_count = 0
        
        for i, doc_path in enumerate(documents[:10], 1):  # 只处理前10个文档
            try:
                print(f"   [{i}/{min(10, len(documents))}] 处理: {doc_path.name}")
                
                # 读取文档内容
                with open(doc_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if len(content.strip()) < 50:
                    print(f"     跳过（内容太短）")
                    continue
                
                # 简单分块
                paragraphs = content.split('\n\n')
                chunks = []
                
                for j, paragraph in enumerate(paragraphs):
                    if len(paragraph.strip()) > 50:
                        chunks.append(paragraph.strip())
                
                if not chunks:
                    print(f"     跳过（没有有效块）")
                    continue
                
                # 添加到向量存储
                metadatas = [{"source": doc_path.name, "chunk_id": j} for j in range(len(chunks))]
                ids = vector_store.add_texts(texts=chunks, metadatas=metadatas)
                
                if ids:
                    print(f"     ✅ 成功存储 {len(ids)} 个块")
                    processed_count += 1
                else:
                    print(f"     ❌ 存储失败")
                    failed_count += 1
                    
            except Exception as e:
                print(f"     ❌ 处理失败: {e}")
                failed_count += 1
        
        # 4. 测试搜索
        print("\n4. 测试搜索...")
        docs = vector_store.similarity_search("数据合规", k=3)
        print(f"✅ 搜索测试成功: 找到 {len(docs)} 个文档")
        
        for i, doc in enumerate(docs[:2]):
            print(f"   文档{i+1}: {doc.page_content[:100]}...")
        
        # 5. 输出统计
        print(f"\n📊 处理统计:")
        print(f"   处理成功: {processed_count}")
        print(f"   处理失败: {failed_count}")
        
        return processed_count > 0
        
    except Exception as e:
        print(f"❌ 处理过程中出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    success = await simple_reprocess()
    
    if success:
        print("\n🎉 文档重新处理完成！")
        print("   现在可以测试RAG检索功能")
    else:
        print("\n❌ 文档重新处理失败")
    
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)

