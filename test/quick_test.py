#!/usr/bin/env python3
"""
快速测试脚本
测试新实现的API功能
"""

import requests
import json
from uuid import uuid4

BASE_URL = "http://localhost:8888"
API_BASE = f"{BASE_URL}/api/v1"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_health():
    """测试健康检查"""
    print_section("1. 健康检查")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def test_rules_api():
    """测试规则管理API"""
    print_section("2. 规则管理API测试")
    
    # 创建规则
    print("📝 创建规则...")
    rule_data = {
        "rule_name": "测试规则-手机号",
        "rule_type": "PII",
        "field_pattern": r"^1[3-9]\d{9}$",
        "risk_level": "medium",
        "description": "手机号格式检查",
        "industry_type": "general",
        "is_active": True
    }
    
    try:
        response = requests.post(f"{API_BASE}/rules", json=rule_data, timeout=10)
        print(f"创建规则状态码: {response.status_code}")
        if response.status_code == 200:
            rule = response.json()
            print(f"✅ 规则创建成功: ID={rule.get('id')}")
            rule_id = rule.get('id')
            
            # 获取规则列表
            print("\n📋 获取规则列表...")
            response = requests.get(f"{API_BASE}/rules", timeout=10)
            if response.status_code == 200:
                rules = response.json()
                print(f"✅ 获取到 {len(rules)} 个规则")
            
            # 测试规则
            print("\n🧪 测试规则...")
            test_data = {"test_content": "13800138000"}
            response = requests.post(f"{API_BASE}/rules/{rule_id}/test", json=test_data, timeout=10)
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 测试结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            return True
        else:
            print(f"❌ 创建规则失败: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def test_legal_api():
    """测试法律应用API"""
    print_section("3. 法律应用API测试")
    
    # 提取实体
    print("🔍 提取法律实体...")
    text = "根据《个人信息保护法》第13条规定，处理个人信息应当取得个人同意。"
    
    try:
        response = requests.post(
            f"{API_BASE}/legal/entities",
            json={"text": text},
            timeout=30
        )
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 提取到 {len(result.get('entities', []))} 个实体")
            print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"❌ 失败: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def test_knowledge_graph_api():
    """测试知识图谱API"""
    print_section("4. 知识图谱API测试")
    
    # 构建知识图谱
    print("📊 构建知识图谱...")
    document_data = {
        "document_id": str(uuid4()),
        "document_text": "根据《个人信息保护法》第13条规定，处理个人信息应当取得个人同意。"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/knowledge-graph/build",
            json=document_data,
            timeout=30
        )
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 图谱构建成功")
            print(f"实体数: {len(result.get('entities', []))}")
            print(f"关系数: {len(result.get('relations', []))}")
            return True
        else:
            print(f"❌ 失败: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def test_rule_generation_api():
    """测试规则生成API"""
    print_section("5. 规则生成API测试")
    
    # 生成规则草稿
    print("🤖 生成规则草稿...")
    request_data = {
        "knowledge_graph": {
            "entities": [
                {"type": "法规", "name": "个人信息保护法"},
                {"type": "义务项", "name": "取得个人同意"}
            ],
            "relations": [
                {"source": "个人信息保护法", "target": "取得个人同意", "relation_type": "约束"}
            ]
        },
        "context": {
            "text": "处理个人信息应当取得个人同意",
            "description": "生成关于个人同意的合规规则"
        }
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/rule-generation/generate",
            json=request_data,
            timeout=30
        )
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 规则生成成功")
            print(f"规则名称: {result.get('name')}")
            print(f"规则类型: {result.get('type')}")
            return True
        else:
            print(f"❌ 失败: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def test_trusted_space_api():
    """测试可信数据空间API"""
    print_section("6. 可信数据空间API测试")
    
    # 生成策略文件
    print("📄 生成策略文件...")
    request_data = {
        "rule_ids": [],
        "format": "json"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/trusted-space/policies/generate",
            json=request_data,
            timeout=10
        )
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 策略文件生成成功")
            print(f"策略ID: {result.get('policy_id')}")
            print(f"格式: {result.get('format')}")
            return True
        else:
            print(f"❌ 失败: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("  律所数据合规分析助手系统 - 快速测试")
    print("="*60)
    
    results = []
    
    # 运行所有测试
    results.append(("健康检查", test_health()))
    results.append(("规则管理API", test_rules_api()))
    results.append(("法律应用API", test_legal_api()))
    results.append(("知识图谱API", test_knowledge_graph_api()))
    results.append(("规则生成API", test_rule_generation_api()))
    results.append(("可信数据空间API", test_trusted_space_api()))
    
    # 打印总结
    print_section("测试总结")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
    
    print(f"\n总计: {passed}/{total} 通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！")
    else:
        print(f"\n⚠️  有 {total - passed} 个测试失败")

if __name__ == "__main__":
    main()

