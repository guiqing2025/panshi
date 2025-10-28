#!/usr/bin/env python3
"""
调试API调用时的文档服务状态
"""

import asyncio
import sys
import requests
from uuid import UUID

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def debug_api_document_service():
    """调试API调用时的文档服务状态"""
    print("调试API调用时的文档服务状态...")
    
    try:
        from app.services.document_service import document_service
        
        print(f"文档服务状态: 已初始化={document_service._initialized}")
        print(f"内存中文档数量: {len(document_service.documents)}")
        
        if document_service.documents:
            for doc_id, doc in document_service.documents.items():
                print(f"   文档: {doc.filename}")
                print(f"   用户ID: {doc.user_id}")
                print(f"   状态: {doc.status}")
                print(f"   内容长度: {len(doc.extracted_text or '')} 字符")
        
        # 测试获取文档内容
        doc_id = UUID('bcd42d21-a2a6-4945-9423-7621fa612c7d')
        user_id = '550e8400-e29b-41d4-a716-446655440000'
        
        print(f"\n测试获取文档内容: {doc_id}")
        content = await document_service.get_document_content(user_id, doc_id)
        
        if content and hasattr(content, 'content'):
            print(f"✅ 成功获取文档内容")
            print(f"   内容长度: {len(content.content)} 字符")
            print(f"   内容预览: {content.content[:200]}...")
        else:
            print("❌ 文档内容为空")
        
        return True
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_call():
    """测试API调用"""
    print("\n测试API调用...")
    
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
            
            # 测试文档内容API
            content_url = "http://localhost:8888/api/v1/documents/bcd42d21-a2a6-4945-9423-7621fa612c7d/content"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            print("测试文档内容API...")
            response = requests.get(content_url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                print("✅ 文档内容获取成功")
                print(f"   响应结构: {list(data.keys())}")
                return True
            else:
                print(f"❌ 文档内容获取失败: {response.status_code}")
                print(f"错误信息: {response.text}")
                return False
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

async def main():
    """主函数"""
    print("API调用时的文档服务状态调试")
    print("=" * 50)
    
    # 调试文档服务
    if await debug_api_document_service():
        print("\n" + "=" * 50)
        # 测试API调用
        if test_api_call():
            print("\n" + "=" * 50)
            print("🎉 调试完成！")
        else:
            print("\n❌ API调用测试失败")
    else:
        print("❌ 文档服务调试失败")

if __name__ == "__main__":
    asyncio.run(main())
