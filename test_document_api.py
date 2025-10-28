#!/usr/bin/env python3
"""
测试文档API
"""

import requests
import json

def test_document_api():
    """测试文档API"""
    print("测试文档API...")
    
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
            
            # 测试文档列表
            docs_url = "http://localhost:8888/api/v1/documents/"
            headers = {"Authorization": f"Bearer {token}"}
            
            response = requests.get(docs_url, headers=headers)
            print(f"文档列表API响应: {response.status_code}")
            print(f"文档列表内容: {response.text}")
            
            if response.status_code == 200:
                docs = response.json()
                print(f"文档数量: {len(docs)}")
                
                if docs:
                    doc_id = docs[0]["id"]
                    print(f"测试文档ID: {doc_id}")
                    
                    # 测试文档内容
                    content_url = f"http://localhost:8888/api/v1/documents/{doc_id}/content"
                    
                    response = requests.get(content_url, headers=headers)
                    print(f"文档内容API响应: {response.status_code}")
                    print(f"文档内容: {response.text}")
                    
                    if response.status_code == 200:
                        content = response.json()
                        print("✅ 获取文档内容成功")
                        print(f"   内容长度: {len(content.get('content', {}).get('content', ''))} 字符")
                    else:
                        print(f"❌ 获取文档内容失败: {response.status_code}")
                else:
                    print("❌ 没有找到文档")
            else:
                print(f"❌ 获取文档列表失败: {response.status_code}")
                
        else:
            print(f"❌ 登录失败: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    test_document_api()