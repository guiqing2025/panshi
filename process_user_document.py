#!/usr/bin/env python3
"""
处理用户文档的脚本
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
import requests
import json

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def login_and_get_token():
    """登录并获取token"""
    try:
        response = requests.post(
            "http://localhost:8888/api/v1/auth/login",
            data={
                "username": "test@example.com",
                "password": "testpassword123"
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get("access_token")
        else:
            print(f"登录失败: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"登录异常: {e}")
        return None

def get_user_documents(token):
    """获取用户文档列表"""
    try:
        response = requests.get(
            "http://localhost:8888/api/v1/documents/",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"获取文档列表失败: {response.status_code} - {response.text}")
            return []
    except Exception as e:
        print(f"获取文档列表异常: {e}")
        return []

def process_document(token, document_id):
    """处理文档"""
    try:
        response = requests.post(
            f"http://localhost:8888/api/v1/documents/{document_id}/process",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            json={
                "chunk_size": 1000,
                "chunk_overlap": 200
            }
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"处理文档失败: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"处理文档异常: {e}")
        return None

def main():
    """主函数"""
    print("🔧 开始处理用户文档...")
    
    # 1. 登录获取token
    print("\n1. 登录获取token...")
    token = login_and_get_token()
    if not token:
        print("❌ 登录失败，无法继续")
        return
    
    print("✅ 登录成功")
    
    # 2. 获取用户文档列表
    print("\n2. 获取用户文档列表...")
    documents = get_user_documents(token)
    if not documents:
        print("❌ 没有找到文档")
        return
    
    print(f"✅ 找到 {len(documents)} 个文档")
    
    # 3. 显示文档状态
    print("\n3. 文档状态:")
    for doc in documents:
        print(f"   - {doc.get('filename', 'Unknown')}: {doc.get('status', 'Unknown')}")
        if doc.get('status') == 'pending':
            print(f"     ID: {doc.get('id')}")
            print(f"     存储路径: {doc.get('storage_path')}")
    
    # 4. 处理待处理的文档
    print("\n4. 处理待处理的文档...")
    for doc in documents:
        if doc.get('status') == 'pending':
            doc_id = doc.get('id')
            filename = doc.get('filename', 'Unknown')
            
            print(f"   处理文档: {filename} (ID: {doc_id})")
            result = process_document(token, doc_id)
            
            if result:
                print(f"   ✅ 处理成功: {result}")
            else:
                print(f"   ❌ 处理失败")
    
    print("\n🎉 文档处理完成！")

if __name__ == "__main__":
    main()
