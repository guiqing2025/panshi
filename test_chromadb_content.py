#!/usr/bin/env python3
"""
测试ChromaDB中的文档内容
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import chromadb

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_chromadb_content():
    """测试ChromaDB中的文档内容"""
    
    print("🔍 检查ChromaDB中的文档内容...")
    
    try:
        # 1. 创建嵌入模型
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # 2. 连接ChromaDB
        client = chromadb.HttpClient(
            host='localhost',
            port=8005
        )
        
        # 3. 获取compliance_docs集合
        collection = client.get_collection("compliance_docs")
        
        # 4. 获取一些文档样本
        print(f"\n📊 集合统计:")
        print(f"   文档总数: {collection.count()}")
        
        # 5. 获取前10个文档
        print(f"\n📄 文档样本:")
        results = collection.get(limit=10, include=['documents', 'metadatas'])
        
        for i, (doc, metadata) in enumerate(zip(results['documents'], results['metadatas'])):
            print(f"\n--- 文档 {i+1} ---")
            print(f"内容: {doc[:200]}...")
            print(f"元数据: {metadata}")
        
        # 6. 测试搜索功能
        print(f"\n🔍 测试搜索功能:")
        search_results = collection.query(
            query_texts=["数据合规"],
            n_results=3,
            include=['documents', 'metadatas', 'distances']
        )
        
        print(f"搜索'数据合规'的结果:")
        for i, (doc, metadata, distance) in enumerate(zip(
            search_results['documents'][0], 
            search_results['metadatas'][0], 
            search_results['distances'][0]
        )):
            print(f"\n--- 搜索结果 {i+1} (相似度: {1-distance:.3f}) ---")
            print(f"内容: {doc[:300]}...")
            print(f"元数据: {metadata}")
        
    except Exception as e:
        print(f"❌ 检查失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_chromadb_content())
