"""
患者隐私保护服务
实现患者隐私保护相关的功能，包括数据匿名化、去标识化、隐私风险评估等
"""

import re
import json
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
import uuid

logger = logging.getLogger(__name__)

class PrivacyProtectionLevel(Enum):
    """隐私保护级别"""
    ANONYMOUS = "anonymous"  # 匿名化
    DE_IDENTIFIED = "de_identified"  # 去标识化
    PSEUDONYMIZED = "pseudonymized"  # 假名化
    ENCRYPTED = "encrypted"  # 加密
    CONTROLLED = "controlled"  # 受控访问

class PrivacyRiskLevel(Enum):
    """隐私风险级别"""
    MINIMAL = "minimal"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class PrivacyViolation:
    """隐私违规记录"""
    violation_id: str
    violation_type: str
    severity: str
    description: str
    location: str
    patient_data_involved: List[str]
    timestamp: datetime
    risk_score: float

@dataclass
class PrivacyProtectionMeasure:
    """隐私保护措施"""
    measure_id: str
    measure_type: str
    description: str
    implementation_status: str
    effectiveness_score: float
    compliance_requirements: List[str]

class PatientPrivacyProtectionService:
    """患者隐私保护服务类"""
    
    def __init__(self):
        self.privacy_patterns = self._initialize_privacy_patterns()
        self.anonymization_techniques = self._initialize_anonymization_techniques()
        self.privacy_controls = self._initialize_privacy_controls()
        self.consent_requirements = self._initialize_consent_requirements()
    
    def _initialize_privacy_patterns(self) -> Dict[str, Dict]:
        """初始化隐私模式"""
        return {
            "direct_identifiers": {
                "patterns": [
                    r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
                    r"\b[A-Z]{2}\d{6}\b",  # Medical Record Number
                    r"\bPatient\s*ID\s*:?\s*\d+\b",
                    r"\bMRN\s*:?\s*\d+\b"
                ],
                "risk_level": PrivacyRiskLevel.CRITICAL,
                "protection_required": PrivacyProtectionLevel.ANONYMOUS
            },
            "quasi_identifiers": {
                "patterns": [
                    r"\b\d{2}/\d{2}/\d{4}\b",  # Date of Birth
                    r"\bAge\s*:?\s*\d+\b",
                    r"\bGender\s*:?\s*[MF]\b",
                    r"\bZip\s*Code\s*:?\s*\d{5}\b"
                ],
                "risk_level": PrivacyRiskLevel.HIGH,
                "protection_required": PrivacyProtectionLevel.DE_IDENTIFIED
            },
            "sensitive_attributes": {
                "patterns": [
                    r"\bDiagnosis\s*:?\s*[A-Za-z\s]+\b",
                    r"\bCondition\s*:?\s*[A-Za-z\s]+\b",
                    r"\bTreatment\s*:?\s*[A-Za-z\s]+\b",
                    r"\bMedication\s*:?\s*[A-Za-z\s]+\b"
                ],
                "risk_level": PrivacyRiskLevel.MEDIUM,
                "protection_required": PrivacyProtectionLevel.PSEUDONYMIZED
            },
            "contact_information": {
                "patterns": [
                    r"\b\d{3}-\d{3}-\d{4}\b",  # Phone
                    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # Email
                    r"\bAddress\s*:?\s*[A-Za-z0-9\s,.-]+\b"
                ],
                "risk_level": PrivacyRiskLevel.HIGH,
                "protection_required": PrivacyProtectionLevel.DE_IDENTIFIED
            }
        }
    
    def _initialize_anonymization_techniques(self) -> Dict[str, Dict]:
        """初始化匿名化技术"""
        return {
            "data_masking": {
                "description": "数据掩码技术",
                "techniques": [
                    "字符替换",
                    "数字替换",
                    "部分隐藏",
                    "格式保留"
                ],
                "applicability": ["direct_identifiers", "quasi_identifiers"],
                "effectiveness": 0.8
            },
            "data_generalization": {
                "description": "数据泛化技术",
                "techniques": [
                    "年龄范围化",
                    "日期泛化",
                    "地理位置泛化",
                    "数值范围化"
                ],
                "applicability": ["quasi_identifiers"],
                "effectiveness": 0.7
            },
            "data_suppression": {
                "description": "数据抑制技术",
                "techniques": [
                    "完全删除",
                    "部分删除",
                    "条件删除",
                    "选择性删除"
                ],
                "applicability": ["sensitive_attributes"],
                "effectiveness": 0.9
            },
            "data_perturbation": {
                "description": "数据扰动技术",
                "techniques": [
                    "数值扰动",
                    "噪声添加",
                    "随机化",
                    "差分隐私"
                ],
                "applicability": ["sensitive_attributes"],
                "effectiveness": 0.6
            },
            "pseudonymization": {
                "description": "假名化技术",
                "techniques": [
                    "哈希函数",
                    "加密映射",
                    "随机替换",
                    "可逆映射"
                ],
                "applicability": ["direct_identifiers"],
                "effectiveness": 0.8
            }
        }
    
    def _initialize_privacy_controls(self) -> Dict[str, List[str]]:
        """初始化隐私控制措施"""
        return {
            "access_controls": [
                "基于角色的访问控制",
                "最小权限原则",
                "多因素身份验证",
                "定期权限审查",
                "访问日志记录"
            ],
            "data_encryption": [
                "传输加密(TLS/SSL)",
                "存储加密(AES-256)",
                "端到端加密",
                "密钥管理",
                "加密密钥轮换"
            ],
            "audit_logging": [
                "访问日志记录",
                "操作日志记录",
                "异常行为监控",
                "日志完整性保护",
                "定期日志审查"
            ],
            "consent_management": [
                "明确同意声明",
                "同意记录保存",
                "同意撤销机制",
                "同意状态跟踪",
                "同意期限管理"
            ],
            "data_retention": [
                "数据保留期限",
                "自动数据删除",
                "数据归档",
                "数据销毁证明",
                "保留期限监控"
            ]
        }
    
    def _initialize_consent_requirements(self) -> Dict[str, Dict]:
        """初始化同意要求"""
        return {
            "treatment_consent": {
                "description": "治疗同意",
                "required_for": ["medical_condition", "treatment", "medication"],
                "validity_period": 365,  # 天
                "revocable": True
            },
            "research_consent": {
                "description": "研究同意",
                "required_for": ["research_data", "clinical_trial"],
                "validity_period": 1095,  # 天
                "revocable": True
            },
            "data_sharing_consent": {
                "description": "数据共享同意",
                "required_for": ["data_sharing", "third_party_access"],
                "validity_period": 730,  # 天
                "revocable": True
            },
            "marketing_consent": {
                "description": "营销同意",
                "required_for": ["marketing", "communication"],
                "validity_period": 365,  # 天
                "revocable": True
            }
        }
    
    def assess_privacy_risk(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """评估隐私风险"""
        try:
            logger.info("开始隐私风险评估")
            
            # 检测隐私敏感数据
            sensitive_data = self._detect_sensitive_data(document_content)
            
            # 评估隐私风险
            risk_assessment = self._evaluate_privacy_risk(sensitive_data)
            
            # 检查隐私保护措施
            protection_assessment = self._assess_privacy_protection(document_content)
            
            # 检查同意管理
            consent_assessment = self._assess_consent_management(document_content)
            
            # 计算总体隐私风险评分
            overall_risk_score = self._calculate_overall_risk_score(
                risk_assessment, protection_assessment, consent_assessment
            )
            
            # 生成隐私风险评估报告
            privacy_report = {
                "assessment_id": f"privacy_assessment_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "assessment_time": datetime.now(),
                "overall_risk_score": overall_risk_score,
                "risk_level": self._determine_risk_level(overall_risk_score),
                "sensitive_data_found": sensitive_data,
                "risk_assessment": risk_assessment,
                "protection_assessment": protection_assessment,
                "consent_assessment": consent_assessment,
                "privacy_violations": self._identify_privacy_violations(sensitive_data, protection_assessment),
                "recommendations": self._generate_privacy_recommendations(risk_assessment, protection_assessment, consent_assessment),
                "compliance_status": "compliant" if overall_risk_score <= 30 else "non_compliant"
            }
            
            logger.info(f"隐私风险评估完成，风险评分: {overall_risk_score}")
            return privacy_report
            
        except Exception as e:
            logger.error(f"隐私风险评估失败: {str(e)}")
            raise
    
    def _detect_sensitive_data(self, content: str) -> List[Dict[str, Any]]:
        """检测敏感数据"""
        detected_data = []
        
        for data_type, config in self.privacy_patterns.items():
            for pattern in config["patterns"]:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    detected_data.append({
                        "type": data_type,
                        "content": match.group(),
                        "position": match.span(),
                        "risk_level": config["risk_level"].value,
                        "protection_required": config["protection_required"].value,
                        "context": content[max(0, match.start()-50):match.end()+50]
                    })
        
        return detected_data
    
    def _evaluate_privacy_risk(self, sensitive_data: List[Dict]) -> Dict[str, Any]:
        """评估隐私风险"""
        risk_factors = {
            "direct_identifiers": len([d for d in sensitive_data if d["type"] == "direct_identifiers"]),
            "quasi_identifiers": len([d for d in sensitive_data if d["type"] == "quasi_identifiers"]),
            "sensitive_attributes": len([d for d in sensitive_data if d["type"] == "sensitive_attributes"]),
            "contact_information": len([d for d in sensitive_data if d["type"] == "contact_information"])
        }
        
        # 计算风险评分
        risk_score = 0
        risk_score += risk_factors["direct_identifiers"] * 10  # 直接标识符风险最高
        risk_score += risk_factors["quasi_identifiers"] * 7   # 准标识符风险较高
        risk_score += risk_factors["sensitive_attributes"] * 5  # 敏感属性风险中等
        risk_score += risk_factors["contact_information"] * 6  # 联系信息风险较高
        
        # 计算风险级别
        if risk_score >= 50:
            risk_level = PrivacyRiskLevel.CRITICAL
        elif risk_score >= 30:
            risk_level = PrivacyRiskLevel.HIGH
        elif risk_score >= 15:
            risk_level = PrivacyRiskLevel.MEDIUM
        elif risk_score >= 5:
            risk_level = PrivacyRiskLevel.LOW
        else:
            risk_level = PrivacyRiskLevel.MINIMAL
        
        return {
            "risk_score": risk_score,
            "risk_level": risk_level.value,
            "risk_factors": risk_factors,
            "total_sensitive_data": len(sensitive_data),
            "high_risk_data": len([d for d in sensitive_data if d["risk_level"] in ["critical", "high"]])
        }
    
    def _assess_privacy_protection(self, content: str) -> Dict[str, Any]:
        """评估隐私保护措施"""
        protection_scores = {}
        
        for control_type, controls in self.privacy_controls.items():
            found_controls = []
            content_lower = content.lower()
            
            for control in controls:
                if control.lower() in content_lower:
                    found_controls.append(control)
            
            # 计算保护措施评分
            score = (len(found_controls) / len(controls)) * 100 if controls else 0
            protection_scores[control_type] = {
                "score": max(0.0, min(100.0, score)),
                "controls_found": found_controls,
                "controls_total": len(controls),
                "status": "adequate" if score >= 60 else "inadequate"
            }
        
        return protection_scores
    
    def _assess_consent_management(self, content: str) -> Dict[str, Any]:
        """评估同意管理"""
        consent_indicators = [
            "consent", "agreement", "authorization", "permission",
            "patient consent", "informed consent", "privacy notice",
            "data sharing consent", "research consent"
        ]
        
        content_lower = content.lower()
        found_consent_indicators = [indicator for indicator in consent_indicators if indicator in content_lower]
        
        consent_score = (len(found_consent_indicators) / len(consent_indicators)) * 100
        
        return {
            "consent_score": consent_score,
            "consent_indicators_found": found_consent_indicators,
            "consent_status": "adequate" if consent_score >= 50 else "inadequate",
            "consent_requirements": list(self.consent_requirements.keys())
        }
    
    def _calculate_overall_risk_score(self, risk_assessment: Dict, protection_assessment: Dict, consent_assessment: Dict) -> float:
        """计算总体风险评分"""
        # 基础风险评分
        base_risk = risk_assessment["risk_score"]
        
        # 保护措施调整
        protection_scores = [assessment["score"] for assessment in protection_assessment.values()]
        avg_protection_score = sum(protection_scores) / len(protection_scores) if protection_scores else 0
        
        # 同意管理调整
        consent_score = consent_assessment["consent_score"]
        
        # 计算调整后的风险评分
        protection_adjustment = (100 - avg_protection_score) * 0.3
        consent_adjustment = (100 - consent_score) * 0.2
        
        overall_risk = base_risk + protection_adjustment + consent_adjustment
        
        return max(0.0, min(100.0, overall_risk))
    
    def _determine_risk_level(self, risk_score: float) -> str:
        """确定风险级别"""
        if risk_score >= 70:
            return PrivacyRiskLevel.CRITICAL.value
        elif risk_score >= 50:
            return PrivacyRiskLevel.HIGH.value
        elif risk_score >= 30:
            return PrivacyRiskLevel.MEDIUM.value
        elif risk_score >= 10:
            return PrivacyRiskLevel.LOW.value
        else:
            return PrivacyRiskLevel.MINIMAL.value
    
    def _identify_privacy_violations(self, sensitive_data: List[Dict], protection_assessment: Dict) -> List[PrivacyViolation]:
        """识别隐私违规"""
        violations = []
        
        # 检查高风险数据是否得到适当保护
        for data in sensitive_data:
            if data["risk_level"] in ["critical", "high"]:
                required_protection = data["protection_required"]
                
                # 检查是否有相应的保护措施
                if required_protection == "anonymous" and not self._check_anonymization_protection():
                    violations.append(PrivacyViolation(
                        violation_id=f"privacy_violation_{uuid.uuid4().hex[:8]}",
                        violation_type="insufficient_anonymization",
                        severity="high",
                        description=f"高风险数据 {data['content']} 缺乏适当的匿名化保护",
                        location=f"位置 {data['position']}",
                        patient_data_involved=[data["content"]],
                        timestamp=datetime.now(),
                        risk_score=8.0
                    ))
        
        # 检查保护措施不足
        for control_type, assessment in protection_assessment.items():
            if assessment["status"] == "inadequate":
                violations.append(PrivacyViolation(
                    violation_id=f"privacy_violation_{uuid.uuid4().hex[:8]}",
                    violation_type=f"inadequate_{control_type}",
                    severity="medium",
                    description=f"{control_type} 保护措施不足",
                    location="文档整体",
                    patient_data_involved=[],
                    timestamp=datetime.now(),
                    risk_score=5.0
                ))
        
        return violations
    
    def _check_anonymization_protection(self) -> bool:
        """检查匿名化保护措施"""
        # 这里应该检查实际的匿名化措施
        # 简化实现，返回False表示需要改进
        return False
    
    def _generate_privacy_recommendations(self, risk_assessment: Dict, protection_assessment: Dict, consent_assessment: Dict) -> List[str]:
        """生成隐私保护建议"""
        recommendations = []
        
        # 基于风险评估生成建议
        if risk_assessment["risk_level"] in ["critical", "high"]:
            recommendations.append("立即实施数据匿名化措施")
            recommendations.append("加强数据访问控制")
            recommendations.append("实施数据加密存储")
        
        # 基于保护评估生成建议
        for control_type, assessment in protection_assessment.items():
            if assessment["status"] == "inadequate":
                if control_type == "access_controls":
                    recommendations.append("实施基于角色的访问控制系统")
                elif control_type == "data_encryption":
                    recommendations.append("实施数据加密措施")
                elif control_type == "audit_logging":
                    recommendations.append("建立完整的审计日志系统")
                elif control_type == "consent_management":
                    recommendations.append("建立患者同意管理系统")
                elif control_type == "data_retention":
                    recommendations.append("建立数据保留和销毁机制")
        
        # 基于同意评估生成建议
        if consent_assessment["consent_status"] == "inadequate":
            recommendations.append("建立明确的患者同意机制")
            recommendations.append("实施同意状态跟踪系统")
            recommendations.append("建立同意撤销机制")
        
        return list(set(recommendations))  # 去重
    
    def anonymize_patient_data(self, content: str, anonymization_level: str = "de_identified") -> Dict[str, Any]:
        """匿名化患者数据"""
        try:
            logger.info(f"开始数据匿名化，级别: {anonymization_level}")
            
            anonymized_content = content
            anonymization_log = []
            
            # 根据匿名化级别选择技术
            if anonymization_level == "anonymous":
                anonymized_content, log = self._apply_anonymization(content, "data_suppression")
                anonymization_log.extend(log)
            elif anonymization_level == "de_identified":
                anonymized_content, log = self._apply_anonymization(content, "data_masking")
                anonymization_log.extend(log)
            elif anonymization_level == "pseudonymized":
                anonymized_content, log = self._apply_anonymization(content, "pseudonymization")
                anonymization_log.extend(log)
            
            # 生成匿名化报告
            anonymization_report = {
                "anonymization_id": f"anon_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "original_content_length": len(content),
                "anonymized_content_length": len(anonymized_content),
                "anonymization_level": anonymization_level,
                "anonymization_log": anonymization_log,
                "anonymized_content": anonymized_content,
                "privacy_improvement": self._calculate_privacy_improvement(content, anonymized_content)
            }
            
            logger.info("数据匿名化完成")
            return anonymization_report
            
        except Exception as e:
            logger.error(f"数据匿名化失败: {str(e)}")
            raise
    
    def _apply_anonymization(self, content: str, technique: str) -> Tuple[str, List[Dict]]:
        """应用匿名化技术"""
        anonymized_content = content
        log = []
        
        if technique == "data_suppression":
            # 数据抑制：删除敏感数据
            for data_type, config in self.privacy_patterns.items():
                for pattern in config["patterns"]:
                    matches = list(re.finditer(pattern, content, re.IGNORECASE))
                    for match in reversed(matches):  # 从后往前替换
                        anonymized_content = anonymized_content[:match.start()] + "[REDACTED]" + anonymized_content[match.end():]
                        log.append({
                            "technique": "data_suppression",
                            "data_type": data_type,
                            "original": match.group(),
                            "replacement": "[REDACTED]",
                            "position": match.span()
                        })
        
        elif technique == "data_masking":
            # 数据掩码：部分隐藏敏感数据
            for data_type, config in self.privacy_patterns.items():
                for pattern in config["patterns"]:
                    matches = list(re.finditer(pattern, content, re.IGNORECASE))
                    for match in reversed(matches):
                        original = match.group()
                        masked = self._mask_data(original)
                        anonymized_content = anonymized_content[:match.start()] + masked + anonymized_content[match.end():]
                        log.append({
                            "technique": "data_masking",
                            "data_type": data_type,
                            "original": original,
                            "replacement": masked,
                            "position": match.span()
                        })
        
        elif technique == "pseudonymization":
            # 假名化：用假名替换敏感数据
            for data_type, config in self.privacy_patterns.items():
                for pattern in config["patterns"]:
                    matches = list(re.finditer(pattern, content, re.IGNORECASE))
                    for match in reversed(matches):
                        original = match.group()
                        pseudonym = self._generate_pseudonym(original)
                        anonymized_content = anonymized_content[:match.start()] + pseudonym + anonymized_content[match.end():]
                        log.append({
                            "technique": "pseudonymization",
                            "data_type": data_type,
                            "original": original,
                            "replacement": pseudonym,
                            "position": match.span()
                        })
        
        return anonymized_content, log
    
    def _mask_data(self, data: str) -> str:
        """掩码数据"""
        if len(data) <= 2:
            return "*" * len(data)
        elif len(data) <= 4:
            return data[0] + "*" * (len(data) - 2) + data[-1]
        else:
            return data[:2] + "*" * (len(data) - 4) + data[-2:]
    
    def _generate_pseudonym(self, data: str) -> str:
        """生成假名"""
        # 使用哈希函数生成假名
        hash_object = hashlib.md5(data.encode())
        pseudonym = hash_object.hexdigest()[:8]
        return f"PSEUDO_{pseudonym}"
    
    def _calculate_privacy_improvement(self, original_content: str, anonymized_content: str) -> Dict[str, Any]:
        """计算隐私改进程度"""
        # 检测原始内容中的敏感数据
        original_sensitive = self._detect_sensitive_data(original_content)
        
        # 检测匿名化后的敏感数据
        anonymized_sensitive = self._detect_sensitive_data(anonymized_content)
        
        # 计算改进程度
        original_count = len(original_sensitive)
        anonymized_count = len(anonymized_sensitive)
        
        if original_count == 0:
            improvement_percentage = 0
        else:
            improvement_percentage = ((original_count - anonymized_count) / original_count) * 100
        
        return {
            "original_sensitive_count": original_count,
            "anonymized_sensitive_count": anonymized_count,
            "improvement_percentage": improvement_percentage,
            "privacy_level_improvement": "significant" if improvement_percentage >= 80 else "moderate" if improvement_percentage >= 50 else "minimal"
        }
    
    def generate_privacy_protection_report(self, assessment_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成隐私保护报告"""
        return {
            "report_type": "Patient Privacy Protection Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "risk_level": assessment_result["risk_level"],
                "risk_score": assessment_result["overall_risk_score"],
                "compliance_status": assessment_result["compliance_status"],
                "sensitive_data_count": len(assessment_result["sensitive_data_found"]),
                "violation_count": len(assessment_result["privacy_violations"])
            },
            "detailed_assessment": assessment_result,
            "recommendations": assessment_result["recommendations"],
            "action_plan": [
                "立即处理高风险隐私问题",
                "实施建议的隐私保护措施",
                "建立持续隐私监控机制",
                "定期进行隐私风险评估",
                "培训相关人员隐私保护知识"
            ],
            "compliance_timeline": {
                "immediate_actions": "1-3天",
                "short_term_improvements": "1-4周",
                "long_term_goals": "2-6个月"
            }
        }
