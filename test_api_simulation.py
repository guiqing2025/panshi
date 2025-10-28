#!/usr/bin/env python3
"""
模拟API调用测试
"""

import asyncio
import sys
from uuid import UUID

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def simulate_api_call():
    """模拟API调用"""
    print("模拟API调用...")
    
    try:
        from app.services.document_service import document_service
        
        # 模拟API调用时的文档服务状态
        print(f"API调用前文档服务状态: 已初始化={document_service._initialized}")
        print(f"API调用前内存中文档数量: {len(document_service.documents)}")
        
        # 模拟API调用
        user_id = "550e8400-e29b-41d4-a716-446655440000"
        
        # 确保文档服务已初始化
        if not document_service._initialized:
            await document_service.initialize()
        
        print(f"API调用后文档服务状态: 已初始化={document_service._initialized}")
        print(f"API调用后内存中文档数量: {len(document_service.documents)}")
        
        # 获取用户文档
        documents = await document_service.get_user_documents(
            user_id=user_id,
            folder_id=None,
            status=None,
            tags=None,
            skip=0,
            limit=50
        )
        
        print(f"get_user_documents返回文档数量: {len(documents)}")
        
        # 模拟API的过滤逻辑
        valid_documents = []
        for doc in documents:
            print(f"检查文档: {doc.id} (类型: {type(doc.id)})")
            print(f"在document_service.documents中: {doc.id in document_service.documents}")
            
            if doc.id in document_service.documents:
                print(f"✅ 文档 {doc.id} 有效")
                valid_documents.append({
                    "id": str(doc.id),
                    "name": doc.filename,
                    "type": doc.file_type.value,
                    "size": doc.file_size,
                    "status": doc.status.value,
                    "metadata": doc.metadata or {},
                    "created_at": doc.created_at,
                    "updated_at": doc.updated_at,
                    "tags": doc.tags or []
                })
            else:
                print(f"❌ 文档 {doc.id} 无效")
        
        print(f"最终返回文档数量: {len(valid_documents)}")
        for doc in valid_documents:
            print(f"   文档ID: {doc['id']}")
            print(f"   文档名: {doc['name']}")
            print(f"   状态: {doc['status']}")
            print()
        
        return True
        
    except Exception as e:
        print(f"❌ 模拟失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    print("模拟API调用测试")
    print("=" * 50)
    
    if await simulate_api_call():
        print("\n" + "=" * 50)
        print("🎉 模拟完成！")
    else:
        print("\n❌ 模拟失败")

if __name__ == "__main__":
    asyncio.run(main())
