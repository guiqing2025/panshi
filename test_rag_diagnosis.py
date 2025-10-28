#!/usr/bin/env python3
"""
RAG诊断测试脚本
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

async def test_rag_diagnosis():
    """测试RAG诊断"""
    
    print("🔍 开始RAG诊断测试...")
    
    try:
        # 1. 测试RAG服务初始化
        print("\n1. 测试RAG服务初始化...")
        await simple_rag_service.initialize()
        print("✅ RAG服务初始化成功")
        
        # 2. 测试向量存储连接
        print("\n2. 测试向量存储连接...")
        if simple_rag_service.vector_store:
            print("✅ 向量存储连接成功")
            
            # 测试检索
            print("\n3. 测试文档检索...")
            docs = await simple_rag_service.retriever.ainvoke("数据合规")
            print(f"✅ 检索到 {len(docs)} 个文档")
            
            if docs:
                print(f"   第一个文档内容: {docs[0].page_content[:100]}...")
        else:
            print("❌ 向量存储连接失败")
            return
        
        # 4. 测试完整问答
        print("\n4. 测试完整问答...")
        result = await simple_rag_service.ask_question("什么是数据合规？")
        
        print(f"✅ 问答测试成功:")
        print(f"   回答: {result.get('answer', '')[:200]}...")
        print(f"   响应时间: {result.get('response_time', 0):.2f}秒")
        print(f"   检索文档数: {result.get('docs_retrieved', 0)}")
        
    except Exception as e:
        print(f"❌ RAG诊断测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_rag_diagnosis())
