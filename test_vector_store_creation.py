#!/usr/bin/env python3
"""
测试向量存储创建
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
from app.core.config import settings
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import chromadb

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_vector_store_creation():
    """测试向量存储创建"""
    
    print("🔍 测试向量存储创建...")
    
    try:
        # 1. 创建嵌入模型
        print("\n1. 创建嵌入模型...")
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        print("✅ 嵌入模型创建成功")
        
        # 2. 创建ChromaDB客户端
        print("\n2. 创建ChromaDB客户端...")
        client = chromadb.HttpClient(
            host=getattr(settings, 'CHROMA_SERVER_HOST', 'localhost'),
            port=getattr(settings, 'CHROMA_SERVER_PORT', 8005)
        )
        
        # 测试连接
        heartbeat = client.heartbeat()
        print(f"✅ ChromaDB客户端创建成功: {heartbeat}")
        
        # 3. 创建向量存储
        print("\n3. 创建向量存储...")
        collection_name = getattr(settings, 'VECTOR_STORE_COLLECTION', 'compliance_docs')
        
        vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            client=client,
            collection_metadata={"hnsw:space": "cosine"}
        )
        print("✅ 向量存储创建成功")
        
        # 4. 测试添加文档
        print("\n4. 测试添加文档...")
        test_texts = ["这是一个测试文档", "数据合规管理很重要"]
        test_metadatas = [{"source": "test1"}, {"source": "test2"}]
        
        ids = vector_store.add_texts(texts=test_texts, metadatas=test_metadatas)
        print(f"✅ 添加文档成功: {ids}")
        
        # 5. 测试搜索
        print("\n5. 测试搜索...")
        docs = vector_store.similarity_search("数据合规", k=2)
        print(f"✅ 搜索成功: 找到 {len(docs)} 个文档")
        
        for i, doc in enumerate(docs):
            print(f"   文档{i+1}: {doc.page_content}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    print("🚀 开始测试向量存储创建...")
    
    success = await test_vector_store_creation()
    
    if success:
        print("\n🎉 向量存储创建测试成功！")
        print("   向量存储功能正常工作")
    else:
        print("\n❌ 向量存储创建测试失败")
        print("   需要检查配置或依赖问题")
    
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)

