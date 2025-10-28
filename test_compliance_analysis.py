#!/usr/bin/env python3
"""
测试合规分析功能
"""

import requests
import json

def test_compliance_analysis():
    """测试合规分析功能"""
    print("测试合规分析功能...")
    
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
            
            # 测试合规分析API
            analysis_url = "http://localhost:8888/api/v1/compliance/analyze"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            # 使用文档内容进行合规分析
            analysis_data = {
                "document_content": """数据资产运营合作协议

第一章 总则
第一条 协议目的
本协议旨在规范数据资产的运营管理，确保数据安全、合规使用，促进数据价值的有效发挥。

第二条 适用范围
本协议适用于双方在数据资产运营过程中的所有活动，包括但不限于数据收集、存储、处理、分析、共享等环节。

第三章 双方权责
第五条 甲方权责
1. 提供数据资产运营所需的基础设施
2. 确保数据安全和合规性
3. 建立数据质量监控机制
4. 定期进行数据安全评估

第六条 乙方权责
1. 按照协议规定使用数据资产
2. 保护数据安全和隐私
3. 不得将数据用于协议约定外的用途
4. 及时报告数据使用情况

第四章 数据安全与合规
第七条 安全措施
1. 建立多层次的数据安全防护体系
2. 实施数据加密和访问控制
3. 定期进行安全漏洞扫描
4. 建立应急响应机制

第八条 合规要求
1. 遵守相关法律法规
2. 保护用户隐私权益
3. 建立数据治理体系
4. 定期进行合规审查""",
                "analysis_type": "comprehensive",
                "industry_type": "general",
                "user_id": "550e8400-e29b-41d4-a716-446655440000"
            }
            
            print("发送合规分析请求...")
            response = requests.post(analysis_url, headers=headers, json=analysis_data)
            
            if response.status_code == 200:
                result = response.json()
                print("✅ 合规分析成功")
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
                print(f"❌ 合规分析失败: {response.status_code}")
                print(f"错误信息: {response.text}")
                return False
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    print("合规分析功能测试")
    print("=" * 50)
    
    if test_compliance_analysis():
        print("\n" + "=" * 50)
        print("🎉 合规分析功能测试成功！")
        print("现在数据合规分析助手可以正常分析DOCX文档内容了。")
    else:
        print("\n❌ 合规分析功能测试失败")
