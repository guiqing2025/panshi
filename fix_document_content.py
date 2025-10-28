#!/usr/bin/env python3
"""
修复文档内容提取问题
"""

import json
import sys
import asyncio
from pathlib import Path
from uuid import UUID

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def fix_document_content():
    """修复文档内容提取问题"""
    print("修复文档内容提取问题...")
    
    try:
        from app.services.document_service import document_service
        
        # 强制重新初始化文档服务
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
                
                # 如果文档内容为空，尝试重新处理
                if not doc.extracted_text and doc.status == 'completed':
                    print(f"   尝试重新处理文档: {doc.filename}")
                    try:
                        # 重新处理文档
                        result = await document_service.process_document(
                            user_id=doc.user_id,
                            document_id=doc_id,
                            processing_request=None
                        )
                        print(f"   重新处理结果: {result.status}")
                    except Exception as e:
                        print(f"   重新处理失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_document_content_api():
    """测试文档内容API"""
    print("\n测试文档内容API...")
    
    import requests
    
    # 登录获取token
    login_url = "http://localhost:8888/api/v1/auth/login"
    login_data = {
        "username": "test@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(login_url, data=login_data)
        if response.status_code == 200:
            token = response.json()["access_token"]
            print("✅ 登录成功")
            
            # 获取文档列表
            docs_url = "http://localhost:8888/api/v1/documents/"
            headers = {"Authorization": f"Bearer {token}"}
            
            response = requests.get(docs_url, headers=headers)
            if response.status_code == 200:
                documents = response.json()
                print(f"✅ 获取文档列表成功: {len(documents)} 个文档")
                
                if documents:
                    doc_id = documents[0]["id"]
                    print(f"测试文档ID: {doc_id}")
                    
                    # 测试文档内容
                    content_url = f"http://localhost:8888/api/v1/documents/{doc_id}/content"
                    response = requests.get(content_url, headers=headers)
                    
                    if response.status_code == 200:
                        content = response.json()
                        print("✅ 文档内容获取成功")
                        print(f"   内容长度: {len(content.get('content', {}).get('content', ''))} 字符")
                        print(f"   内容预览: {(content.get('content', {}).get('content', ''))[:200]}...")
                        return True
                    else:
                        print(f"❌ 文档内容获取失败: {response.status_code} - {response.text}")
                else:
                    print("❌ 没有找到文档")
            else:
                print(f"❌ 获取文档列表失败: {response.status_code}")
        else:
            print(f"❌ 登录失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    
    return False

async def main():
    """主函数"""
    print("文档内容提取修复工具")
    print("=" * 50)
    
    # 修复文档服务
    if await fix_document_content():
        print("\n" + "=" * 50)
        # 测试API
        if await test_document_content_api():
            print("\n" + "=" * 50)
            print("🎉 修复成功！现在可以正常分析DOCX文档了。")
        else:
            print("\n❌ API测试失败，请检查服务状态")
    else:
        print("❌ 修复失败")

if __name__ == "__main__":
    asyncio.run(main())
