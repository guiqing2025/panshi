#!/usr/bin/env python3
"""
强制初始化文档服务
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def force_init_document_service():
    """强制初始化文档服务"""
    print("强制初始化文档服务...")
    
    try:
        from app.services.document_service import document_service
        
        # 检查当前状态
        print(f"当前状态: 已初始化={document_service._initialized}")
        print(f"内存中文档数量: {len(document_service.documents)}")
        
        # 强制初始化
        await document_service.initialize()
        
        print(f"初始化后状态: 已初始化={document_service._initialized}")
        print(f"内存中文档数量: {len(document_service.documents)}")
        
        if document_service.documents:
            for doc_id, doc in document_service.documents.items():
                print(f"   文档: {doc.filename} (用户: {doc.user_id}, 状态: {doc.status})")
                print(f"   内容长度: {len(doc.extracted_text or '')} 字符")
        
        return True
        
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_document_content():
    """测试文档内容获取"""
    print("\n测试文档内容获取...")
    
    try:
        from app.services.document_service import document_service
        from uuid import UUID
        
        doc_id = UUID("fee6ac3f-f309-46a8-a98c-5d2919f66364")
        user_id = "550e8400-e29b-41d4-a716-446655440000"
        
        content = await document_service.get_document_content(user_id, doc_id)
        
        if content:
            print("✅ 文档内容获取成功")
            print(f"   内容长度: {len(content.content)} 字符")
            print(f"   内容类型: {content.content_type}")
            print(f"   元数据: {content.metadata}")
        else:
            print("❌ 文档内容获取失败")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """主函数"""
    print("文档服务强制初始化工具")
    print("=" * 50)
    
    # 强制初始化
    if await force_init_document_service():
        print("\n" + "=" * 50)
        # 测试文档内容
        await test_document_content()
        
        print("\n" + "=" * 50)
        print("初始化完成！现在可以测试DOCX预览功能。")
    else:
        print("初始化失败")

if __name__ == "__main__":
    asyncio.run(main())
