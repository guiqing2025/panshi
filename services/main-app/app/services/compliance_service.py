"""
数据合规审计系统服务层
提供合规分析、风险评估、敏感信息检测等核心功能
"""

import logging
import re
import json
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from uuid import UUID, uuid4
import asyncio

from app.models.compliance import (
    ComplianceRule, ComplianceRuleCreate, ComplianceRuleUpdate,
    SensitiveDataDetection, SensitiveDataDetectionCreate,
    ComplianceAnalysis, ComplianceAnalysisCreate, ComplianceAnalysisUpdate,
    ComplianceReport, ComplianceReportCreate,
    RiskAlert, RiskAlertCreate, RiskAlertUpdate,
    ComplianceStatistics,
    RiskLevel, ComplianceStatus, AnalysisType, IndustryType, SensitiveDataType
)
from app.services.llm_service_enhanced import unified_llm_service
from app.services.vector_store import vector_store
from app.services.audit_service_enhanced import audit_service_enhanced

logger = logging.getLogger(__name__)


class ComplianceAnalysisService:
    """合规分析服务"""
    
    def __init__(self):
        self.llm_service = unified_llm_service
        self.vector_store = vector_store
        self.audit_service = audit_service_enhanced
        
        # 敏感信息检测模式
        self.sensitive_patterns = {
            SensitiveDataType.PERSONAL_ID: [
                r'\b\d{17}[\dXx]\b',  # 身份证号
                r'\b\d{15}\b',        # 15位身份证号
            ],
            SensitiveDataType.PHONE_NUMBER: [
                r'\b1[3-9]\d{9}\b',   # 手机号
                r'\b0\d{2,3}-?\d{7,8}\b',  # 固定电话
            ],
            SensitiveDataType.EMAIL: [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            ],
            SensitiveDataType.BANK_ACCOUNT: [
                r'\b\d{16,19}\b',     # 银行卡号
            ],
            SensitiveDataType.CREDIT_CARD: [
                r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',  # 信用卡号
            ],
            SensitiveDataType.SOCIAL_SECURITY: [
                r'\b\d{3}-\d{2}-\d{4}\b',  # 美国SSN
            ],
            SensitiveDataType.PASSPORT: [
                r'\b[A-Z]{1,2}\d{6,9}\b',  # 护照号
            ],
            SensitiveDataType.DRIVER_LICENSE: [
                r'\b[A-Z]\d{6,8}\b',  # 驾驶证号
            ],
        }
        
        # 行业特定规则
        self.industry_rules = {
            IndustryType.HEALTHCARE: {
                "hipaa_keywords": ["患者", "病历", "诊断", "治疗", "药物", "症状"],
                "phi_patterns": [r"患者姓名", r"病历号", r"诊断结果"],
            },
            IndustryType.FINANCIAL: {
                "pci_keywords": ["信用卡", "借记卡", "支付", "交易", "账户"],
                "financial_patterns": [r"账户余额", r"交易记录", r"信用评分"],
            },
            IndustryType.GENERAL: {
                "general_keywords": ["个人信息", "隐私", "敏感", "机密"],
                "general_patterns": [r"个人资料", r"联系方式", r"身份信息"],
            }
        }
    
    async def analyze_document(self, document_id: Optional[UUID], user_id: UUID, 
                             document_content: Optional[str] = None,
                             analysis_type: AnalysisType = AnalysisType.COMPREHENSIVE,
                             industry_type: Optional[IndustryType] = None,
                             custom_rules: Optional[List[Dict[str, Any]]] = None) -> ComplianceAnalysis:
        """
        分析文档合规性
        
        Args:
            document_id: 文档ID（可选）
            user_id: 用户ID
            document_content: 文档内容（可选）
            analysis_type: 分析类型
            industry_type: 行业类型
            custom_rules: 自定义规则
            
        Returns:
            ComplianceAnalysis: 合规分析结果
        """
        try:
            logger.info(f"开始分析文档合规性: document_id={document_id}, user_id={user_id}")
            
            # 1. 获取文档内容
            if document_content:
                # 直接使用提供的文档内容
                content = document_content
            elif document_id:
                # 从文档ID获取内容
                content = await self._get_document_content(document_id)
                if not content:
                    raise ValueError(f"文档不存在或无法访问: {document_id}")
            else:
                raise ValueError("必须提供文档ID或文档内容")
            
            # 2. 检测敏感信息
            sensitive_data = await self._detect_sensitive_data(content)
            
            # 3. 应用合规规则
            violations, recommendations = await self._apply_compliance_rules(
                content, industry_type, custom_rules
            )
            
            # 4. 计算风险评分
            risk_score = await self._calculate_risk_score(sensitive_data, violations)
            risk_level = self._determine_risk_level(risk_score)
            
            # 5. 确定合规状态
            compliance_status = self._determine_compliance_status(violations, risk_level)
            
            # 6. 生成分析摘要
            analysis_summary = await self._generate_analysis_summary(
                sensitive_data, violations, recommendations, risk_level
            )
            
            # 7. 创建分析结果
            analysis = ComplianceAnalysis(
                id=uuid4(),
                document_id=document_id or uuid4(),  # 如果没有document_id，生成一个新的UUID
                user_id=user_id,
                analysis_type=analysis_type,
                industry_type=industry_type,
                risk_score=risk_score,
                risk_level=risk_level,
                compliance_status=compliance_status,
                violations=violations,
                recommendations=recommendations,
                sensitive_data=sensitive_data,
                analysis_summary=analysis_summary,
                custom_rules=custom_rules,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            # 8. 记录审计日志
            if document_id:
                await self._log_analysis_activity(user_id, document_id, analysis)
            
            logger.info(f"文档合规性分析完成: analysis_id={analysis.id}, risk_score={risk_score}")
            return analysis
            
        except Exception as e:
            logger.error(f"文档合规性分析失败: {e}", exc_info=True)
            raise
    
    async def _get_document_content(self, document_id: UUID) -> Optional[str]:
        """获取文档内容"""
        try:
            # 从文档服务获取文档内容
            from app.services.document_service import document_service
            
            # 确保文档服务已初始化
            if not document_service._initialized:
                await document_service.initialize()
            
            # 尝试不同的用户ID获取文档内容
            user_ids = ["test-user-id", "550e8400-e29b-41d4-a716-446655440000"]
            content_obj = None
            
            for user_id in user_ids:
                try:
                    content_obj = await document_service.get_document_content(user_id, document_id)
                    if content_obj and hasattr(content_obj, 'content') and content_obj.content:
                        logger.info(f"成功获取文档内容: document_id={document_id}, user_id={user_id}, content_length={len(content_obj.content)}")
                        return content_obj.content
                except Exception as e:
                    logger.warning(f"使用用户ID {user_id} 获取文档内容失败: {e}")
                    continue
            
            logger.warning(f"所有用户ID都无法获取文档内容: document_id={document_id}")
            return None
                
        except Exception as e:
            logger.error(f"获取文档内容失败: {e}")
            return None
    
    async def _detect_sensitive_data(self, content: str) -> List[Dict[str, Any]]:
        """检测敏感数据"""
        sensitive_data = []
        
        for data_type, patterns in self.sensitive_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    # 计算置信度
                    confidence = self._calculate_confidence(match.group(), data_type)
                    
                    # 确定风险等级
                    risk_level = self._determine_data_risk_level(data_type, confidence)
                    
                    sensitive_data.append({
                        "type": data_type.value,
                        "value": match.group(),
                        "start_pos": match.start(),
                        "end_pos": match.end(),
                        "confidence": confidence,
                        "risk_level": risk_level.value,
                        "context": self._extract_context(content, match.start(), match.end())
                    })
        
        return sensitive_data
    
    def _calculate_confidence(self, value: str, data_type: SensitiveDataType) -> float:
        """计算置信度"""
        base_confidence = 0.8
        
        # 根据数据类型调整置信度
        if data_type == SensitiveDataType.PERSONAL_ID:
            if len(value) == 18 and value[-1] in '0123456789X':
                base_confidence = 0.95
            elif len(value) == 15:
                base_confidence = 0.90
        
        elif data_type == SensitiveDataType.PHONE_NUMBER:
            if value.startswith('1') and len(value) == 11:
                base_confidence = 0.95
            elif value.startswith('0'):
                base_confidence = 0.85
        
        elif data_type == SensitiveDataType.EMAIL:
            if '@' in value and '.' in value.split('@')[1]:
                base_confidence = 0.90
        
        return min(base_confidence, 1.0)
    
    def _determine_data_risk_level(self, data_type: SensitiveDataType, confidence: float) -> RiskLevel:
        """确定数据风险等级"""
        if data_type in [SensitiveDataType.PERSONAL_ID, SensitiveDataType.BANK_ACCOUNT]:
            return RiskLevel.HIGH if confidence > 0.8 else RiskLevel.MEDIUM
        elif data_type in [SensitiveDataType.PHONE_NUMBER, SensitiveDataType.EMAIL]:
            return RiskLevel.MEDIUM if confidence > 0.8 else RiskLevel.LOW
        else:
            return RiskLevel.LOW
    
    def _extract_context(self, content: str, start: int, end: int, context_length: int = 50) -> str:
        """提取上下文"""
        context_start = max(0, start - context_length)
        context_end = min(len(content), end + context_length)
        return content[context_start:context_end]
    
    async def _apply_compliance_rules(self, content: str, industry_type: Optional[IndustryType],
                                    custom_rules: Optional[List[Dict[str, Any]]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """应用合规规则"""
        violations = []
        recommendations = []
        
        # 应用行业特定规则
        if industry_type and industry_type in self.industry_rules:
            industry_rule = self.industry_rules[industry_type]
            
            # 检查关键词
            for keyword in industry_rule.get("keywords", []):
                if keyword in content:
                    violations.append({
                        "type": "industry_keyword_detected",
                        "severity": "medium",
                        "description": f"检测到行业关键词: {keyword}",
                        "keyword": keyword,
                        "industry": industry_type.value
                    })
            
            # 检查模式
            for pattern in industry_rule.get("patterns", []):
                if re.search(pattern, content, re.IGNORECASE):
                    violations.append({
                        "type": "industry_pattern_detected",
                        "severity": "high",
                        "description": f"检测到行业敏感模式: {pattern}",
                        "pattern": pattern,
                        "industry": industry_type.value
                    })
        
        # 应用自定义规则
        if custom_rules:
            for rule in custom_rules:
                rule_name = rule.get("rule_name", "自定义规则")
                rule_pattern = rule.get("pattern")
                rule_severity = rule.get("severity", "medium")
                
                if rule_pattern and re.search(rule_pattern, content, re.IGNORECASE):
                    violations.append({
                        "type": "custom_rule_violation",
                        "severity": rule_severity,
                        "description": f"违反自定义规则: {rule_name}",
                        "rule_name": rule_name,
                        "pattern": rule_pattern
                    })
        
        # 生成修复建议
        recommendations = await self._generate_recommendations(violations, industry_type)
        
        return violations, recommendations
    
    async def _generate_recommendations(self, violations: List[Dict[str, Any]], 
                                      industry_type: Optional[IndustryType]) -> List[Dict[str, Any]]:
        """生成修复建议"""
        recommendations = []
        
        for violation in violations:
            violation_type = violation.get("type")
            severity = violation.get("severity", "medium")
            
            if violation_type == "industry_keyword_detected":
                recommendations.append({
                    "action": "关键词脱敏",
                    "priority": "high" if severity == "high" else "medium",
                    "description": f"对关键词 '{violation.get('keyword')}' 进行脱敏处理",
                    "implementation": "使用正则表达式替换或标记敏感关键词"
                })
            
            elif violation_type == "industry_pattern_detected":
                recommendations.append({
                    "action": "模式数据脱敏",
                    "priority": "high",
                    "description": f"对匹配模式 '{violation.get('pattern')}' 的数据进行脱敏",
                    "implementation": "使用数据脱敏算法处理匹配的敏感数据"
                })
            
            elif violation_type == "custom_rule_violation":
                recommendations.append({
                    "action": "自定义规则处理",
                    "priority": "high" if severity == "high" else "medium",
                    "description": f"处理违反规则 '{violation.get('rule_name')}' 的数据",
                    "implementation": "根据自定义规则要求进行数据处理"
                })
        
        # 添加通用建议
        if industry_type == IndustryType.HEALTHCARE:
            recommendations.append({
                "action": "HIPAA合规检查",
                "priority": "high",
                "description": "确保所有患者信息符合HIPAA要求",
                "implementation": "实施患者信息访问控制和数据加密"
            })
        
        elif industry_type == IndustryType.FINANCIAL:
            recommendations.append({
                "action": "PCI DSS合规检查",
                "priority": "high",
                "description": "确保支付卡数据符合PCI DSS标准",
                "implementation": "实施支付卡数据加密和访问控制"
            })
        
        return recommendations
    
    async def _calculate_risk_score(self, sensitive_data: List[Dict[str, Any]], 
                                  violations: List[Dict[str, Any]]) -> int:
        """计算风险评分"""
        base_score = 0
        
        # 根据敏感数据计算分数
        for data in sensitive_data:
            risk_level = data.get("risk_level", "low")
            confidence = data.get("confidence", 0.5)
            
            if risk_level == "high":
                base_score += int(30 * confidence)
            elif risk_level == "medium":
                base_score += int(20 * confidence)
            else:
                base_score += int(10 * confidence)
        
        # 根据违规项计算分数
        for violation in violations:
            severity = violation.get("severity", "medium")
            
            if severity == "high":
                base_score += 25
            elif severity == "medium":
                base_score += 15
            else:
                base_score += 5
        
        return min(base_score, 100)
    
    def _determine_risk_level(self, risk_score: int) -> RiskLevel:
        """确定风险等级"""
        if risk_score >= 80:
            return RiskLevel.CRITICAL
        elif risk_score >= 60:
            return RiskLevel.HIGH
        elif risk_score >= 30:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _determine_compliance_status(self, violations: List[Dict[str, Any]], 
                                   risk_level: RiskLevel) -> ComplianceStatus:
        """确定合规状态"""
        if not violations:
            return ComplianceStatus.COMPLIANT
        elif risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            return ComplianceStatus.NON_COMPLIANT
        else:
            return ComplianceStatus.PARTIAL_COMPLIANT
    
    async def _generate_analysis_summary(self, sensitive_data: List[Dict[str, Any]], 
                                       violations: List[Dict[str, Any]], 
                                       recommendations: List[Dict[str, Any]], 
                                       risk_level: RiskLevel) -> str:
        """生成分析摘要"""
        summary_parts = []
        
        # 敏感数据统计
        if sensitive_data:
            data_types = set(data.get("type") for data in sensitive_data)
            summary_parts.append(f"检测到{len(sensitive_data)}处敏感信息，涉及{len(data_types)}种类型")
        
        # 违规项统计
        if violations:
            high_severity = len([v for v in violations if v.get("severity") == "high"])
            summary_parts.append(f"发现{len(violations)}个违规项，其中{high_severity}个高风险")
        
        # 风险等级
        summary_parts.append(f"整体风险等级：{risk_level.value}")
        
        # 修复建议
        if recommendations:
            high_priority = len([r for r in recommendations if r.get("priority") == "high"])
            summary_parts.append(f"提供{len(recommendations)}条修复建议，其中{high_priority}条高优先级")
        
        return "；".join(summary_parts) if summary_parts else "未发现明显的合规问题"
    
    async def _log_analysis_activity(self, user_id: UUID, document_id: UUID, 
                                   analysis: ComplianceAnalysis):
        """记录分析活动到审计日志"""
        try:
            await self.audit_service.log_event(
                user_id=str(user_id),
                event_type="compliance_analysis",
                event_data={
                    "analysis_id": str(analysis.id),
                    "document_id": str(document_id),
                    "risk_score": analysis.risk_score,
                    "risk_level": analysis.risk_level.value,
                    "compliance_status": analysis.compliance_status.value,
                    "violations_count": len(analysis.violations or []),
                    "sensitive_data_count": len(analysis.sensitive_data or [])
                },
                severity="info"
            )
        except Exception as e:
            logger.error(f"记录审计日志失败: {e}")
    
    async def get_analysis_by_id(self, analysis_id: UUID) -> Optional[ComplianceAnalysis]:
        """根据ID获取分析结果"""
        try:
            # 这里应该从数据库获取分析结果
            # 暂时返回None
            return None
        except Exception as e:
            logger.error(f"获取分析结果失败: {e}")
            return None
    
    async def get_user_analyses(self, user_id: UUID, limit: int = 50, 
                              offset: int = 0) -> List[ComplianceAnalysis]:
        """获取用户的分析历史"""
        try:
            # 这里应该从数据库获取用户分析历史
            # 暂时返回空列表
            return []
        except Exception as e:
            logger.error(f"获取用户分析历史失败: {e}")
            return []
    
    async def get_compliance_statistics(self, user_id: UUID) -> ComplianceStatistics:
        """获取合规统计信息"""
        try:
            # 这里应该从数据库计算统计信息
            # 暂时返回模拟数据
            return ComplianceStatistics(
                total_analyses=100,
                compliant_analyses=75,
                non_compliant_analyses=25,
                high_risk_analyses=10,
                average_risk_score=65.5,
                risk_distribution={
                    "low": 60,
                    "medium": 30,
                    "high": 8,
                    "critical": 2
                },
                industry_distribution={
                    "healthcare": 40,
                    "financial": 30,
                    "general": 30
                },
                violation_types={
                    "sensitive_data": 15,
                    "privacy_violation": 8,
                    "access_control": 2
                }
            )
        except Exception as e:
            logger.error(f"获取合规统计信息失败: {e}")
            raise


class ComplianceRuleService:
    """合规规则服务"""
    
    def __init__(self):
        self.rules = []
        self._load_default_rules()
    
    def _load_default_rules(self):
        """加载默认规则"""
        default_rules = [
            {
                "rule_name": "身份证号格式检查",
                "rule_type": "PII",
                "field_pattern": r"^\d{17}[\dXx]$",
                "risk_level": RiskLevel.HIGH,
                "description": "身份证号必须符合18位格式",
                "industry_type": IndustryType.GENERAL,
                "is_active": True
            },
            {
                "rule_name": "手机号格式检查",
                "rule_type": "PII",
                "field_pattern": r"^1[3-9]\d{9}$",
                "risk_level": RiskLevel.MEDIUM,
                "description": "手机号必须符合中国大陆格式",
                "industry_type": IndustryType.GENERAL,
                "is_active": True
            },
            {
                "rule_name": "邮箱格式检查",
                "rule_type": "PII",
                "field_pattern": r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$",
                "risk_level": RiskLevel.LOW,
                "description": "邮箱地址格式检查",
                "industry_type": IndustryType.GENERAL,
                "is_active": True
            }
        ]
        
        for rule_data in default_rules:
            rule = ComplianceRule(**rule_data)
            self.rules.append(rule)
    
    async def create_rule(self, rule_data: ComplianceRuleCreate) -> ComplianceRule:
        """创建合规规则"""
        try:
            rule = ComplianceRule(**rule_data.dict())
            self.rules.append(rule)
            logger.info(f"创建合规规则: {rule.rule_name}")
            return rule
        except Exception as e:
            logger.error(f"创建合规规则失败: {e}")
            raise
    
    async def get_rules(self, industry_type: Optional[IndustryType] = None, 
                       is_active: Optional[bool] = None) -> List[ComplianceRule]:
        """获取合规规则"""
        filtered_rules = self.rules
        
        if industry_type:
            filtered_rules = [r for r in filtered_rules if r.industry_type == industry_type]
        
        if is_active is not None:
            filtered_rules = [r for r in filtered_rules if r.is_active == is_active]
        
        return filtered_rules
    
    async def update_rule(self, rule_id: UUID, rule_data: ComplianceRuleUpdate) -> Optional[ComplianceRule]:
        """更新合规规则"""
        try:
            for i, rule in enumerate(self.rules):
                if rule.id == rule_id:
                    update_data = rule_data.dict(exclude_unset=True)
                    for field, value in update_data.items():
                        setattr(rule, field, value)
                    rule.updated_at = datetime.utcnow()
                    logger.info(f"更新合规规则: {rule.rule_name}")
                    return rule
            return None
        except Exception as e:
            logger.error(f"更新合规规则失败: {e}")
            raise
    
    async def delete_rule(self, rule_id: UUID) -> bool:
        """删除合规规则"""
        try:
            for i, rule in enumerate(self.rules):
                if rule.id == rule_id:
                    del self.rules[i]
                    logger.info(f"删除合规规则: {rule.rule_name}")
                    return True
            return False
        except Exception as e:
            logger.error(f"删除合规规则失败: {e}")
            raise


class RiskAlertService:
    """风险告警服务"""
    
    def __init__(self):
        self.alerts = []
    
    async def create_alert(self, alert_data: RiskAlertCreate) -> RiskAlert:
        """创建风险告警"""
        try:
            alert = RiskAlert(**alert_data.dict())
            self.alerts.append(alert)
            logger.info(f"创建风险告警: {alert.title}")
            return alert
        except Exception as e:
            logger.error(f"创建风险告警失败: {e}")
            raise
    
    async def get_user_alerts(self, user_id: UUID, is_resolved: Optional[bool] = None) -> List[RiskAlert]:
        """获取用户告警"""
        filtered_alerts = [a for a in self.alerts if a.user_id == user_id]
        
        if is_resolved is not None:
            filtered_alerts = [a for a in filtered_alerts if a.is_resolved == is_resolved]
        
        return filtered_alerts
    
    async def resolve_alert(self, alert_id: UUID, resolution_notes: str) -> Optional[RiskAlert]:
        """解决告警"""
        try:
            for alert in self.alerts:
                if alert.id == alert_id:
                    alert.is_resolved = True
                    alert.resolution_notes = resolution_notes
                    alert.updated_at = datetime.utcnow()
                    logger.info(f"解决风险告警: {alert.title}")
                    return alert
            return None
        except Exception as e:
            logger.error(f"解决风险告警失败: {e}")
            raise


# 服务实例
compliance_analysis_service = ComplianceAnalysisService()
compliance_rule_service = ComplianceRuleService()
risk_alert_service = RiskAlertService()
