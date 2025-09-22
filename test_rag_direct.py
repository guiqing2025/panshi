#!/usr/bin/env python3
"""
直接测试RAG检索功能 - 绕过API服务
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
from app.core.config import settings
from app.services.vector_store_optimized import optimized_vector_store_service
from app.chains.optimized_rag_chain import OptimizedRAGChain
from app.services.llm_service_enhanced import unified_llm_service

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_rag_direct():
    """直接测试RAG功能"""
    
    print("🔍 直接测试RAG检索功能...")
    
    try:
        # 1. 初始化向量存储
        print("\n1. 初始化向量存储...")
        await optimized_vector_store_service.initialize()
        print(f"✅ 向量存储初始化成功")
        print(f"   集合名称: {optimized_vector_store_service.collection_name}")
        print(f"   初始化状态: {optimized_vector_store_service._initialized}")
        
        # 2. 检查向量存储状态
        print("\n2. 检查向量存储状态...")
        if optimized_vector_store_service.vector_store:
            print("✅ 向量存储对象存在")
            
            # 尝试获取统计信息
            try:
                if hasattr(optimized_vector_store_service.vector_store, '_collection'):
                    collection = optimized_vector_store_service.vector_store._collection
                    count = collection.count()
                    print(f"   文档数量: {count}")
                else:
                    print("   无法获取文档数量（_collection属性不存在）")
            except Exception as e:
                print(f"   获取文档数量失败: {e}")
        else:
            print("❌ 向量存储对象不存在")
            return False
        
        # 3. 测试向量搜索
        print("\n3. 测试向量搜索...")
        try:
            # 直接使用向量存储进行搜索
            docs = optimized_vector_store_service.vector_store.similarity_search("数据合规", k=3)
            print(f"✅ 向量搜索成功，找到 {len(docs)} 个文档")
            
            if docs:
                for i, doc in enumerate(docs[:2]):
                    print(f"   文档{i+1}: {doc.page_content[:100]}...")
            else:
                print("   未找到相关文档")
        except Exception as e:
            print(f"❌ 向量搜索失败: {e}")
            return False
        
        # 4. 初始化LLM服务
        print("\n4. 初始化LLM服务...")
        try:
            llm = unified_llm_service
            print("✅ LLM服务初始化成功")
        except Exception as e:
            print(f"❌ LLM服务初始化失败: {e}")
            return False
        
        # 5. 创建RAG链
        print("\n5. 创建RAG链...")
        try:
            rag_chain = OptimizedRAGChain(
                llm=llm,
                vector_store=optimized_vector_store_service.vector_store,
                max_docs=3,
                similarity_threshold=0.7
            )
            print("✅ RAG链创建成功")
        except Exception as e:
            print(f"❌ RAG链创建失败: {e}")
            return False
        
        # 6. 测试RAG查询
        print("\n6. 测试RAG查询...")
        try:
            result = await rag_chain.ainvoke({"input": "什么是数据合规？"})
            print("✅ RAG查询成功")
            print(f"   回答长度: {len(result.get('answer', ''))} 字符")
            print(f"   检索文档数: {len(result.get('context', []))}")
            print(f"   性能信息: {result.get('performance', {})}")
            
            if result.get('answer'):
                print(f"   回答内容: {result['answer'][:200]}...")
            
            return True
            
        except Exception as e:
            print(f"❌ RAG查询失败: {e}")
            return False
            
    except Exception as e:
        print(f"❌ 测试过程中出现异常: {e}")
        return False

async def main():
    """主函数"""
    print("🚀 开始直接测试RAG检索功能...")
    
    success = await test_rag_direct()
    
    if success:
        print("\n🎉 RAG检索功能测试成功！")
        print("   配置修复有效，RAG功能正常工作")
    else:
        print("\n❌ RAG检索功能测试失败")
        print("   需要进一步检查配置或依赖问题")
    
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)