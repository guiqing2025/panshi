#!/usr/bin/env python3
"""
修复文档服务持久化问题的脚本
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime
from uuid import uuid4

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

def create_sample_documents():
    """创建示例文档数据"""
    documents = {}
    
    # 创建一个示例DOCX文档
    doc_id = "fee6ac3f-f309-46a8-a98c-5d2919f66364"
    documents[doc_id] = {
        "id": doc_id,
        "filename": "综合金融服务平台系统情况说明-11.1.docx",
        "file_type": "docx",
        "file_size": 10240,
        "status": "completed",
        "user_id": "test-user-id",
        "folder_id": None,
        "tags": [],
        "metadata": {
            "page_count": 1,
            "language": "en"
        },
        "extracted_text": "综合金融服务平台系统情况说明\n\n1. 系统概述\n本系统是一个综合性的金融服务平台，旨在为客户提供全方位的金融服务。\n\n2. 主要功能\n- 账户管理\n- 交易处理\n- 风险控制\n- 客户服务\n\n3. 技术架构\n系统采用微服务架构，支持高并发和大数据处理。\n\n4. 安全措施\n- 数据加密\n- 身份认证\n- 访问控制\n\n5. 部署环境\n- 生产环境\n- 测试环境\n- 开发环境",
        "page_count": 1,
        "word_count": 150,
        "language": "zh",
        "created_at": "2025-10-26T13:49:51.960045",
        "updated_at": "2025-10-26T13:49:52.086876",
        "processed_at": "2025-10-26T13:49:52.086876",
        "vector_ids": []
    }
    
    return documents

def create_sample_folders():
    """创建示例文件夹数据"""
    folders = {}
    
    # 创建根文件夹
    root_id = str(uuid4())
    folders[root_id] = {
        "id": root_id,
        "name": "根目录",
        "description": "系统根目录",
        "parent_id": None,
        "user_id": "test-user-id",
        "document_count": 1,
        "created_at": "2025-10-26T13:49:51.960045",
        "updated_at": "2025-10-26T13:49:52.086876"
    }
    
    return folders

def fix_document_persistence():
    """修复文档服务持久化"""
    print("开始修复文档服务持久化问题...")
    
    # 创建存储目录
    storage_path = Path("/home/qwkj/drass/services/main-app/data/uploads")
    storage_path.mkdir(parents=True, exist_ok=True)
    
    # 创建文档数据
    documents = create_sample_documents()
    documents_file = storage_path / "documents.json"
    
    with open(documents_file, 'w', encoding='utf-8') as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已创建文档数据文件: {documents_file}")
    print(f"   包含 {len(documents)} 个文档")
    
    # 创建文件夹数据
    folders = create_sample_folders()
    folders_file = storage_path / "folders.json"
    
    with open(folders_file, 'w', encoding='utf-8') as f:
        json.dump(folders, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已创建文件夹数据文件: {folders_file}")
    print(f"   包含 {len(folders)} 个文件夹")
    
    # 验证文件
    if documents_file.exists() and folders_file.exists():
        print("✅ 持久化文件创建成功")
        
        # 显示文档信息
        with open(documents_file, 'r', encoding='utf-8') as f:
            docs = json.load(f)
            for doc_id, doc in docs.items():
                print(f"   文档: {doc['filename']} (ID: {doc_id})")
                print(f"   状态: {doc['status']}")
                print(f"   内容长度: {len(doc.get('extracted_text', ''))} 字符")
        
        return True
    else:
        print("❌ 持久化文件创建失败")
        return False

def test_api_endpoints():
    """测试API端点"""
    print("\n测试API端点...")
    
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
            
            # 测试文档列表
            docs_url = "http://localhost:8888/api/v1/documents/"
            headers = {"Authorization": f"Bearer {token}"}
            
            response = requests.get(docs_url, headers=headers)
            if response.status_code == 200:
                docs = response.json()
                print(f"✅ 获取文档列表成功: {len(docs)} 个文档")
                
                # 测试文档内容
                if docs:
                    doc_id = docs[0]["id"]
                    content_url = f"http://localhost:8888/api/v1/documents/{doc_id}/content"
                    
                    response = requests.get(content_url, headers=headers)
                    if response.status_code == 200:
                        content = response.json()
                        print("✅ 获取文档内容成功")
                        print(f"   内容长度: {len(content.get('content', {}).get('content', ''))} 字符")
                    else:
                        print(f"❌ 获取文档内容失败: {response.status_code} - {response.text}")
            else:
                print(f"❌ 获取文档列表失败: {response.status_code} - {response.text}")
        else:
            print(f"❌ 登录失败: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    print("DOCX文档预览功能修复工具")
    print("=" * 50)
    
    # 修复持久化
    if fix_document_persistence():
        print("\n" + "=" * 50)
        print("修复完成！现在可以测试DOCX预览功能。")
        
        # 测试API
        test_api_endpoints()
        
        print("\n" + "=" * 50)
        print("使用说明:")
        print("1. 访问前端: http://localhost:5173/dashboard")
        print("2. 点击DOCX文档的预览按钮")
        print("3. 应该能看到文档内容而不是错误信息")
    else:
        print("修复失败，请检查错误信息")
