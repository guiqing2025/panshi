#!/usr/bin/env python3
"""
直接测试simple_rag_service
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
from app.services.simple_rag_service import simple_rag_service

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_simple_rag():
    """测试simple_rag_service"""
    print("🧪 开始测试Simple RAG服务...")
    print("=" * 50)
    
    # 1. 初始化RAG服务
    print("\n1. 初始化RAG服务...")
    try:
        await simple_rag_service.initialize()
        print("✅ RAG服务初始化成功")
    except Exception as e:
        print(f"❌ RAG服务初始化失败: {e}")
        return
    
    # 2. 检查向量存储状态
    print("\n2. 检查向量存储状态...")
    # 等待一下让初始化完成
    await asyncio.sleep(2)
    
    if simple_rag_service.vector_store:
        print("✅ 向量存储存在")
        try:
            # 获取集合信息
            collection = simple_rag_service.vector_store._collection
            count = collection.count()
            print(f"当前文档数量: {count}")
        except Exception as e:
            print(f"获取集合信息失败: {e}")
    else:
        print("❌ 向量存储不存在")
        print("尝试手动初始化向量存储...")
        await simple_rag_service._init_vector_store()
        if simple_rag_service.vector_store:
            print("✅ 手动初始化成功")
            try:
                collection = simple_rag_service.vector_store._collection
                count = collection.count()
                print(f"当前文档数量: {count}")
            except Exception as e:
                print(f"获取集合信息失败: {e}")
        else:
            print("❌ 手动初始化失败")
            return
    
    # 3. 直接添加测试文档到向量存储
    print("\n3. 直接添加测试文档...")
    test_docs = [
        "数据合规是指组织在处理、存储、传输和使用数据时，遵守相关法律法规、行业标准和内部政策的过程。",
        "个人信息保护法明确个人信息处理的基本原则，规定个人信息处理者的义务，建立个人信息保护制度。",
        "数据安全法建立数据分类分级保护制度，规范数据处理活动，加强数据安全监管。"
    ]
    
    try:
        # 直接使用向量存储添加文档
        from langchain.schema import Document
        docs = [
            Document(
                page_content=text,
                metadata={"document_id": f"test-{i}", "filename": f"test{i}.md"}
            )
            for i, text in enumerate(test_docs)
        ]
        
        vector_ids = simple_rag_service.vector_store.add_documents(docs)
        print(f"✅ 成功添加 {len(vector_ids)} 个文档")
        print(f"向量ID: {vector_ids}")
        
        # 检查添加后的数量
        new_count = collection.count()
        print(f"添加后文档数量: {new_count}")
        
    except Exception as e:
        print(f"❌ 添加文档失败: {e}")
        return
    
    # 4. 测试RAG问答
    print("\n4. 测试RAG问答...")
    test_questions = [
        "什么是数据合规？",
        "个人信息保护法有什么规定？",
        "数据安全法的主要内容是什么？"
    ]
    
    for question in test_questions:
        try:
            print(f"\n问题: {question}")
            result = await simple_rag_service.ask_question(question)
            
            answer = result.get("answer", "")
            docs_retrieved = result.get("docs_retrieved", 0)
            
            print(f"✅ 检索到 {docs_retrieved} 个文档")
            print(f"回答: {answer[:200]}...")
            
        except Exception as e:
            print(f"❌ 问答失败: {e}")
    
    print("\n🎉 Simple RAG测试完成！")

if __name__ == "__main__":
    asyncio.run(test_simple_rag())
