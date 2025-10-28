#!/usr/bin/env python3
"""
测试使用文档ID进行合规分析
"""

import requests
import json

def test_document_id_analysis():
    """测试使用文档ID进行合规分析"""
    print("测试使用文档ID进行合规分析...")
    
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
            
            # 测试使用文档ID进行合规分析
            analysis_url = "http://localhost:8888/api/v1/compliance/analyze"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            # 使用文档ID进行合规分析
            analysis_data = {
                "document_id": "bcd42d21-a2a6-4945-9423-7621fa612c7d",
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "analysis_type": "comprehensive",
                "industry_type": "general"
            }
            
            print("发送文档ID合规分析请求...")
            response = requests.post(analysis_url, headers=headers, json=analysis_data)
            
            if response.status_code == 200:
                result = response.json()
                print("✅ 文档ID合规分析成功")
                print(f"分析ID: {result.get('analysis_id')}")
                print(f"风险评分: {result.get('risk_score')}")
                print(f"风险等级: {result.get('risk_level')}")
                print(f"合规状态: {result.get('compliance_status')}")
                print(f"违规数量: {len(result.get('violations', []))}")
                print(f"建议数量: {len(result.get('recommendations', []))}")
                print(f"敏感数据数量: {len(result.get('sensitive_data', []))}")
                
                if result.get('analysis_summary'):
                    print(f"分析摘要: {result['analysis_summary'][:200]}...")
                
                return True
            else:
                print(f"❌ 文档ID合规分析失败: {response.status_code}")
                print(f"错误信息: {response.text}")
                return False
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    print("文档ID合规分析功能测试")
    print("=" * 50)
    
    if test_document_id_analysis():
        print("\n" + "=" * 50)
        print("🎉 文档ID合规分析功能测试成功！")
        print("现在数据合规分析助手可以正确分析DOCX文档了。")
    else:
        print("\n❌ 文档ID合规分析功能测试失败")
