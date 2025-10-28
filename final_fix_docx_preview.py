#!/usr/bin/env python3
"""
最终修复DOCX预览功能
"""

import json
import sys
import asyncio
from pathlib import Path
from uuid import UUID

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def final_fix():
    """最终修复"""
    print("最终修复DOCX预览功能...")
    
    try:
        from app.services.document_service import document_service
        
        # 强制重新初始化
        document_service._initialized = False
        await document_service.initialize()
        
        print(f"文档服务状态: 已初始化={document_service._initialized}")
        print(f"内存中文档数量: {len(document_service.documents)}")
        
        if document_service.documents:
            for doc_id, doc in document_service.documents.items():
                print(f"   文档: {doc.filename}")
                print(f"   用户ID: {doc.user_id}")
                print(f"   状态: {doc.status}")
                print(f"   内容长度: {len(doc.extracted_text or '')} 字符")
        
        # 测试文档内容获取
        if document_service.documents:
            doc_id = list(document_service.documents.keys())[0]
            user_id = "550e8400-e29b-41d4-a716-446655440000"
            
            content = await document_service.get_document_content(user_id, doc_id)
            if content:
                print("✅ 文档内容获取成功")
                print(f"   内容长度: {len(content.content)} 字符")
            else:
                print("❌ 文档内容获取失败")
        
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_api_after_fix():
    """修复后测试API"""
    print("\n测试API...")
    
    import requests
    
    # 登录
    login_url = "http://localhost:8888/api/v1/auth/login"
    login_data = {
        "username": "test@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(login_url, data=login_data)
        if response.status_code == 200:
            token = response.json()["access_token"]
            
            # 测试文档列表
            docs_url = "http://localhost:8888/api/v1/documents/"
            headers = {"Authorization": f"Bearer {token}"}
            
            response = requests.get(docs_url, headers=headers)
            if response.status_code == 200:
                docs = response.json()
                print(f"✅ 文档列表API成功: {len(docs)} 个文档")
                
                if docs:
                    doc_id = docs[0]["id"]
                    
                    # 测试文档内容
                    content_url = f"http://localhost:8888/api/v1/documents/{doc_id}/content"
                    response = requests.get(content_url, headers=headers)
                    
                    if response.status_code == 200:
                        content = response.json()
                        print("✅ 文档内容API成功")
                        print(f"   内容长度: {len(content.get('content', {}).get('content', ''))} 字符")
                        return True
                    else:
                        print(f"❌ 文档内容API失败: {response.status_code} - {response.text}")
                else:
                    print("❌ 没有文档")
            else:
                print(f"❌ 文档列表API失败: {response.status_code}")
        else:
            print(f"❌ 登录失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    return False

async def main():
    """主函数"""
    print("DOCX预览功能最终修复工具")
    print("=" * 50)
    
    # 修复
    if await final_fix():
        print("\n" + "=" * 50)
        # 测试API
        if await test_api_after_fix():
            print("\n" + "=" * 50)
            print("🎉 修复成功！DOCX预览功能现在应该可以正常工作了。")
            print("\n使用说明:")
            print("1. 访问前端: http://localhost:5173/dashboard")
            print("2. 点击DOCX文档的预览按钮")
            print("3. 应该能看到文档内容而不是错误信息")
        else:
            print("\n❌ API测试失败，请检查服务状态")
    else:
        print("❌ 修复失败")

if __name__ == "__main__":
    asyncio.run(main())
