#!/usr/bin/env python3
"""
系统状态测试脚本
测试VLLM服务、嵌入服务、后端API和用户认证功能
"""

import requests
import json
import time
import sys

def test_service(service_name, url, headers=None, timeout=10):
    """测试服务是否可用"""
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        if response.status_code == 200:
            print(f"✅ {service_name}: 正常运行")
            return True
        else:
            print(f"❌ {service_name}: HTTP {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ {service_name}: 连接失败 - {str(e)}")
        return False

def test_vllm_service():
    """测试VLLM服务"""
    print("\n🔍 测试VLLM服务...")
    headers = {"Authorization": "Bearer 123456"}
    return test_service("VLLM主服务", "http://localhost:8001/v1/models", headers)

def test_embedding_service():
    """测试嵌入服务"""
    print("\n🔍 测试嵌入服务...")
    headers = {"Authorization": "Bearer 123456"}
    return test_service("嵌入服务", "http://localhost:8010/v1/models", headers)

def test_backend_api():
    """测试后端API"""
    print("\n🔍 测试后端API...")
    return test_service("后端API", "http://localhost:8888/health")

def test_user_authentication():
    """测试用户认证"""
    print("\n🔍 测试用户认证...")
    try:
        # 测试登录
        login_data = {
            "username": "test@example.com",
            "password": "testpassword123"
        }
        
        response = requests.post(
            "http://localhost:8888/api/v1/auth/login",
            data=login_data,
            timeout=10
        )
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get("access_token")
            
            if access_token:
                # 测试受保护的端点
                headers = {"Authorization": f"Bearer {access_token}"}
                me_response = requests.get(
                    "http://localhost:8888/api/v1/auth/me",
                    headers=headers,
                    timeout=10
                )
                
                if me_response.status_code == 200:
                    print("✅ 用户认证: 登录和token验证正常")
                    return True
                else:
                    print(f"❌ 用户认证: token验证失败 - HTTP {me_response.status_code}")
                    return False
            else:
                print("❌ 用户认证: 登录响应中没有access_token")
                return False
        else:
            print(f"❌ 用户认证: 登录失败 - HTTP {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 用户认证: 连接失败 - {str(e)}")
        return False

def test_document_upload():
    """测试文档上传功能"""
    print("\n🔍 测试文档上传功能...")
    try:
        # 先登录获取token
        login_data = {
            "username": "test@example.com",
            "password": "testpassword123"
        }
        
        login_response = requests.post(
            "http://localhost:8888/api/v1/auth/login",
            data=login_data,
            timeout=10
        )
        
        if login_response.status_code != 200:
            print("❌ 文档上传: 登录失败")
            return False
            
        token_data = login_response.json()
        access_token = token_data.get("access_token")
        
        if not access_token:
            print("❌ 文档上传: 没有获取到token")
            return False
        
        # 测试文档列表API
        headers = {"Authorization": f"Bearer {access_token}"}
        docs_response = requests.get(
            "http://localhost:8888/api/v1/documents/",
            headers=headers,
            timeout=10
        )
        
        if docs_response.status_code == 200:
            print("✅ 文档上传: API访问正常")
            return True
        else:
            print(f"❌ 文档上传: API访问失败 - HTTP {docs_response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 文档上传: 连接失败 - {str(e)}")
        return False

def main():
    """主测试函数"""
    print("🚀 磐石数据合规管理系统状态测试")
    print("=" * 50)
    
    # 等待服务启动
    print("⏳ 等待服务启动...")
    time.sleep(5)
    
    # 测试各项服务
    results = []
    
    results.append(("VLLM服务", test_vllm_service()))
    results.append(("嵌入服务", test_embedding_service()))
    results.append(("后端API", test_backend_api()))
    results.append(("用户认证", test_user_authentication()))
    results.append(("文档上传", test_document_upload()))
    
    # 汇总结果
    print("\n" + "=" * 50)
    print("📊 测试结果汇总:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for service_name, status in results:
        status_icon = "✅" if status else "❌"
        print(f"{status_icon} {service_name}")
        if status:
            passed += 1
    
    print(f"\n通过: {passed}/{total}")
    
    if passed == total:
        print("🎉 所有服务运行正常！")
        return 0
    else:
        print("⚠️  部分服务存在问题，请检查日志")
        return 1

if __name__ == "__main__":
    sys.exit(main())
