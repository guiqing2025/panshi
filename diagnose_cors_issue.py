#!/usr/bin/env python3
"""
CORS问题诊断脚本
"""

import requests
import json
from urllib.parse import urljoin

def test_backend_health():
    """测试后端健康状态"""
    print("🔍 测试后端健康状态...")
    try:
        response = requests.get('http://localhost:8888/health', timeout=5)
        if response.status_code == 200:
            print("✅ 后端健康检查通过")
            return True
        else:
            print(f"❌ 后端健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 后端连接失败: {e}")
        return False

def test_cors_preflight():
    """测试CORS预检请求"""
    print("🔍 测试CORS预检请求...")
    try:
        headers = {
            'Origin': 'http://localhost:5173',
            'Access-Control-Request-Method': 'GET',
            'Access-Control-Request-Headers': 'Authorization'
        }
        response = requests.options('http://localhost:8888/api/v1/auth/me', headers=headers, timeout=5)
        
        print(f"状态码: {response.status_code}")
        print(f"CORS头信息:")
        for key, value in response.headers.items():
            if key.lower().startswith('access-control'):
                print(f"  {key}: {value}")
        
        if response.status_code == 200:
            print("✅ CORS预检请求成功")
            return True
        else:
            print("❌ CORS预检请求失败")
            return False
    except Exception as e:
        print(f"❌ CORS预检请求失败: {e}")
        return False

def test_login_api():
    """测试登录API"""
    print("🔍 测试登录API...")
    try:
        data = {
            'username': 'test@example.com',
            'password': 'testpassword123'
        }
        response = requests.post('http://localhost:8888/api/v1/auth/login', data=data, timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 登录API成功")
            print(f"Token: {result.get('access_token', 'N/A')[:50]}...")
            return result.get('access_token')
        else:
            print(f"❌ 登录API失败: {response.status_code}")
            print(f"响应: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 登录API失败: {e}")
        return None

def test_auth_api(token):
    """测试认证API"""
    if not token:
        print("❌ 没有token，跳过认证测试")
        return False
        
    print("🔍 测试认证API...")
    try:
        headers = {
            'Authorization': f'Bearer {token}',
            'Origin': 'http://localhost:5173'
        }
        response = requests.get('http://localhost:8888/api/v1/auth/me', headers=headers, timeout=5)
        
        if response.status_code == 200:
            print("✅ 认证API成功")
            return True
        else:
            print(f"❌ 认证API失败: {response.status_code}")
            print(f"响应: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 认证API失败: {e}")
        return False

def test_frontend_connection():
    """测试前端连接"""
    print("🔍 测试前端连接...")
    try:
        response = requests.get('http://localhost:5173', timeout=5)
        if response.status_code == 200:
            print("✅ 前端服务正常")
            return True
        else:
            print(f"❌ 前端服务异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 前端连接失败: {e}")
        return False

def main():
    print("🚀 开始CORS问题诊断...")
    print("=" * 50)
    
    # 测试后端健康状态
    backend_ok = test_backend_health()
    print()
    
    # 测试前端连接
    frontend_ok = test_frontend_connection()
    print()
    
    # 测试CORS预检请求
    cors_ok = test_cors_preflight()
    print()
    
    # 测试登录API
    token = test_login_api()
    print()
    
    # 测试认证API
    auth_ok = test_auth_api(token)
    print()
    
    print("=" * 50)
    print("📊 诊断结果总结:")
    print(f"后端服务: {'✅ 正常' if backend_ok else '❌ 异常'}")
    print(f"前端服务: {'✅ 正常' if frontend_ok else '❌ 异常'}")
    print(f"CORS配置: {'✅ 正常' if cors_ok else '❌ 异常'}")
    print(f"登录功能: {'✅ 正常' if token else '❌ 异常'}")
    print(f"认证功能: {'✅ 正常' if auth_ok else '❌ 异常'}")
    
    if all([backend_ok, frontend_ok, cors_ok, token, auth_ok]):
        print("\n🎉 所有测试通过！CORS问题可能已解决。")
    else:
        print("\n⚠️ 发现问题，需要进一步排查。")

if __name__ == "__main__":
    main()
