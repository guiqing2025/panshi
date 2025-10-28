#!/usr/bin/env python3
"""
重新处理文档
"""

import requests
import json
import time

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

def get_documents(token):
    """获取文档列表"""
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
        print(f"开始处理文档: {document_id}")
        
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
        
        print(f"处理响应状态: {response.status_code}")
        print(f"处理响应内容: {response.text}")
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"处理文档失败: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"处理文档异常: {e}")
        return None

def test_rag_functionality():
    """测试RAG功能"""
    try:
        print("测试RAG功能...")
        response = requests.post(
            "http://localhost:8888/api/v1/test/chat-simple",
            json={
                "message": "分析下知识库里的数据资产运营合作协议-1013",
                "use_rag": True
            },
            timeout=60
        )
        
        print(f"RAG测试响应状态: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            docs_retrieved = data.get("optimization_info", {}).get("docs_retrieved", 0)
            response_text = data.get("response", "")
            
            print(f"✅ RAG测试成功:")
            print(f"   检索文档数: {docs_retrieved}")
            print(f"   回答长度: {len(response_text)}字符")
            print(f"   回答内容: {response_text[:500]}...")
            
            return True
        else:
            print(f"❌ RAG测试失败: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"RAG测试异常: {e}")
        return False

def main():
    print("🔄 开始重新处理文档...")
    print("=" * 50)
    
    # 1. 登录
    print("\n1. 登录...")
    token = login_and_get_token()
    if not token:
        print("❌ 登录失败")
        return
    print("✅ 登录成功")
    
    # 2. 获取文档列表
    print("\n2. 获取文档列表...")
    documents = get_documents(token)
    if not documents:
        print("❌ 没有找到文档")
        return
    
    print(f"找到 {len(documents)} 个文档:")
    for doc in documents:
        print(f"  - {doc['name']} (ID: {doc['id']}, 状态: {doc['status']})")
    
    # 3. 找到需要重新处理的文档
    target_doc = None
    for doc in documents:
        if '数据资产运营合作协议-1013.docx' in doc['name']:
            target_doc = doc
            break
    
    if not target_doc:
        print("❌ 没有找到目标文档")
        return
    
    print(f"\n3. 重新处理文档: {target_doc['name']}")
    result = process_document(token, target_doc['id'])
    if not result:
        print("❌ 处理失败")
        return
    
    print("✅ 文档处理请求已提交")
    
    # 4. 等待处理完成
    print("\n4. 等待处理完成...")
    for i in range(30):  # 最多等待30秒
        time.sleep(2)
        print(f"等待中... ({i*2}秒)")
    
    # 5. 测试RAG功能
    print("\n5. 测试RAG功能...")
    test_rag_functionality()
    
    print("\n🎉 重新处理完成！")

if __name__ == "__main__":
    main()
