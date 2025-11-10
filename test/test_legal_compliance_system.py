"""
律所数据合规分析助手系统测试
测试所有新增功能模块
"""

import pytest
import requests
import json
import time
from typing import Dict, List, Any
from uuid import UUID, uuid4
from datetime import datetime

# 配置
BASE_URL = "http://localhost:8888"  # 使用8888端口（服务运行在此端口）
API_BASE = f"{BASE_URL}/api/v1"


class TestComplianceRuleServiceEnhanced:
    """测试扩展的规则管理服务"""
    
    def test_create_rule(self):
        """测试创建规则"""
        url = f"{API_BASE}/rules"
        
        rule_data = {
            "rule_name": "测试规则-身份证号",
            "rule_type": "PII",
            "field_pattern": r"^\d{17}[\dXx]$",
            "risk_level": "high",
            "description": "身份证号格式检查",
            "industry_type": "general",
            "is_active": True
        }
        
        response = requests.post(url, json=rule_data)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["rule_name"] == rule_data["rule_name"]
        return data["id"]
    
    def test_get_rules(self):
        """测试获取规则列表"""
        url = f"{API_BASE}/rules"
        
        response = requests.get(url)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_rule(self, rule_id: str):
        """测试获取单个规则"""
        url = f"{API_BASE}/rules/{rule_id}"
        
        response = requests.get(url)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == rule_id
    
    def test_update_rule(self, rule_id: str):
        """测试更新规则"""
        url = f"{API_BASE}/rules/{rule_id}"
        
        update_data = {
            "description": "更新后的描述"
        }
        
        response = requests.put(url, json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert "updated_at" in data
    
    def test_toggle_rule(self, rule_id: str):
        """测试切换规则状态"""
        url = f"{API_BASE}/rules/{rule_id}/toggle"
        
        response = requests.post(url)
        assert response.status_code == 200
        data = response.json()
        assert "is_active" in data
    
    def test_test_rule(self, rule_id: str):
        """测试规则测试功能"""
        url = f"{API_BASE}/rules/{rule_id}/test"
        
        test_content = "身份证号：110101199001011234"
        
        response = requests.post(url, json={"test_content": test_content})
        assert response.status_code == 200
        data = response.json()
        assert "matched" in data
    
    def test_import_rules(self):
        """测试批量导入规则"""
        url = f"{API_BASE}/rules/import"
        
        rules_data = [
            {
                "rule_name": "导入规则1",
                "rule_type": "PII",
                "field_pattern": r"^1[3-9]\d{9}$",
                "risk_level": "medium",
                "description": "手机号格式检查",
                "industry_type": "general",
                "is_active": True
            },
            {
                "rule_name": "导入规则2",
                "rule_type": "SENSITIVE",
                "field_pattern": r"(密码|secret|password)",
                "risk_level": "high",
                "description": "敏感信息检测",
                "industry_type": "general",
                "is_active": True
            }
        ]
        
        import io
        file_content = json.dumps(rules_data, ensure_ascii=False)
        files = {
            "file": ("rules.json", io.BytesIO(file_content.encode("utf-8")), "application/json")
        }
        
        response = requests.post(url, files=files, params={"format": "json"})
        assert response.status_code == 200
        data = response.json()
        assert "imported" in data
        assert data["imported"] > 0
    
    def test_export_rules(self):
        """测试批量导出规则"""
        url = f"{API_BASE}/rules/export"
        
        response = requests.get(url, params={"format": "json"})
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"
        
        data = json.loads(response.content)
        assert isinstance(data, list)


class TestLegalModelService:
    """测试法律应用服务"""
    
    def test_extract_legal_entities(self):
        """测试提取法律实体"""
        url = f"{API_BASE}/legal/entities"
        
        text = "根据《个人信息保护法》第13条规定，处理个人信息应当取得个人同意。"
        
        response = requests.post(url, json={"text": text})
        assert response.status_code == 200
        data = response.json()
        assert "entities" in data
        assert len(data["entities"]) > 0
    
    def test_identify_obligations(self):
        """测试识别法律义务"""
        url = f"{API_BASE}/legal/obligations"
        
        text = "数据处理者应当告知数据主体数据处理的目的、方式等信息。"
        
        response = requests.post(url, json={"text": text})
        assert response.status_code == 200
        data = response.json()
        assert "obligations" in data
    
    def test_relate_provisions(self):
        """测试识别实体关系"""
        url = f"{API_BASE}/legal/relations"
        
        entities = [
            {"type": "法规名称", "name": "个人信息保护法"},
            {"type": "责任主体", "name": "数据处理者"}
        ]
        
        response = requests.post(url, json={"entities": entities})
        assert response.status_code == 200
        data = response.json()
        assert "relations" in data
    
    def test_assess_compliance(self):
        """测试合规评估"""
        url = f"{API_BASE}/legal/assess"
        
        document_content = "本文档包含用户身份证号：110101199001011234，手机号：13800138000"
        
        response = requests.post(url, json={"document_content": document_content})
        assert response.status_code == 200
        data = response.json()
        assert "risk_score" in data
        assert "risk_level" in data
        assert "violations" in data
        assert "recommendations" in data


class TestKnowledgeGraphService:
    """测试知识图谱服务"""
    
    def test_build_graph(self):
        """测试构建知识图谱"""
        url = f"{API_BASE}/knowledge-graph/build"
        
        document_data = {
            "document_id": str(uuid4()),
            "document_text": "根据《个人信息保护法》第13条规定，处理个人信息应当取得个人同意。"
        }
        
        response = requests.post(url, json=document_data)
        assert response.status_code == 200
        data = response.json()
        assert "entities" in data
        assert "relations" in data
    
    def test_query_graph(self):
        """测试查询知识图谱"""
        url = f"{API_BASE}/knowledge-graph/query"
        
        response = requests.get(url, params={"query": "个人信息保护法", "limit": 10})
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_entity_relations(self):
        """测试获取实体关系"""
        url = f"{API_BASE}/knowledge-graph/entities/{uuid4()}/relations"
        
        response = requests.get(url)
        # 可能返回404如果实体不存在，这是正常的
        assert response.status_code in [200, 404]


class TestRuleGenerationService:
    """测试规则生成服务"""
    
    def test_generate_rule_draft(self):
        """测试生成规则草稿"""
        url = f"{API_BASE}/rule-generation/generate"
        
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
        
        response = requests.post(url, json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "type" in data
        assert "condition" in data
    
    def test_convert_to_expression(self):
        """测试转换规则表达式"""
        url = f"{API_BASE}/rule-generation/convert"
        
        draft_data = {
            "name": "身份证号检测规则",
            "type": "PII",
            "condition": "检测身份证号格式",
            "trigger": "遇到身份证号字段",
            "constraint": "必须符合18位格式",
            "suggestion": "确保身份证号格式正确"
        }
        
        response = requests.post(url, json=draft_data)
        assert response.status_code == 200
        data = response.json()
        assert "expression_type" in data
        assert "expression" in data
    
    def test_validate_expression(self):
        """测试验证表达式"""
        url = f"{API_BASE}/rule-generation/validate"
        
        expression_data = {
            "expression_type": "regex",
            "expression": r"^\d{17}[\dXx]$"
        }
        
        response = requests.post(url, json=expression_data)
        assert response.status_code == 200
        data = response.json()
        assert "valid" in data
    
    def test_test_rule(self):
        """测试规则测试功能"""
        url = f"{API_BASE}/rule-generation/test"
        
        rule_data = {
            "rule_name": "测试规则",
            "rule_type": "PII",
            "field_pattern": r"^\d{17}[\dXx]$",
            "risk_level": "high",
            "description": "身份证号格式检查",
            "industry_type": "general",
            "is_active": True
        }
        
        test_cases = [
            "110101199001011234",
            "123456789012345678",
            "invalid"
        ]
        
        request_data = {
            "rule": rule_data,
            "test_cases": test_cases
        }
        
        response = requests.post(url, json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "total_cases" in data
        assert "matched_cases" in data
        assert "accuracy" in data


class TestTrustedSpaceService:
    """测试可信数据空间服务"""
    
    def test_generate_policy_file(self):
        """测试生成策略文件"""
        url = f"{API_BASE}/trusted-space/policies/generate"
        
        request_data = {
            "rule_ids": [],  # 空列表表示所有规则
            "format": "json"
        }
        
        response = requests.post(url, json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "policy_id" in data
        assert "format" in data
        assert "content" in data
    
    def test_export_policy_json(self):
        """测试导出JSON策略"""
        url = f"{API_BASE}/trusted-space/policies/export"
        
        response = requests.get(url, params={"format": "json"})
        assert response.status_code == 200
        data = json.loads(response.content)
        assert "version" in data
        assert "rules" in data
    
    def test_export_policy_dsl(self):
        """测试导出DSL策略"""
        url = f"{API_BASE}/trusted-space/policies/export"
        
        response = requests.get(url, params={"format": "dsl"})
        assert response.status_code == 200
        content = response.text
        assert "POLICY" in content
        assert "RULES" in content
    
    def test_export_policy_xml(self):
        """测试导出XML策略"""
        url = f"{API_BASE}/trusted-space/policies/export"
        
        response = requests.get(url, params={"format": "xml"})
        assert response.status_code == 200
        content = response.text
        assert "<?xml" in content
        assert "<policy>" in content
    
    def test_validate_policy(self):
        """测试验证策略文件"""
        url = f"{API_BASE}/trusted-space/policies/validate"
        
        policy_data = {
            "policy_id": "test_policy",
            "format": "json",
            "content": json.dumps({
                "version": "1.0",
                "rules": [
                    {
                        "rule_id": str(uuid4()),
                        "rule_name": "测试规则",
                        "rule_type": "PII",
                        "risk_level": "high"
                    }
                ]
            })
        }
        
        response = requests.post(url, json=policy_data)
        assert response.status_code == 200
        data = response.json()
        assert "valid" in data


class TestIntegration:
    """集成测试"""
    
    def test_full_workflow(self):
        """测试完整工作流"""
        # 1. 创建规则
        rule_url = f"{API_BASE}/rules"
        rule_data = {
            "rule_name": "工作流测试规则",
            "rule_type": "PII",
            "field_pattern": r"^\d{17}[\dXx]$",
            "risk_level": "high",
            "description": "测试规则",
            "industry_type": "general",
            "is_active": True
        }
        response = requests.post(rule_url, json=rule_data)
        assert response.status_code == 200
        rule_id = response.json()["id"]
        
        # 2. 生成知识图谱
        graph_url = f"{API_BASE}/knowledge-graph/build"
        graph_data = {
            "document_id": str(uuid4()),
            "document_text": "根据《个人信息保护法》处理个人信息"
        }
        response = requests.post(graph_url, json=graph_data)
        assert response.status_code == 200
        
        # 3. 生成规则
        gen_url = f"{API_BASE}/rule-generation/generate"
        gen_data = {
            "knowledge_graph": response.json(),
            "context": {"text": "处理个人信息应当取得个人同意"}
        }
        response = requests.post(gen_url, json=gen_data)
        assert response.status_code == 200
        
        # 4. 生成策略文件
        policy_url = f"{API_BASE}/trusted-space/policies/generate"
        policy_data = {
            "rule_ids": [rule_id],
            "format": "json"
        }
        response = requests.post(policy_url, json=policy_data)
        assert response.status_code == 200
        
        # 5. 验证策略文件
        validate_url = f"{API_BASE}/trusted-space/policies/validate"
        validate_data = response.json()
        response = requests.post(validate_url, json=validate_data)
        assert response.status_code == 200
        assert response.json()["valid"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

