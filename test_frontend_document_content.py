#!/usr/bin/env python3
"""
测试前端文档内容获取
"""

import requests
import json

def test_frontend_document_content():
    """测试前端文档内容获取"""
    print("测试前端文档内容获取...")
    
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
            
            # 测试文档内容API（前端调用的API）
            content_url = "http://localhost:8888/api/v1/documents/bcd42d21-a2a6-4945-9423-7621fa612c7d/content"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            print("测试文档内容API...")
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
                        
                        # 检查是否包含协议内容
                        if "数据资产运营合作协议" in content:
                            print("✅ 包含正确的协议内容")
                            return True
                        else:
                            print("❌ 不包含协议内容")
                            return False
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
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    print("前端文档内容获取测试")
    print("=" * 50)
    
    if test_frontend_document_content():
        print("\n" + "=" * 50)
        print("🎉 前端文档内容获取测试成功！")
        print("现在前端可以正确获取DOCX文档内容了。")
    else:
        print("\n❌ 前端文档内容获取测试失败")
