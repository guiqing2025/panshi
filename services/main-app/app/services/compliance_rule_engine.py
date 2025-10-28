"""
合规规则引擎服务
基于corereq.md中定义的规则检测逻辑实现
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.compliance_audit import (
    ComplianceRule, UploadedData, DataRow, ComplianceCheck,
    ComplianceRuleCreate, ComplianceCheckRequest
)
from app.database.session import get_db

logger = logging.getLogger(__name__)


class ComplianceRuleEngine:
    """合规规则引擎"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self._init_default_rules()
    
    def _init_default_rules(self):
        """初始化默认合规规则"""
        default_rules = [
            {
                "rule_name": "手机号格式检查",
                "rule_type": "PII",
                "field_pattern": r"^1[3-9]\d{9}$",
                "risk_level": "HIGH",
                "description": "手机号必须符合中国大陆格式",
                "industry_type": "general",
                "standard": "PIPL"
            },
            {
                "rule_name": "身份证号格式检查", 
                "rule_type": "PII",
                "field_pattern": r"^\d{17}[\dXx]$",
                "risk_level": "HIGH",
                "description": "身份证号必须符合18位格式",
                "industry_type": "general",
                "standard": "PIPL"
            },
            {
                "rule_name": "敏感信息检测",
                "rule_type": "SENSITIVE",
                "field_pattern": r"(银行账号|信用卡|密码|密码|secret|password)",
                "risk_level": "HIGH",
                "description": "禁止包含银行账号等敏感信息",
                "industry_type": "general",
                "standard": "PIPL"
            },
            {
                "rule_name": "邮箱格式检查",
                "rule_type": "PII", 
                "field_pattern": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
                "risk_level": "MEDIUM",
                "description": "邮箱地址格式检查",
                "industry_type": "general",
                "standard": "GDPR"
            },
            {
                "rule_name": "银行卡号检测",
                "rule_type": "SENSITIVE",
                "field_pattern": r"^\d{16,19}$",
                "risk_level": "HIGH",
                "description": "银行卡号检测",
                "industry_type": "financial",
                "standard": "PCI_DSS"
            },
            {
                "rule_name": "医疗信息检测",
                "rule_type": "SENSITIVE",
                "field_pattern": r"(病历|诊断|病情|医疗记录|健康档案)",
                "risk_level": "HIGH",
                "description": "医疗信息检测",
                "industry_type": "healthcare",
                "standard": "HIPAA"
            }
        ]
        
        # 检查是否已有规则，如果没有则创建默认规则
        existing_rules = self.db.query(ComplianceRule).count()
        if existing_rules == 0:
            for rule_data in default_rules:
                rule = ComplianceRule(**rule_data)
                self.db.add(rule)
            self.db.commit()
            logger.info(f"✅ 创建了{len(default_rules)}个默认合规规则")
    
    def create_rule(self, rule_data: ComplianceRuleCreate) -> ComplianceRule:
        """创建新的合规规则"""
        try:
            rule = ComplianceRule(
                rule_name=rule_data.rule_name,
                rule_type=rule_data.rule_type,
                field_pattern=rule_data.field_pattern,
                risk_level=rule_data.risk_level,
                description=rule_data.description,
                industry_type=rule_data.industry_type,
                standard=rule_data.standard
            )
            
            self.db.add(rule)
            self.db.commit()
            self.db.refresh(rule)
            
            logger.info(f"✅ 创建合规规则成功: {rule.rule_name}")
            return rule
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ 创建合规规则失败: {e}")
            raise
    
    def get_rules(self, rule_type: str = None, industry_type: str = None, 
                  standard: str = None, is_active: bool = True) -> List[ComplianceRule]:
        """获取合规规则列表"""
        try:
            query = self.db.query(ComplianceRule)
            
            if rule_type:
                query = query.filter(ComplianceRule.rule_type == rule_type)
            if industry_type:
                query = query.filter(ComplianceRule.industry_type == industry_type)
            if standard:
                query = query.filter(ComplianceRule.standard == standard)
            if is_active is not None:
                query = query.filter(ComplianceRule.is_active == is_active)
            
            rules = query.all()
            logger.info(f"✅ 获取到{len(rules)}个合规规则")
            return rules
            
        except Exception as e:
            logger.error(f"❌ 获取合规规则失败: {e}")
            raise
    
    def check_data_compliance(self, request: ComplianceCheckRequest) -> List[ComplianceCheck]:
        """检查数据合规性"""
        try:
            logger.info(f"开始合规检查: data_id={request.data_id}")
            
            # 获取上传的数据
            uploaded_data = self.db.query(UploadedData).filter(
                UploadedData.data_id == request.data_id
            ).first()
            
            if not uploaded_data:
                raise ValueError(f"数据不存在: data_id={request.data_id}")
            
            # 获取数据行
            data_rows = self.db.query(DataRow).filter(
                DataRow.data_id == request.data_id
            ).all()
            
            if not data_rows:
                raise ValueError(f"数据行为空: data_id={request.data_id}")
            
            # 获取要检查的规则
            if request.check_all_rules:
                rules = self.get_rules(is_active=True)
            else:
                rules = self.db.query(ComplianceRule).filter(
                    ComplianceRule.rule_id.in_(request.rule_ids)
                ).all()
            
            compliance_checks = []
            
            # 对每个数据行和每个规则进行检查
            for data_row in data_rows:
                for rule in rules:
                    check_result = self._perform_single_check(data_row, rule)
                    compliance_checks.append(check_result)
            
            # 保存检查结果
            self.db.add_all(compliance_checks)
            self.db.commit()
            
            logger.info(f"✅ 合规检查完成: 检查了{len(data_rows)}行数据，{len(rules)}个规则")
            return compliance_checks
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ 合规检查失败: {e}")
            raise
    
    def _perform_single_check(self, data_row: DataRow, rule: ComplianceRule) -> ComplianceCheck:
        """执行单个合规检查"""
        try:
            # 使用正则表达式检查字段值
            is_compliant = True
            violation_reason = None
            risk_score = 0
            
            if rule.field_pattern and data_row.field_value:
                pattern_match = re.search(rule.field_pattern, data_row.field_value, re.IGNORECASE)
                
                if rule.rule_type == "PII":
                    # PII类型：匹配表示合规
                    is_compliant = bool(pattern_match)
                    if not is_compliant:
                        violation_reason = f"{rule.rule_name}: 格式不符合要求"
                        risk_score = self._calculate_risk_score(rule.risk_level)
                elif rule.rule_type == "SENSITIVE":
                    # 敏感信息类型：匹配表示违规
                    is_compliant = not bool(pattern_match)
                    if not is_compliant:
                        violation_reason = f"{rule.rule_name}: 包含敏感信息"
                        risk_score = self._calculate_risk_score(rule.risk_level)
            
            # 创建检查结果
            check = ComplianceCheck(
                data_id=data_row.data_id,
                row_id=data_row.row_id,
                rule_id=rule.rule_id,
                field_name=data_row.field_name,
                field_value=data_row.field_value,
                is_compliant=is_compliant,
                violation_reason=violation_reason,
                risk_score=risk_score,
                check_method="regex_pattern",
                confidence_score=0.95 if is_compliant else 0.90,
                remediation_suggestion=self._get_remediation_suggestion(rule, is_compliant)
            )
            
            return check
            
        except Exception as e:
            logger.error(f"❌ 单个合规检查失败: {e}")
            raise
    
    def _calculate_risk_score(self, risk_level: str) -> int:
        """计算风险评分"""
        risk_scores = {
            "HIGH": 90,
            "MEDIUM": 60,
            "LOW": 30
        }
        return risk_scores.get(risk_level, 50)
    
    def _get_remediation_suggestion(self, rule: ComplianceRule, is_compliant: bool) -> str:
        """获取修复建议"""
        if is_compliant:
            return "数据符合合规要求"
        
        if rule.rule_type == "PII":
            return f"请确保{rule.rule_name}，参考标准: {rule.standard}"
        elif rule.rule_type == "SENSITIVE":
            return f"请移除或加密敏感信息，参考标准: {rule.standard}"
        else:
            return f"请根据{rule.standard}标准进行整改"
    
    def get_violation_summary(self, data_id: int) -> Dict[str, Any]:
        """获取违规摘要"""
        try:
            # 获取检查结果
            checks = self.db.query(ComplianceCheck).filter(
                ComplianceCheck.data_id == data_id
            ).all()
            
            if not checks:
                return {
                    "total_checks": 0,
                    "total_violations": 0,
                    "high_risk_count": 0,
                    "medium_risk_count": 0,
                    "low_risk_count": 0,
                    "overall_risk_score": 0
                }
            
            # 统计违规情况
            violations = [c for c in checks if not c.is_compliant]
            high_risk = [v for v in violations if v.risk_score >= 80]
            medium_risk = [v for v in violations if 50 <= v.risk_score < 80]
            low_risk = [v for v in violations if v.risk_score < 50]
            
            # 计算总体风险评分
            overall_risk_score = sum(v.risk_score for v in violations) / len(violations) if violations else 0
            
            summary = {
                "total_checks": len(checks),
                "total_violations": len(violations),
                "high_risk_count": len(high_risk),
                "medium_risk_count": len(medium_risk),
                "low_risk_count": len(low_risk),
                "overall_risk_score": round(overall_risk_score, 2),
                "violation_details": [
                    {
                        "rule_name": v.rule.rule_name if v.rule else "未知规则",
                        "field_name": v.field_name,
                        "violation_reason": v.violation_reason,
                        "risk_score": v.risk_score,
                        "remediation": v.remediation_suggestion
                    }
                    for v in violations
                ]
            }
            
            logger.info(f"✅ 获取违规摘要成功: data_id={data_id}")
            return summary
            
        except Exception as e:
            logger.error(f"❌ 获取违规摘要失败: {e}")
            raise
    
    def update_rule(self, rule_id: int, update_data: Dict[str, Any]) -> ComplianceRule:
        """更新合规规则"""
        try:
            rule = self.db.query(ComplianceRule).filter(
                ComplianceRule.rule_id == rule_id
            ).first()
            
            if not rule:
                raise ValueError(f"规则不存在: rule_id={rule_id}")
            
            # 更新字段
            for key, value in update_data.items():
                if hasattr(rule, key):
                    setattr(rule, key, value)
            
            rule.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(rule)
            
            logger.info(f"✅ 更新合规规则成功: {rule.rule_name}")
            return rule
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ 更新合规规则失败: {e}")
            raise
    
    def delete_rule(self, rule_id: int) -> bool:
        """删除合规规则"""
        try:
            rule = self.db.query(ComplianceRule).filter(
                ComplianceRule.rule_id == rule_id
            ).first()
            
            if not rule:
                raise ValueError(f"规则不存在: rule_id={rule_id}")
            
            # 软删除：设置为非活跃状态
            rule.is_active = False
            rule.updated_at = datetime.utcnow()
            self.db.commit()
            
            logger.info(f"✅ 删除合规规则成功: {rule.rule_name}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ 删除合规规则失败: {e}")
            raise


# 工厂函数
def get_compliance_rule_engine(db_session: Session = None) -> ComplianceRuleEngine:
    """获取合规规则引擎实例"""
    if db_session is None:
        db_session = next(get_db())
    
    return ComplianceRuleEngine(db_session)
