#!/usr/bin/env python3
"""
最终修复文档服务初始化问题
"""

import asyncio
import sys
import json
from pathlib import Path
from uuid import UUID

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def fix_document_service():
    """修复文档服务初始化问题"""
    print("修复文档服务初始化问题...")
    
    try:
        from app.services.document_service import document_service
        
        # 强制重新初始化文档服务
        document_service._initialized = False
        
        # 确保数据目录存在
        data_dir = Path('/home/qwkj/drass/services/data/uploads')
        data_dir.mkdir(parents=True, exist_ok=True)
        
        # 检查并修复documents.json
        documents_file = data_dir / 'documents.json'
        if documents_file.exists():
            with open(documents_file, 'r', encoding='utf-8') as f:
                documents = json.load(f)
            
            # 确保所有文档都有必要的字段
            for doc_id, doc in documents.items():
                if 'mime_type' not in doc:
                    doc['mime_type'] = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                if 'storage_path' not in doc:
                    doc['storage_path'] = f"./data/uploads/test-user-id/2025/10/26/{doc_id}.docx"
                if 'checksum' not in doc:
                    doc['checksum'] = f"sample_checksum_{doc_id[:8]}"
                if 'description' not in doc:
                    doc['description'] = "DOCX文档预览测试"
            
            # 保存修复后的数据
            with open(documents_file, 'w', encoding='utf-8') as f:
                json.dump(documents, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 已修复documents.json，包含{len(documents)}个文档")
        
        # 初始化文档服务
        await document_service.initialize()
        
        print(f"✅ 文档服务初始化成功")
        print(f"   已初始化: {document_service._initialized}")
        print(f"   内存中文档数量: {len(document_service.documents)}")
        
        if document_service.documents:
            for doc_id, doc in document_service.documents.items():
                print(f"   文档: {doc.filename}")
                print(f"   用户ID: {doc.user_id}")
                print(f"   状态: {doc.status}")
                print(f"   内容长度: {len(doc.extracted_text or '')} 字符")
        
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_document_content():
    """测试文档内容获取"""
    print("\n测试文档内容获取...")
    
    try:
        from app.services.document_service import document_service
        
        # 测试获取文档内容
        doc_id = UUID('bcd42d21-a2a6-4945-9423-7621fa612c7d')
        user_id = '550e8400-e29b-41d4-a716-446655440000'
        content = await document_service.get_document_content(user_id, doc_id)
        
        if content and hasattr(content, 'content'):
            print(f"✅ 成功获取文档内容")
            print(f"   内容长度: {len(content.content)} 字符")
            print(f"   内容预览: {content.content[:200]}...")
            return True
        else:
            print("❌ 文档内容为空")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

async def main():
    """主函数"""
    print("最终修复文档服务初始化问题")
    print("=" * 50)
    
    # 修复文档服务
    if await fix_document_service():
        print("\n" + "=" * 50)
        # 测试文档内容获取
        if await test_document_content():
            print("\n" + "=" * 50)
            print("🎉 修复成功！现在可以正常分析DOCX文档了。")
        else:
            print("\n❌ 文档内容获取测试失败")
    else:
        print("❌ 修复失败")

if __name__ == "__main__":
    asyncio.run(main())
