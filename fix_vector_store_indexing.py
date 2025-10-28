#!/usr/bin/env python3
"""
修复向量存储索引问题 - 将完整的文档内容重新索引到向量存储中
"""

import asyncio
import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

async def fix_vector_store_indexing():
    """修复向量存储索引问题"""
    try:
        from app.services.document_service import document_service
        from app.services.simple_rag_service import simple_rag_service
        
        print("开始修复向量存储索引问题...")
        
        # 初始化服务
        await document_service.initialize()
        await simple_rag_service.initialize()
        
        print("✅ 服务初始化完成")
        
        # 获取所有用户的文档
        user_ids = ['test-user-id', '550e8400-e29b-41d4-a716-446655440000']
        
        for user_id in user_ids:
            print(f"\n处理用户ID: {user_id}")
            
            # 获取用户的文档
            docs = await document_service.get_user_documents(user_id)
            print(f"找到 {len(docs)} 个文档")
            
            for doc in docs:
                if doc.status.value == 'completed' and doc.extracted_text:
                    print(f"\n处理文档: {doc.filename}")
                    print(f"文档ID: {doc.id}")
                    print(f"内容长度: {len(doc.extracted_text)} 字符")
                    
                    # 将文档内容添加到向量存储
                    try:
                        # 创建文档对象
                        from langchain_core.documents import Document
                        
                        # 构建完整的文档内容
                        full_content = f"""
文档标题: {doc.filename}
文档ID: {doc.id}
用户ID: {user_id}

{doc.extracted_text}
"""
                        
                        # 创建文档对象
                        document = Document(
                            page_content=full_content,
                            metadata={
                                'document_id': str(doc.id),
                                'user_id': user_id,
                                'filename': doc.filename,
                                'source': f'document_{doc.id}',
                                'content_length': len(doc.extracted_text)
                            }
                        )
                        
                        # 添加到向量存储
                        simple_rag_service.vector_store.add_documents([document])
                        print(f"✅ 文档已添加到向量存储")
                        
                    except Exception as e:
                        print(f"❌ 添加文档到向量存储失败: {e}")
        
        print("\n✅ 向量存储索引修复完成")
        
        # 测试检索
        print("\n测试检索...")
        docs = simple_rag_service.vector_store.similarity_search('数据资产运营合作协议', k=3)
        print(f"检索到 {len(docs)} 个文档")
        
        for i, doc in enumerate(docs):
            print(f"\n文档 {i+1}:")
            print(f"  内容长度: {len(doc.page_content)} 字符")
            print(f"  内容预览: {doc.page_content[:200]}...")
            print(f"  元数据: {doc.metadata}")
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(fix_vector_store_indexing())
