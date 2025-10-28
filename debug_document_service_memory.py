#!/usr/bin/env python3
"""
调试文档服务内存状态
"""

import sys
import asyncio

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def debug_document_service_memory():
    """调试文档服务内存状态"""
    print("调试文档服务内存状态...")
    
    try:
        from app.services.document_service import document_service
        
        print(f"文档服务状态:")
        print(f"  已初始化: {document_service._initialized}")
        print(f"  内存中文档数量: {len(document_service.documents)}")
        print(f"  内存中文件夹数量: {len(document_service.folders)}")
        
        if document_service.documents:
            print("\n内存中的文档:")
            for doc_id, doc in document_service.documents.items():
                print(f"  文档ID: {doc_id}")
                print(f"  文件名: {doc.filename}")
                print(f"  用户ID: {doc.user_id}")
                print(f"  状态: {doc.status}")
                print(f"  内容长度: {len(doc.extracted_text or '')} 字符")
                print(f"  创建时间: {doc.created_at}")
                print("  ---")
        
        if document_service.folders:
            print("\n内存中的文件夹:")
            for folder_id, folder in document_service.folders.items():
                print(f"  文件夹ID: {folder_id}")
                print(f"  文件夹名: {folder.name}")
                print(f"  用户ID: {folder.user_id}")
                print("  ---")
        
        # 测试获取用户文档
        user_id = "550e8400-e29b-41d4-a716-446655440000"
        print(f"\n测试获取用户文档 (用户ID: {user_id}):")
        
        documents = await document_service.get_user_documents(user_id)
        print(f"  返回文档数量: {len(documents)}")
        
        if documents:
            for doc in documents:
                print(f"    文档: {doc.filename} (状态: {doc.status})")
        else:
            print("    没有找到文档")
            
            # 检查用户ID匹配问题
            print("\n检查用户ID匹配:")
            for doc_id, doc in document_service.documents.items():
                print(f"    文档用户ID: '{doc.user_id}' (类型: {type(doc.user_id)})")
                print(f"    查询用户ID: '{user_id}' (类型: {type(user_id)})")
                print(f"    是否匹配: {doc.user_id == user_id}")
        
        return True
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    print("文档服务内存状态调试工具")
    print("=" * 50)
    
    await debug_document_service_memory()

if __name__ == "__main__":
    asyncio.run(main())
