#!/usr/bin/env python3
"""
测试最终修复后的上传功能
"""

import requests
import json
import tempfile
import os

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

def test_upload_docx(token):
    """测试上传docx文档"""
    try:
        # 创建简单的测试文档内容
        test_content = """# 数据资产运营合作协议

## 协议概述

本协议旨在规范数据资产的运营合作，确保数据合规使用。

## 合作内容

### 数据共享
- 建立数据共享机制
- 确保数据安全和隐私保护
- 遵守相关法律法规

### 运营管理
- 制定运营管理制度
- 建立监控和审计机制
- 定期评估合作效果

## 合规要求

1. 遵守《个人信息保护法》
2. 遵守《数据安全法》
3. 建立数据分类分级制度
4. 实施数据出境安全评估

## 责任分工

### 甲方责任
- 提供合规的数据资产
- 建立数据保护制度
- 配合监管检查

### 乙方责任
- 合规使用数据资产
- 建立安全防护措施
- 定期报告使用情况

## 协议期限

本协议自签署之日起生效，有效期为三年。

## 争议解决

如发生争议，双方应友好协商解决。
"""
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
            f.write(test_content)
            temp_file_path = f.name
        
        try:
            # 上传文档
            with open(temp_file_path, 'rb') as f:
                files = {'file': ('数据资产运营合作协议-1013.md', f, 'text/markdown')}
                data = {
                    'auto_process': 'true',  # 自动处理
                    'tags': 'agreement,data,compliance'
                }
                
                response = requests.post(
                    "http://localhost:8888/api/v1/documents/upload",
                    headers={"Authorization": f"Bearer {token}"},
                    files=files,
                    data=data
                )
            
            print(f"上传响应状态: {response.status_code}")
            print(f"上传响应内容: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 上传成功: {result.get('id')}")
                print(f"文件名: {result.get('name')}")
                print(f"状态: {result.get('status')}")
                return result.get('id')
            else:
                print(f"❌ 上传失败: {response.status_code} - {response.text}")
                return None
                
        finally:
            # 清理临时文件
            os.unlink(temp_file_path)
            
    except Exception as e:
        print(f"上传失败: {e}")
        return None

def test_rag_after_upload():
    """测试上传后的RAG功能"""
    try:
        print("\n测试RAG功能...")
        response = requests.post(
            "http://localhost:8888/api/v1/test/chat-simple",
            json={
                "message": "数据资产运营合作协议的主要内容是什么？",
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
            print(f"   回答内容: {response_text[:300]}...")
            
            return True
        else:
            print(f"❌ RAG测试失败: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"RAG测试异常: {e}")
        return False

def main():
    print("🧪 测试最终修复后的上传功能...")
    print("=" * 60)
    
    # 1. 登录
    print("\n1. 登录...")
    token = login_and_get_token()
    if not token:
        print("❌ 登录失败")
        return
    print("✅ 登录成功")
    
    # 2. 测试上传
    print("\n2. 测试上传文档...")
    doc_id = test_upload_docx(token)
    
    if doc_id:
        print(f"\n✅ 上传测试成功！文档ID: {doc_id}")
        
        # 3. 测试RAG功能
        print("\n3. 等待文档处理完成...")
        import time
        time.sleep(5)  # 等待处理完成
        
        test_rag_after_upload()
        
        print("\n🎉 完整测试完成！")
    else:
        print("\n❌ 上传测试失败")

if __name__ == "__main__":
    main()
