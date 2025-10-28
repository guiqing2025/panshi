"""
医疗行业合规服务
实现医疗行业特定的合规检查功能，包括HIPAA合规、患者隐私保护、医疗数据分类等
"""

import re
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
from sqlalchemy.orm import Session

from app.models.compliance import ComplianceAnalysis, ComplianceRule, SensitiveDataDetection
from app.services.compliance_service import ComplianceService

logger = logging.getLogger(__name__)

class HIPAAComplianceLevel(Enum):
    """HIPAA合规级别"""
    COMPLIANT = "compliant"
    MINOR_VIOLATION = "minor_violation"
    MAJOR_VIOLATION = "major_violation"
    CRITICAL_VIOLATION = "critical_violation"

class PatientDataCategory(Enum):
    """患者数据分类"""
    PHI = "phi"  # Protected Health Information
    DE_IDENTIFIED = "de_identified"  # 去标识化数据
    ANONYMOUS = "anonymous"  # 匿名数据
    PUBLIC = "public"  # 公开数据

@dataclass
class HIPAAViolation:
    """HIPAA违规记录"""
    violation_id: str
    rule_id: str
    rule_name: str
    severity: str
    description: str
    location: str
    patient_id: Optional[str] = None
    data_type: Optional[str] = None
    timestamp: datetime = None

@dataclass
class PatientDataRecord:
    """患者数据记录"""
    record_id: str
    patient_id: str
    data_type: str
    content: str
    category: PatientDataCategory
    sensitivity_level: int
    access_controls: List[str]
    retention_period: int  # 保留期限（天）
    created_at: datetime

