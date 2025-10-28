"""
行业特定规则服务
实现行业特定规则（医疗、金融等）的定制化版本
基于corereq.md中的行业定制化需求实现
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.compliance_audit import ComplianceRule, ComplianceRuleCreate
from app.database.session import get_db

logger = logging.getLogger(__name__)


class IndustrySpecificRulesService:
    """行业特定规则服务"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self._init_industry_rules()
    
    def _init_industry_rules(self):
        """初始化行业特定规则"""
        industry_rules = {
            "healthcare": self._get_healthcare_rules(),
            "financial": self._get_financial_rules(),
            "ecommerce": self._get_ecommerce_rules(),
            "education": self._get_education_rules(),
            "government": self._get_government_rules()
        }
        
        for industry, rules in industry_rules.items():
            self._create_industry_rules(industry, rules)
    
    def _get_healthcare_rules(self) -> List[Dict[str, Any]]:
        """医疗行业规则"""
        return [
            {
                "rule_name": "HIPAA患者信息保护",
                "rule_type": "SENSITIVE",
                "field_pattern": r"(病历|诊断|病情|医疗记录|健康档案|患者信息|PHI)",
                "risk_level": "HIGH",
                "description": "HIPAA要求保护患者健康信息",
                "industry_type": "healthcare",
                "standard": "HIPAA"
            },
            {
                "rule_name": "医疗数据最小化原则",
                "rule_type": "RETENTION",
                "field_pattern": r"(医疗|健康|诊断|治疗)",
                "risk_level": "MEDIUM",
                "description": "医疗数据应遵循最小化原则",
                "industry_type": "healthcare",
                "standard": "HIPAA"
            },
            {
                "rule_name": "患者同意机制",
                "rule_type": "CONSENT",
                "field_pattern": r"(患者|病人|医疗)",
                "risk_level": "HIGH",
                "description": "处理患者信息需要明确同意",
                "industry_type": "healthcare",
                "standard": "HIPAA"
            },
            {
                "rule_name": "医疗数据加密要求",
                "rule_type": "SECURITY",
                "field_pattern": r"(医疗|健康|诊断)",
                "risk_level": "HIGH",
                "description": "医疗数据必须加密存储",
                "industry_type": "healthcare",
                "standard": "HIPAA"
            }
        ]
    
    def _get_financial_rules(self) -> List[Dict[str, Any]]:
        """金融行业规则"""
        return [
            {
                "rule_name": "PCI DSS支付卡数据保护",
                "rule_type": "SENSITIVE",
                "field_pattern": r"(信用卡|银行卡|支付|交易|金融)",
                "risk_level": "HIGH",
                "description": "PCI DSS要求保护支付卡数据",
                "industry_type": "financial",
                "standard": "PCI_DSS"
            },
            {
                "rule_name": "金融数据加密要求",
                "rule_type": "SECURITY",
                "field_pattern": r"(银行|金融|支付|交易)",
                "risk_level": "HIGH",
                "description": "金融数据必须加密存储和传输",
                "industry_type": "financial",
                "standard": "PCI_DSS"
            },
            {
                "rule_name": "反洗钱数据保留",
                "rule_type": "RETENTION",
                "field_pattern": r"(交易|支付|金融)",
                "risk_level": "MEDIUM",
                "description": "反洗钱要求保留交易记录",
                "industry_type": "financial",
                "standard": "AML"
            },
            {
                "rule_name": "金融数据访问控制",
                "rule_type": "ACCESS",
                "field_pattern": r"(银行|金融|账户)",
                "risk_level": "HIGH",
                "description": "金融数据访问需要严格权限控制",
                "industry_type": "financial",
                "standard": "PCI_DSS"
            }
        ]
    
    def _get_ecommerce_rules(self) -> List[Dict[str, Any]]:
        """电商行业规则"""
        return [
            {
                "rule_name": "消费者数据保护",
                "rule_type": "PII",
                "field_pattern": r"(客户|用户|消费者|购买)",
                "risk_level": "MEDIUM",
                "description": "保护消费者个人信息",
                "industry_type": "ecommerce",
                "standard": "GDPR"
            },
            {
                "rule_name": "支付数据安全",
                "rule_type": "SENSITIVE",
                "field_pattern": r"(支付|订单|交易)",
                "risk_level": "HIGH",
                "description": "保护支付和交易数据",
                "industry_type": "ecommerce",
                "standard": "PCI_DSS"
            },
            {
                "rule_name": "营销同意机制",
                "rule_type": "CONSENT",
                "field_pattern": r"(营销|推广|广告)",
                "risk_level": "MEDIUM",
                "description": "营销活动需要用户同意",
                "industry_type": "ecommerce",
                "standard": "GDPR"
            }
        ]
    
    def _get_education_rules(self) -> List[Dict[str, Any]]:
        """教育行业规则"""
        return [
            {
                "rule_name": "学生隐私保护",
                "rule_type": "PII",
                "field_pattern": r"(学生|学员|教育|成绩)",
                "risk_level": "MEDIUM",
                "description": "保护学生个人信息",
                "industry_type": "education",
                "standard": "FERPA"
            },
            {
                "rule_name": "教育数据最小化",
                "rule_type": "RETENTION",
                "field_pattern": r"(教育|学习|成绩)",
                "risk_level": "MEDIUM",
                "description": "教育数据应遵循最小化原则",
                "industry_type": "education",
                "standard": "FERPA"
            }
        ]
    
    def _get_government_rules(self) -> List[Dict[str, Any]]:
        """政府行业规则"""
        return [
            {
                "rule_name": "政府数据分类保护",
                "rule_type": "CLASSIFICATION",
                "field_pattern": r"(政府|公共|行政)",
                "risk_level": "HIGH",
                "description": "政府数据需要分类保护",
                "industry_type": "government",
                "standard": "FISMA"
            },
            {
                "rule_name": "公共数据开放原则",
                "rule_type": "OPENNESS",
                "field_pattern": r"(公共|政府|行政)",
                "risk_level": "LOW",
                "description": "公共数据应遵循开放原则",
                "industry_type": "government",
                "standard": "FISMA"
            }
        ]
    
    def _create_industry_rules(self, industry: str, rules: List[Dict[str, Any]]):
        """创建行业规则"""
        try:
            # 检查是否已存在该行业的规则
            existing_rules = self.db.query(ComplianceRule).filter(
                ComplianceRule.industry_type == industry
            ).count()
            
            if existing_rules > 0:
                logger.info(f"行业 {industry} 的规则已存在，跳过创建")
                return
            
            # 创建规则
            for rule_data in rules:
                rule = ComplianceRule(**rule_data)
                self.db.add(rule)
            
            self.db.commit()
            logger.info(f"✅ 创建行业 {industry} 规则成功: {len(rules)} 个规则")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ 创建行业 {industry} 规则失败: {e}")
            raise
    
    def get_industry_rules(self, industry: str) -> List[ComplianceRule]:
        """获取特定行业的规则"""
        try:
            rules = self.db.query(ComplianceRule).filter(
                ComplianceRule.industry_type == industry,
                ComplianceRule.is_active == True
            ).all()
            
            logger.info(f"✅ 获取行业 {industry} 规则成功: {len(rules)} 个规则")
            return rules
            
        except Exception as e:
            logger.error(f"❌ 获取行业 {industry} 规则失败: {e}")
            raise
    
    def get_industry_standards(self, industry: str) -> List[str]:
        """获取特定行业适用的标准"""
        industry_standards = {
            "healthcare": ["HIPAA", "GDPR", "FDA"],
            "financial": ["PCI_DSS", "GDPR", "SOX", "AML"],
            "ecommerce": ["GDPR", "PCI_DSS", "CCPA"],
            "education": ["FERPA", "GDPR", "COPPA"],
            "government": ["FISMA", "NIST", "GDPR"],
            "general": ["GDPR", "PIPL", "CCPA"]
        }
        
        return industry_standards.get(industry, ["GDPR", "PIPL"])
    
    def get_industry_compliance_requirements(self, industry: str) -> Dict[str, Any]:
        """获取行业合规要求"""
        requirements = {
            "healthcare": {
                "data_types": ["患者信息", "医疗记录", "诊断数据", "治疗记录"],
                "key_principles": [
                    "患者隐私保护",
                    "数据最小化",
                    "同意机制",
                    "数据加密",
                    "访问控制"
                ],
                "retention_period": "7年",
                "encryption_required": True,
                "consent_required": True,
                "audit_required": True
            },
            "financial": {
                "data_types": ["客户信息", "交易记录", "支付数据", "账户信息"],
                "key_principles": [
                    "数据安全",
                    "访问控制",
                    "加密存储",
                    "审计跟踪",
                    "数据保留"
                ],
                "retention_period": "5年",
                "encryption_required": True,
                "consent_required": True,
                "audit_required": True
            },
            "ecommerce": {
                "data_types": ["客户信息", "订单数据", "支付信息", "营销数据"],
                "key_principles": [
                    "消费者保护",
                    "数据最小化",
                    "同意机制",
                    "数据安全",
                    "透明度"
                ],
                "retention_period": "3年",
                "encryption_required": True,
                "consent_required": True,
                "audit_required": False
            },
            "education": {
                "data_types": ["学生信息", "成绩数据", "教育记录", "学习数据"],
                "key_principles": [
                    "学生隐私",
                    "数据最小化",
                    "家长同意",
                    "数据安全",
                    "教育目的"
                ],
                "retention_period": "5年",
                "encryption_required": True,
                "consent_required": True,
                "audit_required": True
            },
            "government": {
                "data_types": ["公民信息", "公共数据", "行政记录", "政策数据"],
                "key_principles": [
                    "数据分类",
                    "访问控制",
                    "数据安全",
                    "透明度",
                    "公共利益"
                ],
                "retention_period": "10年",
                "encryption_required": True,
                "consent_required": False,
                "audit_required": True
            }
        }
        
        return requirements.get(industry, {
            "data_types": ["个人信息", "业务数据"],
            "key_principles": ["数据保护", "隐私保护", "数据安全"],
            "retention_period": "3年",
            "encryption_required": True,
            "consent_required": True,
            "audit_required": False
        })
    
    def create_custom_industry_rule(self, industry: str, rule_data: Dict[str, Any]) -> ComplianceRule:
        """创建自定义行业规则"""
        try:
            # 添加行业类型
            rule_data["industry_type"] = industry
            
            # 创建规则
            rule = ComplianceRule(**rule_data)
            self.db.add(rule)
            self.db.commit()
            self.db.refresh(rule)
            
            logger.info(f"✅ 创建自定义行业规则成功: {industry} - {rule.rule_name}")
            return rule
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ 创建自定义行业规则失败: {e}")
            raise
    
    def get_industry_compliance_score(self, industry: str, violations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算行业合规评分"""
        try:
            # 获取行业规则
            industry_rules = self.get_industry_rules(industry)
            industry_requirements = self.get_industry_compliance_requirements(industry)
            
            # 计算基础评分
            total_rules = len(industry_rules)
            violated_rules = len(violations)
            compliance_score = max(0, 100 - (violated_rules / total_rules * 100)) if total_rules > 0 else 100
            
            # 根据行业要求调整评分
            if industry_requirements.get("encryption_required") and not self._check_encryption_compliance(violations):
                compliance_score -= 20
            
            if industry_requirements.get("consent_required") and not self._check_consent_compliance(violations):
                compliance_score -= 15
            
            if industry_requirements.get("audit_required") and not self._check_audit_compliance(violations):
                compliance_score -= 10
            
            # 确保评分在0-100范围内
            compliance_score = max(0, min(100, compliance_score))
            
            result = {
                "industry": industry,
                "compliance_score": round(compliance_score, 2),
                "total_rules": total_rules,
                "violated_rules": violated_rules,
                "compliance_level": self._get_compliance_level(compliance_score),
                "requirements_met": {
                    "encryption": self._check_encryption_compliance(violations),
                    "consent": self._check_consent_compliance(violations),
                    "audit": self._check_audit_compliance(violations)
                },
                "recommendations": self._get_industry_recommendations(industry, violations)
            }
            
            logger.info(f"✅ 计算行业合规评分成功: {industry} - {compliance_score}")
            return result
            
        except Exception as e:
            logger.error(f"❌ 计算行业合规评分失败: {e}")
            raise
    
    def _check_encryption_compliance(self, violations: List[Dict[str, Any]]) -> bool:
        """检查加密合规性"""
        encryption_violations = [v for v in violations if "加密" in v.get("violation_reason", "")]
        return len(encryption_violations) == 0
    
    def _check_consent_compliance(self, violations: List[Dict[str, Any]]) -> bool:
        """检查同意合规性"""
        consent_violations = [v for v in violations if "同意" in v.get("violation_reason", "")]
        return len(consent_violations) == 0
    
    def _check_audit_compliance(self, violations: List[Dict[str, Any]]) -> bool:
        """检查审计合规性"""
        audit_violations = [v for v in violations if "审计" in v.get("violation_reason", "")]
        return len(audit_violations) == 0
    
    def _get_compliance_level(self, score: float) -> str:
        """获取合规等级"""
        if score >= 90:
            return "优秀"
        elif score >= 80:
            return "良好"
        elif score >= 70:
            return "一般"
        elif score >= 60:
            return "较差"
        else:
            return "不合格"
    
    def _get_industry_recommendations(self, industry: str, violations: List[Dict[str, Any]]) -> List[str]:
        """获取行业特定建议"""
        recommendations = []
        
        if industry == "healthcare":
            recommendations.extend([
                "实施HIPAA合规措施",
                "加强患者数据加密",
                "建立访问控制机制",
                "定期进行合规审计"
            ])
        elif industry == "financial":
            recommendations.extend([
                "实施PCI DSS合规措施",
                "加强支付数据保护",
                "建立反洗钱监控",
                "实施数据加密"
            ])
        elif industry == "ecommerce":
            recommendations.extend([
                "实施GDPR合规措施",
                "加强消费者数据保护",
                "建立同意管理机制",
                "实施数据最小化"
            ])
        
        # 通用建议
        if len(violations) > 5:
            recommendations.append("建议进行全面合规审查")
        
        return recommendations


# 工厂函数
def get_industry_specific_rules_service(db_session: Session = None) -> IndustrySpecificRulesService:
    """获取行业特定规则服务实例"""
    if db_session is None:
        db_session = next(get_db())
    
    return IndustrySpecificRulesService(db_session)
