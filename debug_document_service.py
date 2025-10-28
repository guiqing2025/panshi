#!/usr/bin/env python3
"""
调试文档服务状态
"""

import json
import sys
from pathlib import Path
from uuid import UUID

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

def check_document_service():
    """检查文档服务状态"""
    print("检查文档服务状态...")
    
    # 检查持久化文件
    documents_file = Path("/home/qwkj/drass/services/main-app/data/uploads/documents.json")
    if documents_file.exists():
        with open(documents_file, 'r', encoding='utf-8') as f:
            documents = json.load(f)
        print(f"✅ 持久化文件存在: {len(documents)} 个文档")
        
        for doc_id, doc in documents.items():
            print(f"   文档: {doc['filename']}")
            print(f"   用户ID: {doc['user_id']}")
            print(f"   状态: {doc['status']}")
            print(f"   内容长度: {len(doc.get('extracted_text', ''))} 字符")
    else:
        print("❌ 持久化文件不存在")
        return False
    
    # 检查文档服务内存状态
    try:
        from app.services.document_service import document_service
        
        print(f"\n文档服务内存状态:")
        print(f"   已初始化: {document_service._initialized}")
        print(f"   内存中文档数量: {len(document_service.documents)}")
        
        if document_service.documents:
            for doc_id, doc in document_service.documents.items():
                print(f"   内存文档: {doc.filename} (用户: {doc.user_id}, 状态: {doc.status})")
        else:
            print("   ⚠️ 内存中没有文档")
            
        return True
    except Exception as e:
        print(f"❌ 检查文档服务失败: {e}")
        return False

def test_document_content_api():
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
            
            # 测试文档内容
            doc_id = "fee6ac3f-f309-46a8-a98c-5d2919f66364"
            content_url = f"http://localhost:8888/api/v1/documents/{doc_id}/content"
            headers = {"Authorization": f"Bearer {token}"}
            
            response = requests.get(content_url, headers=headers)
            print(f"API响应状态: {response.status_code}")
            print(f"API响应内容: {response.text}")
            
            if response.status_code == 200:
                content = response.json()
                print("✅ 获取文档内容成功")
                print(f"   内容长度: {len(content.get('content', {}).get('content', ''))} 字符")
            else:
                print(f"❌ 获取文档内容失败")
                
        else:
            print(f"❌ 登录失败: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    print("文档服务调试工具")
    print("=" * 50)
    
    # 检查文档服务状态
    if check_document_service():
        print("\n" + "=" * 50)
        # 测试API
        test_document_content_api()
    else:
        print("文档服务状态检查失败")