class HealthcareComplianceService:
    """医疗合规服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.compliance_service = ComplianceService(db)
        self.hipaa_rules = self._initialize_hipaa_rules()
        self.patient_data_patterns = self._initialize_patient_data_patterns()
        self.privacy_controls = self._initialize_privacy_controls()
    
    def _initialize_hipaa_rules(self) -> Dict[str, Dict]:
        """初始化HIPAA规则"""
        return {
            "hipaa_001": {
                "name": "患者信息访问控制",
                "description": "确保只有授权人员才能访问患者信息",
                "requirements": [
                    "实施访问控制机制",
                    "记录所有访问日志",
                    "定期审查访问权限"
                ],
                "severity": "critical"
            },
            "hipaa_002": {
                "name": "患者信息传输安全",
                "description": "确保患者信息在传输过程中的安全",
                "requirements": [
                    "使用加密传输",
                    "验证传输完整性",
                    "记录传输日志"
                ],
                "severity": "critical"
            },
            "hipaa_003": {
                "name": "患者信息存储安全",
                "description": "确保患者信息在存储过程中的安全",
                "requirements": [
                    "数据加密存储",
                    "访问权限控制",
                    "定期安全审计"
                ],
                "severity": "critical"
            },
            "hipaa_004": {
                "name": "患者同意管理",
                "description": "确保获得患者明确同意",
                "requirements": [
                    "明确的同意声明",
                    "同意记录保存",
                    "同意撤销机制"
                ],
                "severity": "high"
            },
            "hipaa_005": {
                "name": "数据最小化原则",
                "description": "只收集和使用必要的数据",
                "requirements": [
                    "数据收集最小化",
                    "数据使用限制",
                    "定期数据清理"
                ],
                "severity": "medium"
            }
        }
    
    def _initialize_patient_data_patterns(self) -> Dict[str, Dict]:
        """初始化患者数据模式"""
        return {
            "patient_id": {
                "patterns": [
                    r"\b\d{3}-\d{2}-\d{4}\b",  # SSN格式
                    r"\b[A-Z]{2}\d{6}\b",  # 医疗记录号
                    r"\bMRN\s*:?\s*\d+\b"  # 医疗记录号
                ],
                "category": PatientDataCategory.PHI,
                "sensitivity": 5
            },
            "patient_name": {
                "patterns": [
                    r"\b[A-Z][a-z]+\s+[A-Z][a-z]+\b",  # 姓名
                    r"\bPatient\s*:?\s*[A-Z][a-z]+\s+[A-Z][a-z]+\b"
                ],
                "category": PatientDataCategory.PHI,
                "sensitivity": 4
            },
            "medical_record": {
                "patterns": [
                    r"\bDiagnosis\s*:?\s*[A-Za-z\s]+\b",
                    r"\bTreatment\s*:?\s*[A-Za-z\s]+\b",
                    r"\bMedication\s*:?\s*[A-Za-z\s]+\b"
                ],
                "category": PatientDataCategory.PHI,
                "sensitivity": 5
            },
            "contact_info": {
                "patterns": [
                    r"\b\d{3}-\d{3}-\d{4}\b",  # 电话号码
                    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"  # 邮箱
                ],
                "category": PatientDataCategory.PHI,
                "sensitivity": 3
            },
            "insurance_info": {
                "patterns": [
                    r"\bInsurance\s*:?\s*[A-Za-z\s]+\b",
                    r"\bPolicy\s*#\s*\d+\b"
                ],
                "category": PatientDataCategory.PHI,
                "sensitivity": 4
            }
        }
    
    def _initialize_privacy_controls(self) -> Dict[str, List[str]]:
        """初始化隐私控制措施"""
        return {
            "access_control": [
                "基于角色的访问控制",
                "多因素身份验证",
                "定期权限审查",
                "最小权限原则"
            ],
            "data_encryption": [
                "传输加密(TLS/SSL)",
                "存储加密(AES-256)",
                "密钥管理",
                "加密密钥轮换"
            ],
            "audit_logging": [
                "访问日志记录",
                "操作日志记录",
                "异常行为监控",
                "日志完整性保护"
            ],
            "data_anonymization": [
                "数据去标识化",
                "数据匿名化",
                "差分隐私",
                "数据合成"
            ]
        }
    
    def analyze_hipaa_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """分析HIPAA合规性"""
        try:
            logger.info("开始HIPAA合规分析")
            
            # 检测患者数据
            patient_data = self._detect_patient_data(document_content)
            
            # 检查HIPAA规则合规性
            hipaa_violations = self._check_hipaa_rules(document_content, patient_data)
            
            # 评估隐私保护措施
            privacy_assessment = self._assess_privacy_protection(document_content, patient_data)
            
            # 计算合规评分
            compliance_score = self._calculate_hipaa_compliance_score(hipaa_violations, privacy_assessment)
            
            # 生成合规报告
            compliance_report = {
                "analysis_id": f"hipaa_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "analysis_time": datetime.now(),
                "compliance_level": self._determine_compliance_level(compliance_score),
                "compliance_score": compliance_score,
                "hipaa_violations": [violation.__dict__ for violation in hipaa_violations],
                "patient_data_found": patient_data,
                "privacy_assessment": privacy_assessment,
                "recommendations": self._generate_hipaa_recommendations(hipaa_violations, privacy_assessment),
                "risk_level": self._assess_hipaa_risk_level(hipaa_violations),
                "compliance_status": "compliant" if compliance_score >= 80 else "non_compliant"
            }
            
            logger.info(f"HIPAA合规分析完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"HIPAA合规分析失败: {str(e)}")
            raise
    
    def _detect_patient_data(self, content: str) -> List[Dict[str, Any]]:
        """检测患者数据"""
        detected_data = []
        
        for data_type, config in self.patient_data_patterns.items():
            for pattern in config["patterns"]:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    detected_data.append({
                        "type": data_type,
                        "content": match.group(),
                        "position": match.span(),
                        "category": config["category"].value,
                        "sensitivity_level": config["sensitivity"],
                        "context": content[max(0, match.start()-50):match.end()+50]
                    })
        
        return detected_data
    
    def _check_hipaa_rules(self, content: str, patient_data: List[Dict]) -> List[HIPAAViolation]:
        """检查HIPAA规则合规性"""
        violations = []
        
        # 检查访问控制
        if not self._check_access_controls(content):
            violations.append(HIPAAViolation(
                violation_id=f"hipaa_access_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                rule_id="hipaa_001",
                rule_name="患者信息访问控制",
                severity="critical",
                description="未发现适当的访问控制措施",
                location="文档整体"
            ))
        
        # 检查传输安全
        if not self._check_transmission_security(content):
            violations.append(HIPAAViolation(
                violation_id=f"hipaa_transmission_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                rule_id="hipaa_002",
                rule_name="患者信息传输安全",
                severity="critical",
                description="未发现传输安全措施",
                location="文档整体"
            ))
        
        # 检查存储安全
        if not self._check_storage_security(content):
            violations.append(HIPAAViolation(
                violation_id=f"hipaa_storage_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                rule_id="hipaa_003",
                rule_name="患者信息存储安全",
                severity="critical",
                description="未发现存储安全措施",
                location="文档整体"
            ))
        
        # 检查患者同意
        if patient_data and not self._check_patient_consent(content):
            violations.append(HIPAAViolation(
                violation_id=f"hipaa_consent_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                rule_id="hipaa_004",
                rule_name="患者同意管理",
                severity="high",
                description="未发现患者同意声明",
                location="文档整体"
            ))
        
        # 检查数据最小化
        if patient_data and not self._check_data_minimization(content, patient_data):
            violations.append(HIPAAViolation(
                violation_id=f"hipaa_minimization_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                rule_id="hipaa_005",
                rule_name="数据最小化原则",
                severity="medium",
                description="可能存在数据过度收集",
                location="文档整体"
            ))
        
        return violations
    
    def _check_access_controls(self, content: str) -> bool:
        """检查访问控制措施"""
        access_control_indicators = [
            "access control", "authentication", "authorization",
            "user management", "role-based", "permissions",
            "login", "password", "multi-factor"
        ]
        
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in access_control_indicators)
    
    def _check_transmission_security(self, content: str) -> bool:
        """检查传输安全措施"""
        transmission_security_indicators = [
            "encryption", "ssl", "tls", "https", "secure transmission",
            "data protection", "privacy", "confidentiality"
        ]
        
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in transmission_security_indicators)
    
    def _check_storage_security(self, content: str) -> bool:
        """检查存储安全措施"""
        storage_security_indicators = [
            "data encryption", "secure storage", "backup", "recovery",
            "data protection", "privacy", "confidentiality"
        ]
        
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in storage_security_indicators)
    
    def _check_patient_consent(self, content: str) -> bool:
        """检查患者同意"""
        consent_indicators = [
            "consent", "agreement", "authorization", "permission",
            "patient consent", "informed consent", "privacy notice"
        ]
        
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in consent_indicators)
    
    def _check_data_minimization(self, content: str, patient_data: List[Dict]) -> bool:
        """检查数据最小化原则"""
        # 检查是否只收集必要的数据
        sensitive_data_count = len([data for data in patient_data if data["sensitivity_level"] >= 4])
        total_data_count = len(patient_data)
        
        # 如果敏感数据比例过高，可能违反最小化原则
        return sensitive_data_count / max(total_data_count, 1) <= 0.8
    
    def _assess_privacy_protection(self, content: str, patient_data: List[Dict]) -> Dict[str, Any]:
        """评估隐私保护措施"""
        privacy_score = 0
        max_score = 100
        
        # 检查访问控制措施
        if self._check_access_controls(content):
            privacy_score += 25
        
        # 检查传输安全措施
        if self._check_transmission_security(content):
            privacy_score += 25
        
        # 检查存储安全措施
        if self._check_storage_security(content):
            privacy_score += 25
        
        # 检查患者同意
        if self._check_patient_consent(content):
            privacy_score += 25
        
        # 检查数据匿名化
        anonymization_score = self._check_data_anonymization(content, patient_data)
        privacy_score += anonymization_score
        
        return {
            "privacy_score": min(privacy_score, max_score),
            "access_control": self._check_access_controls(content),
            "transmission_security": self._check_transmission_security(content),
            "storage_security": self._check_storage_security(content),
            "patient_consent": self._check_patient_consent(content),
            "data_anonymization": anonymization_score,
            "recommendations": self._generate_privacy_recommendations(privacy_score)
        }
    
    def _check_data_anonymization(self, content: str, patient_data: List[Dict]) -> int:
        """检查数据匿名化措施"""
        anonymization_indicators = [
            "anonymization", "de-identification", "pseudonymization",
            "data masking", "privacy protection", "data protection"
        ]
        
        content_lower = content.lower()
        anonymization_found = any(indicator in content_lower for indicator in anonymization_indicators)
        
        # 如果发现匿名化措施，给予额外分数
        if anonymization_found:
            return 10
        else:
            return 0
    
    def _calculate_hipaa_compliance_score(self, violations: List[HIPAAViolation], privacy_assessment: Dict) -> float:
        """计算HIPAA合规评分"""
        base_score = 100.0
        
        # 根据违规严重程度扣分
        for violation in violations:
            if violation.severity == "critical":
                base_score -= 30
            elif violation.severity == "high":
                base_score -= 20
            elif violation.severity == "medium":
                base_score -= 10
            elif violation.severity == "low":
                base_score -= 5
        
        # 根据隐私保护评分调整
        privacy_score = privacy_assessment.get("privacy_score", 0)
        base_score = (base_score + privacy_score) / 2
        
        return max(0.0, min(100.0, base_score))
    
    def _determine_compliance_level(self, score: float) -> str:
        """确定合规级别"""
        if score >= 90:
            return HIPAAComplianceLevel.COMPLIANT.value
        elif score >= 70:
            return HIPAAComplianceLevel.MINOR_VIOLATION.value
        elif score >= 50:
            return HIPAAComplianceLevel.MAJOR_VIOLATION.value
        else:
            return HIPAAComplianceLevel.CRITICAL_VIOLATION.value
    
    def _assess_hipaa_risk_level(self, violations: List[HIPAAViolation]) -> str:
        """评估HIPAA风险级别"""
        critical_violations = len([v for v in violations if v.severity == "critical"])
        high_violations = len([v for v in violations if v.severity == "high"])
        
        if critical_violations > 0:
            return "high"
        elif high_violations > 2:
            return "medium"
        elif high_violations > 0:
            return "low"
        else:
            return "minimal"
    
    def _generate_hipaa_recommendations(self, violations: List[HIPAAViolation], privacy_assessment: Dict) -> List[str]:
        """生成HIPAA合规建议"""
        recommendations = []
        
        # 基于违规生成建议
        violation_types = set([v.rule_id for v in violations])
        
        if "hipaa_001" in violation_types:
            recommendations.append("实施基于角色的访问控制系统")
            recommendations.append("建立用户身份验证和授权机制")
        
        if "hipaa_002" in violation_types:
            recommendations.append("使用加密传输协议(HTTPS/TLS)")
            recommendations.append("实施数据传输完整性检查")
        
        if "hipaa_003" in violation_types:
            recommendations.append("实施数据加密存储")
            recommendations.append("建立数据备份和恢复机制")
        
        if "hipaa_004" in violation_types:
            recommendations.append("建立患者同意管理流程")
            recommendations.append("实施患者权利通知机制")
        
        if "hipaa_005" in violation_types:
            recommendations.append("实施数据收集最小化原则")
            recommendations.append("建立数据使用限制机制")
        
        # 基于隐私评估生成建议
        if not privacy_assessment.get("access_control"):
            recommendations.append("加强访问控制措施")
        
        if not privacy_assessment.get("transmission_security"):
            recommendations.append("加强传输安全措施")
        
        if not privacy_assessment.get("storage_security"):
            recommendations.append("加强存储安全措施")
        
        if not privacy_assessment.get("patient_consent"):
            recommendations.append("建立患者同意管理机制")
        
        return list(set(recommendations))  # 去重
    
    def _generate_privacy_recommendations(self, privacy_score: int) -> List[str]:
        """生成隐私保护建议"""
        recommendations = []
        
        if privacy_score < 50:
            recommendations.append("全面加强隐私保护措施")
            recommendations.append("实施全面的数据保护策略")
        elif privacy_score < 75:
            recommendations.append("改进现有隐私保护措施")
            recommendations.append("加强数据安全监控")
        else:
            recommendations.append("保持现有隐私保护水平")
            recommendations.append("定期审查隐私保护措施")
        
        return recommendations
    
    def classify_medical_data(self, content: str) -> List[PatientDataRecord]:
        """分类医疗数据"""
        classified_data = []
        
        # 检测患者数据
        patient_data = self._detect_patient_data(content)
        
        for data in patient_data:
            # 确定数据分类
            category = PatientDataCategory(data["category"])
            
            # 确定敏感级别
            sensitivity_level = data["sensitivity_level"]
            
            # 确定访问控制
            access_controls = self._determine_access_controls(category, sensitivity_level)
            
            # 确定保留期限
            retention_period = self._determine_retention_period(category, sensitivity_level)
            
            # 创建患者数据记录
            record = PatientDataRecord(
                record_id=f"patient_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(classified_data)}",
                patient_id="unknown",  # 需要进一步处理
                data_type=data["type"],
                content=data["content"],
                category=category,
                sensitivity_level=sensitivity_level,
                access_controls=access_controls,
                retention_period=retention_period,
                created_at=datetime.now()
            )
            
            classified_data.append(record)
        
        return classified_data
    
    def _determine_access_controls(self, category: PatientDataCategory, sensitivity_level: int) -> List[str]:
        """确定访问控制措施"""
        controls = []
        
        if category == PatientDataCategory.PHI:
            controls.extend(["基于角色的访问控制", "多因素身份验证", "访问日志记录"])
        
        if sensitivity_level >= 4:
            controls.extend(["数据加密", "访问审批", "定期权限审查"])
        
        if sensitivity_level >= 5:
            controls.extend(["高级加密", "访问监控", "异常检测"])
        
        return controls
    
    def _determine_retention_period(self, category: PatientDataCategory, sensitivity_level: int) -> int:
        """确定数据保留期限"""
        if category == PatientDataCategory.PHI:
            return 2555  # 7年
        elif category == PatientDataCategory.DE_IDENTIFIED:
            return 1095  # 3年
        elif category == PatientDataCategory.ANONYMOUS:
            return 365  # 1年
        else:
            return 90  # 3个月
    
    def generate_hipaa_report(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成HIPAA合规报告"""
        return {
            "report_type": "HIPAA Compliance Report",
            "generated_at": datetime.now(),
            "analysis_summary": {
                "compliance_level": analysis_result["compliance_level"],
                "compliance_score": analysis_result["compliance_score"],
                "risk_level": analysis_result["risk_level"],
                "violation_count": len(analysis_result["hipaa_violations"])
            },
            "detailed_analysis": analysis_result,
            "recommendations": analysis_result["recommendations"],
            "next_steps": [
                "实施建议的改进措施",
                "定期进行合规性审查",
                "建立持续监控机制",
                "培训相关人员"
            ]
        }
