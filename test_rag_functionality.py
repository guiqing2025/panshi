#!/usr/bin/env python3
"""
测试RAG检索功能的脚本
"""
import requests
import json
import time
import os

def test_rag_functionality():
    """测试RAG检索功能"""
    print("=== 数据合规助手RAG检索功能测试 ===\n")
    
    # 1. 检查系统服务状态
    print("1. 检查系统服务状态...")
    services = [
        ("VLLM主服务", "http://localhost:8001/health"),
        ("后端API服务", "http://localhost:8888/health"),
        ("嵌入服务", "http://localhost:8010/health"),
    ]
    
    for name, url in services:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"   ✅ {name}: 正常运行")
            else:
                print(f"   ❌ {name}: 状态异常 ({response.status_code})")
        except Exception as e:
            print(f"   ❌ {name}: 连接失败 ({str(e)})")
    
    print()
    
    # 2. 测试文档上传功能
    print("2. 测试文档上传功能...")
    test_doc_path = "/home/qwkj/drass/test_compliance_doc.md"
    
    if os.path.exists(test_doc_path):
        print(f"   📄 找到测试文档: {test_doc_path}")
        
        # 尝试上传文档
        try:
            with open(test_doc_path, 'rb') as f:
                files = {'file': ('test_compliance_doc.md', f, 'text/markdown')}
                response = requests.post('http://localhost:8888/api/v1/documents/upload', files=files, timeout=30)
                
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ 文档上传成功: {result.get('title', '未知标题')}")
                print(f"   📊 文档状态: {result.get('status', '未知')}")
            else:
                print(f"   ❌ 文档上传失败: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"   ❌ 文档上传异常: {str(e)}")
    else:
        print(f"   ❌ 测试文档不存在: {test_doc_path}")
    
    print()
    
    # 3. 等待文档处理完成
    print("3. 等待文档处理完成...")
    time.sleep(5)  # 等待5秒让文档处理完成
    
    # 4. 测试RAG检索功能
    print("4. 测试RAG检索功能...")
    
    test_questions = [
        "什么是数据合规？",
        "GDPR的主要原则是什么？",
        "个人敏感信息包括哪些？",
        "数据合规管理措施有哪些？",
        "违规后果是什么？"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n   测试问题 {i}: {question}")
        
        try:
            chat_data = {
                'message': question,
                'use_rag': True,
                'max_tokens': 512
            }
            
            response = requests.post('http://localhost:8888/api/v1/test/chat', json=chat_data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                used_rag = result.get('used_rag', False)
                response_text = result.get('response', '')
                
                print(f"   📊 使用RAG: {'是' if used_rag else '否'}")
                print(f"   📝 回答长度: {len(response_text)} 字符")
                
                if response_text and len(response_text) > 20:
                    print(f"   💬 回答内容: {response_text[:100]}...")
                    if used_rag:
                        print("   ✅ RAG检索功能正常")
                    else:
                        print("   ⚠️  未使用RAG，可能知识库为空")
                else:
                    print("   ❌ 回答内容为空或过短")
            else:
                print(f"   ❌ 请求失败: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"   ❌ 请求异常: {str(e)}")
    
    print()
    
    # 5. 测试不使用RAG的情况
    print("5. 测试不使用RAG的情况...")
    try:
        chat_data = {
            'message': "什么是数据合规？",
            'use_rag': False,
            'max_tokens': 512
        }
        
        response = requests.post('http://localhost:8888/api/v1/test/chat', json=chat_data, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            used_rag = result.get('used_rag', False)
            response_text = result.get('response', '')
            
            print(f"   📊 使用RAG: {'是' if used_rag else '否'}")
            print(f"   📝 回答长度: {len(response_text)} 字符")
            
            if response_text and len(response_text) > 20:
                print(f"   💬 回答内容: {response_text[:100]}...")
                print("   ✅ 非RAG模式正常")
            else:
                print("   ❌ 回答内容为空或过短")
        else:
            print(f"   ❌ 请求失败: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"   ❌ 请求异常: {str(e)}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_rag_functionality()
