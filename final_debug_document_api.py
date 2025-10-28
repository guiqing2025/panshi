#!/usr/bin/env python3
"""
最终调试文档API问题
"""

import asyncio
import sys
import requests
import json
from uuid import UUID

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

async def debug_document_service():
    """调试文档服务"""
    print("调试文档服务...")
    
    try:
        from app.services.document_service import document_service
        
        # 强制重新初始化
        document_service._initialized = False
        await document_service.initialize()
        
        print(f"文档服务状态: 已初始化={document_service._initialized}")
        print(f"内存中文档数量: {len(document_service.documents)}")
        
        if document_service.documents:
            for doc_id, doc in document_service.documents.items():
                print(f"   文档ID: {doc_id}")
                print(f"   文档名: {doc.filename}")
                print(f"   用户ID: {doc.user_id}")
                print(f"   状态: {doc.status}")
                print(f"   内容长度: {len(doc.extracted_text or '')} 字符")
                print()
        
        return True
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_step_by_step():
    """逐步测试API"""
    print("\n逐步测试API...")
    
    # 1. 登录
    print("1. 登录...")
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
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 登录异常: {e}")
        return False
    
    # 2. 获取文档列表
    print("\n2. 获取文档列表...")
    docs_url = "http://localhost:8888/api/v1/documents/"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(docs_url, headers=headers)
        if response.status_code == 200:
            documents = response.json()
            print(f"✅ 获取文档列表成功: {len(documents)} 个文档")
            for doc in documents:
                print(f"   文档ID: {doc['id']}")
                print(f"   文档名: {doc['name']}")
                print(f"   状态: {doc['status']}")
                print()
        else:
            print(f"❌ 获取文档列表失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 获取文档列表异常: {e}")
        return False
    
    # 3. 测试文档内容API
    print("\n3. 测试文档内容API...")
    doc_id = "bcd42d21-a2a6-4945-9423-7621fa612c7d"
    content_url = f"http://localhost:8888/api/v1/documents/{doc_id}/content"
    
    try:
        response = requests.get(content_url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            print("✅ 文档内容获取成功")
            print(f"   响应结构: {list(data.keys())}")
            
            if 'content' in data and data['content']:
                content_obj = data['content']
                print(f"   内容对象结构: {list(content_obj.keys())}")
                
                if 'content' in content_obj:
                    content = content_obj['content']
                    print(f"   内容长度: {len(content)} 字符")
                    print(f"   内容预览: {content[:200]}...")
                    return True
                else:
                    print("❌ 内容对象中没有content字段")
                    return False
            else:
                print("❌ 响应中没有content字段")
                return False
        else:
            print(f"❌ 文档内容获取失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 文档内容获取异常: {e}")
        return False

async def main():
    """主函数"""
    print("最终调试文档API问题")
    print("=" * 50)
    
    # 调试文档服务
    if await debug_document_service():
        print("\n" + "=" * 50)
        # 测试API
        if test_api_step_by_step():
            print("\n" + "=" * 50)
            print("🎉 调试完成！API工作正常。")
        else:
            print("\n❌ API测试失败")
    else:
        print("❌ 文档服务调试失败")

if __name__ == "__main__":
    asyncio.run(main())
