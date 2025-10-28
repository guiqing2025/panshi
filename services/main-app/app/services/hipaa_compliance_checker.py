"""
HIPAA合规检查器
专门用于HIPAA合规性检查的模块
"""

import re
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)

class HIPAAViolationType(Enum):
    """HIPAA违规类型"""
    ACCESS_CONTROL = "access_control"
    TRANSMISSION_SECURITY = "transmission_security"
    STORAGE_SECURITY = "storage_security"
    PATIENT_CONSENT = "patient_consent"
    DATA_MINIMIZATION = "data_minimization"
    AUDIT_CONTROLS = "audit_controls"
    WORKFORCE_TRAINING = "workforce_training"
    BUSINESS_ASSOCIATE_AGREEMENTS = "business_associate_agreements"

class HIPAASeverity(Enum):
    """HIPAA违规严重程度"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class HIPAARequirement:
    """HIPAA要求"""
    requirement_id: str
    title: str
    description: str
    category: str
    severity: HIPAASeverity
    requirements: List[str]
    indicators: List[str]
    violations: List[str]

class HIPAAComplianceChecker:
    """HIPAA合规检查器"""
    
    def __init__(self):
        self.hipaa_requirements = self._initialize_hipaa_requirements()
        self.phi_patterns = self._initialize_phi_patterns()
        self.security_indicators = self._initialize_security_indicators()
    
    def _initialize_hipaa_requirements(self) -> Dict[str, HIPAARequirement]:
        """初始化HIPAA要求"""
        return {
            "164.308": HIPAARequirement(
                requirement_id="164.308",
                title="管理保障措施",
                description="实施适当的管理保障措施以保护电子健康信息",
                category="Administrative Safeguards",
                severity=HIPAASeverity.CRITICAL,
                requirements=[
                    "指定安全官员",
                    "实施安全意识和培训计划",
                    "建立访问管理程序",
                    "建立信息访问管理程序",
                    "建立安全事件程序"
                ],
                indicators=[
                    "security officer", "security awareness", "training program",
                    "access management", "information access", "security incident"
                ],
                violations=[
                    "未指定安全官员",
                    "缺乏安全意识培训",
                    "访问管理程序不完善",
                    "信息访问控制不足",
                    "安全事件响应程序缺失"
                ]
            ),
            "164.310": HIPAARequirement(
                requirement_id="164.310",
                title="物理保障措施",
                description="实施适当的物理保障措施以保护电子健康信息",
                category="Physical Safeguards",
                severity=HIPAASeverity.CRITICAL,
                requirements=[
                    "实施设施访问控制",
                    "建立工作站使用限制",
                    "建立工作站安全措施",
                    "建立设备和媒体控制"
                ],
                indicators=[
                    "facility access", "workstation use", "workstation security",
                    "device control", "media control", "physical security"
                ],
                violations=[
                    "设施访问控制不足",
                    "工作站使用限制不明确",
                    "工作站安全措施缺失",
                    "设备和媒体控制不完善"
                ]
            ),
            "164.312": HIPAARequirement(
                requirement_id="164.312",
                title="技术保障措施",
                description="实施适当的技术保障措施以保护电子健康信息",
                category="Technical Safeguards",
                severity=HIPAASeverity.CRITICAL,
                requirements=[
                    "实施访问控制",
                    "实施审计控制",
                    "实施完整性控制",
                    "实施传输安全"
                ],
                indicators=[
                    "access control", "audit control", "integrity control",
                    "transmission security", "encryption", "authentication"
                ],
                violations=[
                    "访问控制措施不足",
                    "审计控制缺失",
                    "完整性控制不完善",
                    "传输安全措施缺失"
                ]
            ),
            "164.502": HIPAARequirement(
                requirement_id="164.502",
                title="使用和披露标准",
                description="建立使用和披露受保护健康信息的标准",
                category="Use and Disclosure Standards",
                severity=HIPAASeverity.HIGH,
                requirements=[
                    "建立使用和披露标准",
                    "实施最小必要标准",
                    "建立患者同意机制",
                    "建立业务伙伴协议"
                ],
                indicators=[
                    "use and disclosure", "minimum necessary", "patient consent",
                    "business associate", "privacy notice", "authorization"
                ],
                violations=[
                    "使用和披露标准不明确",
                    "最小必要标准未实施",
                    "患者同意机制缺失",
                    "业务伙伴协议不完善"
                ]
            ),
            "164.514": HIPAARequirement(
                requirement_id="164.514",
                title="去标识化信息",
                description="建立去标识化信息的使用和披露标准",
                category="De-identification Standards",
                severity=HIPAASeverity.MEDIUM,
                requirements=[
                    "实施去标识化程序",
                    "建立去标识化标准",
                    "建立重新标识控制",
                    "建立去标识化验证"
                ],
                indicators=[
                    "de-identification", "anonymization", "pseudonymization",
                    "re-identification", "data masking", "privacy protection"
                ],
                violations=[
                    "去标识化程序缺失",
                    "去标识化标准不明确",
                    "重新标识控制不足",
                    "去标识化验证缺失"
                ]
            )
        }
    
    def _initialize_phi_patterns(self) -> Dict[str, Dict]:
        """初始化PHI模式"""
        return {
            "patient_identifier": {
                "patterns": [
                    r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
                    r"\b[A-Z]{2}\d{6}\b",  # Medical Record Number
                    r"\bMRN\s*:?\s*\d+\b",
                    r"\bPatient\s*ID\s*:?\s*\d+\b"
                ],
                "sensitivity": 5,
                "category": "Patient Identifier"
            },
            "patient_name": {
                "patterns": [
                    r"\b[A-Z][a-z]+\s+[A-Z][a-z]+\b",
                    r"\bPatient\s*:?\s*[A-Z][a-z]+\s+[A-Z][a-z]+\b",
                    r"\bName\s*:?\s*[A-Z][a-z]+\s+[A-Z][a-z]+\b"
                ],
                "sensitivity": 4,
                "category": "Patient Name"
            },
            "medical_condition": {
                "patterns": [
                    r"\bDiagnosis\s*:?\s*[A-Za-z\s]+\b",
                    r"\bCondition\s*:?\s*[A-Za-z\s]+\b",
                    r"\bDisease\s*:?\s*[A-Za-z\s]+\b",
                    r"\bDisorder\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity": 4,
                "category": "Medical Condition"
            },
            "treatment": {
                "patterns": [
                    r"\bTreatment\s*:?\s*[A-Za-z\s]+\b",
                    r"\bTherapy\s*:?\s*[A-Za-z\s]+\b",
                    r"\bProcedure\s*:?\s*[A-Za-z\s]+\b",
                    r"\bSurgery\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity": 4,
                "category": "Treatment"
            },
            "medication": {
                "patterns": [
                    r"\bMedication\s*:?\s*[A-Za-z\s]+\b",
                    r"\bDrug\s*:?\s*[A-Za-z\s]+\b",
                    r"\bPrescription\s*:?\s*[A-Za-z\s]+\b",
                    r"\bDosage\s*:?\s*[A-Za-z\s\d]+\b"
                ],
                "sensitivity": 3,
                "category": "Medication"
            },
            "contact_info": {
                "patterns": [
                    r"\b\d{3}-\d{3}-\d{4}\b",  # Phone
                    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # Email
                    r"\bAddress\s*:?\s*[A-Za-z0-9\s,.-]+\b"
                ],
                "sensitivity": 3,
                "category": "Contact Information"
            },
            "insurance_info": {
                "patterns": [
                    r"\bInsurance\s*:?\s*[A-Za-z\s]+\b",
                    r"\bPolicy\s*#\s*\d+\b",
                    r"\bCoverage\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity": 4,
                "category": "Insurance Information"
            }
        }
    
    def _initialize_security_indicators(self) -> Dict[str, List[str]]:
        """初始化安全指标"""
        return {
            "access_control": [
                "access control", "authentication", "authorization",
                "user management", "role-based", "permissions",
                "login", "password", "multi-factor", "2fa"
            ],
            "transmission_security": [
                "encryption", "ssl", "tls", "https", "secure transmission",
                "data protection", "privacy", "confidentiality",
                "secure communication", "encrypted transmission"
            ],
            "storage_security": [
                "data encryption", "secure storage", "backup", "recovery",
                "data protection", "privacy", "confidentiality",
                "encrypted storage", "secure database"
            ],
            "audit_controls": [
                "audit log", "logging", "monitoring", "tracking",
                "access log", "activity log", "security log",
                "audit trail", "compliance monitoring"
            ],
            "privacy_controls": [
                "privacy notice", "consent", "authorization", "permission",
                "patient rights", "privacy policy", "data protection",
                "confidentiality", "privacy controls"
            ]
        }
    
    def check_hipaa_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """检查HIPAA合规性"""
        try:
            logger.info("开始HIPAA合规检查")
            
            # 检测PHI
            phi_detected = self._detect_phi(document_content)
            
            # 检查HIPAA要求
            compliance_results = self._check_hipaa_requirements(document_content, phi_detected)
            
            # 评估安全措施
            security_assessment = self._assess_security_measures(document_content)
            
            # 计算合规评分
            compliance_score = self._calculate_compliance_score(compliance_results, security_assessment)
            
            # 生成合规报告
            compliance_report = {
                "check_id": f"hipaa_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "check_time": datetime.now(),
                "compliance_score": compliance_score,
                "compliance_level": self._determine_compliance_level(compliance_score),
                "phi_detected": phi_detected,
                "compliance_results": compliance_results,
                "security_assessment": security_assessment,
                "violations": self._identify_violations(compliance_results),
                "recommendations": self._generate_recommendations(compliance_results, security_assessment),
                "risk_assessment": self._assess_risk_level(compliance_results, phi_detected)
            }
            
            logger.info(f"HIPAA合规检查完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"HIPAA合规检查失败: {str(e)}")
            raise
    
    def _detect_phi(self, content: str) -> List[Dict[str, Any]]:
        """检测PHI"""
        detected_phi = []
        
        for phi_type, config in self.phi_patterns.items():
            for pattern in config["patterns"]:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    detected_phi.append({
                        "type": phi_type,
                        "category": config["category"],
                        "content": match.group(),
                        "position": match.span(),
                        "sensitivity": config["sensitivity"],
                        "context": content[max(0, match.start()-50):match.end()+50]
                    })
        
        return detected_phi
    
    def _check_hipaa_requirements(self, content: str, phi_detected: List[Dict]) -> Dict[str, Any]:
        """检查HIPAA要求"""
        compliance_results = {}
        
        for req_id, requirement in self.hipaa_requirements.items():
            # 检查要求指标
            indicators_found = self._check_requirement_indicators(content, requirement.indicators)
            
            # 计算合规评分
            compliance_score = self._calculate_requirement_score(indicators_found, requirement.requirements)
            
            # 检查违规
            violations = self._check_requirement_violations(content, requirement, indicators_found)
            
            compliance_results[req_id] = {
                "requirement_id": req_id,
                "title": requirement.title,
                "category": requirement.category,
                "severity": requirement.severity.value,
                "compliance_score": compliance_score,
                "indicators_found": indicators_found,
                "violations": violations,
                "status": "compliant" if compliance_score >= 70 else "non_compliant"
            }
        
        return compliance_results
    
    def _check_requirement_indicators(self, content: str, indicators: List[str]) -> List[str]:
        """检查要求指标"""
        found_indicators = []
        content_lower = content.lower()
        
        for indicator in indicators:
            if indicator.lower() in content_lower:
                found_indicators.append(indicator)
        
        return found_indicators
    
    def _calculate_requirement_score(self, indicators_found: List[str], requirements: List[str]) -> float:
        """计算要求评分"""
        if not requirements:
            return 0.0
        
        # 基于找到的指标计算评分
        indicator_score = (len(indicators_found) / len(requirements)) * 100
        
        # 确保评分在0-100范围内
        return max(0.0, min(100.0, indicator_score))
    
    def _check_requirement_violations(self, content: str, requirement: HIPAARequirement, indicators_found: List[str]) -> List[str]:
        """检查要求违规"""
        violations = []
        
        # 如果指标不足，记录违规
        if len(indicators_found) < len(requirement.requirements) * 0.5:
            violations.extend(requirement.violations)
        
        return violations
    
    def _assess_security_measures(self, content: str) -> Dict[str, Any]:
        """评估安全措施"""
        security_scores = {}
        
        for security_type, indicators in self.security_indicators.items():
            found_indicators = []
            content_lower = content.lower()
            
            for indicator in indicators:
                if indicator.lower() in content_lower:
                    found_indicators.append(indicator)
            
            # 计算安全措施评分
            score = (len(found_indicators) / len(indicators)) * 100 if indicators else 0
            security_scores[security_type] = {
                "score": max(0.0, min(100.0, score)),
                "indicators_found": found_indicators,
                "indicators_total": len(indicators),
                "status": "adequate" if score >= 50 else "inadequate"
            }
        
        return security_scores
    
    def _calculate_compliance_score(self, compliance_results: Dict, security_assessment: Dict) -> float:
        """计算总体合规评分"""
        # 计算HIPAA要求评分
        requirement_scores = [result["compliance_score"] for result in compliance_results.values()]
        avg_requirement_score = sum(requirement_scores) / len(requirement_scores) if requirement_scores else 0
        
        # 计算安全措施评分
        security_scores = [assessment["score"] for assessment in security_assessment.values()]
        avg_security_score = sum(security_scores) / len(security_scores) if security_scores else 0
        
        # 综合评分（HIPAA要求70%，安全措施30%）
        overall_score = (avg_requirement_score * 0.7) + (avg_security_score * 0.3)
        
        return max(0.0, min(100.0, overall_score))
    
    def _determine_compliance_level(self, score: float) -> str:
        """确定合规级别"""
        if score >= 90:
            return "fully_compliant"
        elif score >= 70:
            return "mostly_compliant"
        elif score >= 50:
            return "partially_compliant"
        else:
            return "non_compliant"
    
    def _identify_violations(self, compliance_results: Dict) -> List[Dict[str, Any]]:
        """识别违规"""
        violations = []
        
        for req_id, result in compliance_results.items():
            if result["status"] == "non_compliant":
                violations.append({
                    "requirement_id": req_id,
                    "title": result["title"],
                    "category": result["category"],
                    "severity": result["severity"],
                    "violations": result["violations"],
                    "compliance_score": result["compliance_score"]
                })
        
        return violations
    
    def _generate_recommendations(self, compliance_results: Dict, security_assessment: Dict) -> List[str]:
        """生成建议"""
        recommendations = []
        
        # 基于合规结果生成建议
        for req_id, result in compliance_results.items():
            if result["status"] == "non_compliant":
                if req_id == "164.308":
                    recommendations.append("实施管理保障措施，包括指定安全官员和建立培训计划")
                elif req_id == "164.310":
                    recommendations.append("加强物理保障措施，包括设施访问控制和工作站安全")
                elif req_id == "164.312":
                    recommendations.append("实施技术保障措施，包括访问控制、审计控制和传输安全")
                elif req_id == "164.502":
                    recommendations.append("建立使用和披露标准，实施最小必要原则")
                elif req_id == "164.514":
                    recommendations.append("实施去标识化程序，建立去标识化标准")
        
        # 基于安全评估生成建议
        for security_type, assessment in security_assessment.items():
            if assessment["status"] == "inadequate":
                if security_type == "access_control":
                    recommendations.append("加强访问控制措施，实施多因素身份验证")
                elif security_type == "transmission_security":
                    recommendations.append("加强传输安全，使用加密传输协议")
                elif security_type == "storage_security":
                    recommendations.append("加强存储安全，实施数据加密")
                elif security_type == "audit_controls":
                    recommendations.append("实施审计控制，建立完整的日志记录")
                elif security_type == "privacy_controls":
                    recommendations.append("加强隐私控制，建立患者同意机制")
        
        return list(set(recommendations))  # 去重
    
    def _assess_risk_level(self, compliance_results: Dict, phi_detected: List[Dict]) -> str:
        """评估风险级别"""
        # 计算违规严重程度
        critical_violations = len([r for r in compliance_results.values() if r["severity"] == "critical" and r["status"] == "non_compliant"])
        high_violations = len([r for r in compliance_results.values() if r["severity"] == "high" and r["status"] == "non_compliant"])
        
        # 计算PHI敏感度
        high_sensitivity_phi = len([phi for phi in phi_detected if phi["sensitivity"] >= 4])
        
        # 确定风险级别
        if critical_violations > 0 or high_sensitivity_phi > 5:
            return "high"
        elif high_violations > 2 or high_sensitivity_phi > 2:
            return "medium"
        elif high_violations > 0 or high_sensitivity_phi > 0:
            return "low"
        else:
            return "minimal"
    
    def generate_hipaa_compliance_report(self, check_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成HIPAA合规报告"""
        return {
            "report_type": "HIPAA Compliance Check Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "compliance_level": check_result["compliance_level"],
                "compliance_score": check_result["compliance_score"],
                "risk_level": check_result["risk_assessment"],
                "phi_count": len(check_result["phi_detected"]),
                "violation_count": len(check_result["violations"])
            },
            "detailed_findings": check_result,
            "recommendations": check_result["recommendations"],
            "action_plan": [
                "立即处理严重违规",
                "实施建议的改进措施",
                "建立持续监控机制",
                "定期进行合规性审查",
                "培训相关人员"
            ],
            "compliance_timeline": {
                "immediate_actions": "1-7天",
                "short_term_improvements": "1-3个月",
                "long_term_goals": "6-12个月"
            }
        }
