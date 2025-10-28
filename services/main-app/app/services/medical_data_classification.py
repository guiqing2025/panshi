"""
医疗数据分类服务
实现医疗数据的自动分类功能，包括数据敏感性分级、数据用途分类、访问控制分级等
"""

import re
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
import uuid

logger = logging.getLogger(__name__)

class DataSensitivityLevel(Enum):
    """数据敏感性级别"""
    PUBLIC = 1      # 公开数据
    INTERNAL = 2    # 内部数据
    CONFIDENTIAL = 3  # 机密数据
    RESTRICTED = 4  # 限制数据
    TOP_SECRET = 5  # 绝密数据

class DataCategory(Enum):
    """数据分类"""
    PATIENT_IDENTIFIERS = "patient_identifiers"  # 患者标识符
    MEDICAL_RECORDS = "medical_records"  # 医疗记录
    DIAGNOSTIC_DATA = "diagnostic_data"  # 诊断数据
    TREATMENT_DATA = "treatment_data"  # 治疗数据
    MEDICATION_DATA = "medication_data"  # 药物数据
    LABORATORY_DATA = "laboratory_data"  # 实验室数据
    IMAGING_DATA = "imaging_data"  # 影像数据
    FINANCIAL_DATA = "financial_data"  # 财务数据
    ADMINISTRATIVE_DATA = "administrative_data"  # 管理数据
    RESEARCH_DATA = "research_data"  # 研究数据

class DataUsage(Enum):
    """数据用途"""
    TREATMENT = "treatment"  # 治疗
    PAYMENT = "payment"  # 支付
    HEALTHCARE_OPERATIONS = "healthcare_operations"  # 医疗运营
    RESEARCH = "research"  # 研究
    PUBLIC_HEALTH = "public_health"  # 公共卫生
    LEGAL_REQUIREMENTS = "legal_requirements"  # 法律要求

@dataclass
class DataClassificationResult:
    """数据分类结果"""
    classification_id: str
    data_content: str
    data_category: DataCategory
    sensitivity_level: DataSensitivityLevel
    data_usage: List[DataUsage]
    access_controls: List[str]
    retention_period: int  # 保留期限（天）
    sharing_restrictions: List[str]
    encryption_required: bool
    audit_required: bool
    classification_confidence: float
    classification_reason: str
    timestamp: datetime

@dataclass
class DataAccessPolicy:
    """数据访问策略"""
    policy_id: str
    data_category: DataCategory
    sensitivity_level: DataSensitivityLevel
    allowed_roles: List[str]
    access_conditions: List[str]
    sharing_restrictions: List[str]
    audit_requirements: List[str]
    retention_requirements: Dict[str, Any]

class MedicalDataClassificationService:
    """医疗数据分类服务类"""
    
    def __init__(self):
        self.classification_rules = self._initialize_classification_rules()
        self.sensitivity_patterns = self._initialize_sensitivity_patterns()
        self.access_policies = self._initialize_access_policies()
        self.retention_policies = self._initialize_retention_policies()
    
    def _initialize_classification_rules(self) -> Dict[str, Dict]:
        """初始化分类规则"""
        return {
            "patient_identifiers": {
                "patterns": [
                    r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
                    r"\b[A-Z]{2}\d{6}\b",  # Medical Record Number
                    r"\bPatient\s*ID\s*:?\s*\d+\b",
                    r"\bMRN\s*:?\s*\d+\b",
                    r"\b[A-Z][a-z]+\s+[A-Z][a-z]+\b"  # Patient Name
                ],
                "sensitivity_level": DataSensitivityLevel.TOP_SECRET,
                "category": DataCategory.PATIENT_IDENTIFIERS,
                "access_controls": ["strict_authentication", "role_based_access", "audit_logging"],
                "encryption_required": True,
                "audit_required": True
            },
            "medical_records": {
                "patterns": [
                    r"\bMedical\s*Record\s*:?\s*[A-Za-z\s]+\b",
                    r"\bPatient\s*History\s*:?\s*[A-Za-z\s]+\b",
                    r"\bClinical\s*Notes\s*:?\s*[A-Za-z\s]+\b",
                    r"\bProgress\s*Notes\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity_level": DataSensitivityLevel.RESTRICTED,
                "category": DataCategory.MEDICAL_RECORDS,
                "access_controls": ["authentication", "role_based_access", "audit_logging"],
                "encryption_required": True,
                "audit_required": True
            },
            "diagnostic_data": {
                "patterns": [
                    r"\bDiagnosis\s*:?\s*[A-Za-z\s]+\b",
                    r"\bCondition\s*:?\s*[A-Za-z\s]+\b",
                    r"\bDisease\s*:?\s*[A-Za-z\s]+\b",
                    r"\bDisorder\s*:?\s*[A-Za-z\s]+\b",
                    r"\bICD\s*:?\s*\d+\b"  # ICD codes
                ],
                "sensitivity_level": DataSensitivityLevel.CONFIDENTIAL,
                "category": DataCategory.DIAGNOSTIC_DATA,
                "access_controls": ["authentication", "role_based_access"],
                "encryption_required": True,
                "audit_required": True
            },
            "treatment_data": {
                "patterns": [
                    r"\bTreatment\s*:?\s*[A-Za-z\s]+\b",
                    r"\bTherapy\s*:?\s*[A-Za-z\s]+\b",
                    r"\bProcedure\s*:?\s*[A-Za-z\s]+\b",
                    r"\bSurgery\s*:?\s*[A-Za-z\s]+\b",
                    r"\bCPT\s*:?\s*\d+\b"  # CPT codes
                ],
                "sensitivity_level": DataSensitivityLevel.CONFIDENTIAL,
                "category": DataCategory.TREATMENT_DATA,
                "access_controls": ["authentication", "role_based_access"],
                "encryption_required": True,
                "audit_required": True
            },
            "medication_data": {
                "patterns": [
                    r"\bMedication\s*:?\s*[A-Za-z\s]+\b",
                    r"\bDrug\s*:?\s*[A-Za-z\s]+\b",
                    r"\bPrescription\s*:?\s*[A-Za-z\s]+\b",
                    r"\bDosage\s*:?\s*[A-Za-z\s\d]+\b",
                    r"\bNDC\s*:?\s*\d+\b"  # NDC codes
                ],
                "sensitivity_level": DataSensitivityLevel.CONFIDENTIAL,
                "category": DataCategory.MEDICATION_DATA,
                "access_controls": ["authentication", "role_based_access"],
                "encryption_required": True,
                "audit_required": True
            },
            "laboratory_data": {
                "patterns": [
                    r"\bLab\s*Results\s*:?\s*[A-Za-z\s]+\b",
                    r"\bBlood\s*Test\s*:?\s*[A-Za-z\s]+\b",
                    r"\bUrine\s*Test\s*:?\s*[A-Za-z\s]+\b",
                    r"\bLab\s*Values\s*:?\s*[A-Za-z\s\d]+\b"
                ],
                "sensitivity_level": DataSensitivityLevel.CONFIDENTIAL,
                "category": DataCategory.LABORATORY_DATA,
                "access_controls": ["authentication", "role_based_access"],
                "encryption_required": True,
                "audit_required": True
            },
            "imaging_data": {
                "patterns": [
                    r"\bX-ray\s*:?\s*[A-Za-z\s]+\b",
                    r"\bMRI\s*:?\s*[A-Za-z\s]+\b",
                    r"\bCT\s*Scan\s*:?\s*[A-Za-z\s]+\b",
                    r"\bUltrasound\s*:?\s*[A-Za-z\s]+\b",
                    r"\bImaging\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity_level": DataSensitivityLevel.CONFIDENTIAL,
                "category": DataCategory.IMAGING_DATA,
                "access_controls": ["authentication", "role_based_access"],
                "encryption_required": True,
                "audit_required": True
            },
            "financial_data": {
                "patterns": [
                    r"\bInsurance\s*:?\s*[A-Za-z\s]+\b",
                    r"\bPolicy\s*#\s*\d+\b",
                    r"\bPayment\s*:?\s*[A-Za-z\s\d]+\b",
                    r"\bBilling\s*:?\s*[A-Za-z\s]+\b",
                    r"\bCost\s*:?\s*[A-Za-z\s\d]+\b"
                ],
                "sensitivity_level": DataSensitivityLevel.RESTRICTED,
                "category": DataCategory.FINANCIAL_DATA,
                "access_controls": ["strict_authentication", "role_based_access", "audit_logging"],
                "encryption_required": True,
                "audit_required": True
            },
            "administrative_data": {
                "patterns": [
                    r"\bAppointment\s*:?\s*[A-Za-z\s\d]+\b",
                    r"\bSchedule\s*:?\s*[A-Za-z\s\d]+\b",
                    r"\bRoom\s*:?\s*[A-Za-z\s\d]+\b",
                    r"\bDepartment\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity_level": DataSensitivityLevel.INTERNAL,
                "category": DataCategory.ADMINISTRATIVE_DATA,
                "access_controls": ["authentication", "role_based_access"],
                "encryption_required": False,
                "audit_required": False
            },
            "research_data": {
                "patterns": [
                    r"\bResearch\s*:?\s*[A-Za-z\s]+\b",
                    r"\bStudy\s*:?\s*[A-Za-z\s]+\b",
                    r"\bTrial\s*:?\s*[A-Za-z\s]+\b",
                    r"\bProtocol\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity_level": DataSensitivityLevel.CONFIDENTIAL,
                "category": DataCategory.RESEARCH_DATA,
                "access_controls": ["authentication", "role_based_access", "consent_required"],
                "encryption_required": True,
                "audit_required": True
            }
        }
    
    def _initialize_sensitivity_patterns(self) -> Dict[str, Dict]:
        """初始化敏感性模式"""
        return {
            "high_sensitivity": {
                "patterns": [
                    r"\bHIV\b", r"\bAIDS\b", r"\bCancer\b", r"\bMental\s*Health\b",
                    r"\bSubstance\s*Abuse\b", r"\bSTD\b", r"\bPregnancy\b"
                ],
                "sensitivity_level": DataSensitivityLevel.TOP_SECRET,
                "additional_controls": ["special_consent", "limited_access", "enhanced_audit"]
            },
            "medium_sensitivity": {
                "patterns": [
                    r"\bDiabetes\b", r"\bHypertension\b", r"\bAllergy\b",
                    r"\bMedication\b", r"\bTreatment\b"
                ],
                "sensitivity_level": DataSensitivityLevel.CONFIDENTIAL,
                "additional_controls": ["standard_consent", "role_based_access"]
            },
            "low_sensitivity": {
                "patterns": [
                    r"\bVaccination\b", r"\bRoutine\s*Check\b", r"\bGeneral\s*Health\b"
                ],
                "sensitivity_level": DataSensitivityLevel.INTERNAL,
                "additional_controls": ["basic_consent"]
            }
        }
    
    def _initialize_access_policies(self) -> Dict[str, DataAccessPolicy]:
        """初始化访问策略"""
        return {
            "patient_identifiers": DataAccessPolicy(
                policy_id="policy_001",
                data_category=DataCategory.PATIENT_IDENTIFIERS,
                sensitivity_level=DataSensitivityLevel.TOP_SECRET,
                allowed_roles=["physician", "nurse", "administrator"],
                access_conditions=["patient_consent", "treatment_necessity"],
                sharing_restrictions=["no_external_sharing", "consent_required"],
                audit_requirements=["all_access_logged", "regular_review"],
                retention_requirements={"period": 2555, "unit": "days"}
            ),
            "medical_records": DataAccessPolicy(
                policy_id="policy_002",
                data_category=DataCategory.MEDICAL_RECORDS,
                sensitivity_level=DataSensitivityLevel.RESTRICTED,
                allowed_roles=["physician", "nurse", "medical_staff"],
                access_conditions=["treatment_necessity", "patient_consent"],
                sharing_restrictions=["limited_sharing", "consent_required"],
                audit_requirements=["access_logged", "monthly_review"],
                retention_requirements={"period": 2555, "unit": "days"}
            ),
            "diagnostic_data": DataAccessPolicy(
                policy_id="policy_003",
                data_category=DataCategory.DIAGNOSTIC_DATA,
                sensitivity_level=DataSensitivityLevel.CONFIDENTIAL,
                allowed_roles=["physician", "nurse", "lab_technician"],
                access_conditions=["treatment_necessity"],
                sharing_restrictions=["medical_team_only"],
                audit_requirements=["access_logged"],
                retention_requirements={"period": 1095, "unit": "days"}
            )
        }
    
    def _initialize_retention_policies(self) -> Dict[str, Dict]:
        """初始化保留策略"""
        return {
            "patient_identifiers": {
                "retention_period": 2555,  # 7年
                "retention_reason": "legal_requirement",
                "disposal_method": "secure_destruction"
            },
            "medical_records": {
                "retention_period": 2555,  # 7年
                "retention_reason": "legal_requirement",
                "disposal_method": "secure_destruction"
            },
            "diagnostic_data": {
                "retention_period": 1095,  # 3年
                "retention_reason": "clinical_necessity",
                "disposal_method": "secure_destruction"
            },
            "treatment_data": {
                "retention_period": 1095,  # 3年
                "retention_reason": "clinical_necessity",
                "disposal_method": "secure_destruction"
            },
            "medication_data": {
                "retention_period": 1095,  # 3年
                "retention_reason": "clinical_necessity",
                "disposal_method": "secure_destruction"
            },
            "laboratory_data": {
                "retention_period": 1095,  # 3年
                "retention_reason": "clinical_necessity",
                "disposal_method": "secure_destruction"
            },
            "imaging_data": {
                "retention_period": 1095,  # 3年
                "retention_reason": "clinical_necessity",
                "disposal_method": "secure_destruction"
            },
            "financial_data": {
                "retention_period": 2555,  # 7年
                "retention_reason": "legal_requirement",
                "disposal_method": "secure_destruction"
            },
            "administrative_data": {
                "retention_period": 365,  # 1年
                "retention_reason": "operational_necessity",
                "disposal_method": "standard_destruction"
            },
            "research_data": {
                "retention_period": 2555,  # 7年
                "retention_reason": "research_necessity",
                "disposal_method": "secure_destruction"
            }
        }
    
    def classify_medical_data(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """分类医疗数据"""
        try:
            logger.info("开始医疗数据分类")
            
            # 检测和分类数据
            classification_results = self._detect_and_classify_data(document_content)
            
            # 应用敏感性调整
            adjusted_results = self._apply_sensitivity_adjustments(classification_results)
            
            # 生成访问控制建议
            access_control_recommendations = self._generate_access_control_recommendations(adjusted_results)
            
            # 生成保留策略建议
            retention_recommendations = self._generate_retention_recommendations(adjusted_results)
            
            # 计算分类置信度
            classification_confidence = self._calculate_classification_confidence(adjusted_results)
            
            # 生成分类报告
            classification_report = {
                "classification_id": f"med_class_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "classification_time": datetime.now(),
                "classification_results": adjusted_results,
                "access_control_recommendations": access_control_recommendations,
                "retention_recommendations": retention_recommendations,
                "classification_confidence": classification_confidence,
                "overall_sensitivity_level": self._determine_overall_sensitivity_level(adjusted_results),
                "compliance_requirements": self._identify_compliance_requirements(adjusted_results),
                "risk_assessment": self._assess_classification_risk(adjusted_results)
            }
            
            logger.info(f"医疗数据分类完成，置信度: {classification_confidence}")
            return classification_report
            
        except Exception as e:
            logger.error(f"医疗数据分类失败: {str(e)}")
            raise
    
    def _detect_and_classify_data(self, content: str) -> List[DataClassificationResult]:
        """检测和分类数据"""
        classification_results = []
        
        for data_type, rules in self.classification_rules.items():
            for pattern in rules["patterns"]:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    # 创建分类结果
                    classification_result = DataClassificationResult(
                        classification_id=f"class_{uuid.uuid4().hex[:8]}",
                        data_content=match.group(),
                        data_category=rules["category"],
                        sensitivity_level=rules["sensitivity_level"],
                        data_usage=self._determine_data_usage(match.group(), content),
                        access_controls=rules["access_controls"],
                        retention_period=self._get_retention_period(rules["category"]),
                        sharing_restrictions=self._get_sharing_restrictions(rules["category"]),
                        encryption_required=rules["encryption_required"],
                        audit_required=rules["audit_required"],
                        classification_confidence=0.8,  # 基础置信度
                        classification_reason=f"匹配模式: {pattern}",
                        timestamp=datetime.now()
                    )
                    
                    classification_results.append(classification_result)
        
        return classification_results
    
    def _apply_sensitivity_adjustments(self, classification_results: List[DataClassificationResult]) -> List[DataClassificationResult]:
        """应用敏感性调整"""
        adjusted_results = []
        
        for result in classification_results:
            # 检查高敏感性模式
            for sensitivity_type, patterns in self.sensitivity_patterns.items():
                for pattern in patterns["patterns"]:
                    if re.search(pattern, result.data_content, re.IGNORECASE):
                        # 调整敏感性级别
                        if patterns["sensitivity_level"].value > result.sensitivity_level.value:
                            result.sensitivity_level = patterns["sensitivity_level"]
                            result.access_controls.extend(patterns["additional_controls"])
                            result.classification_confidence = min(1.0, result.classification_confidence + 0.1)
                            result.classification_reason += f"; 高敏感性调整: {sensitivity_type}"
            
            adjusted_results.append(result)
        
        return adjusted_results
    
    def _determine_data_usage(self, data_content: str, full_content: str) -> List[DataUsage]:
        """确定数据用途"""
        usage_indicators = {
            DataUsage.TREATMENT: ["treatment", "therapy", "care", "medical"],
            DataUsage.PAYMENT: ["payment", "billing", "insurance", "cost"],
            DataUsage.HEALTHCARE_OPERATIONS: ["operation", "administration", "management"],
            DataUsage.RESEARCH: ["research", "study", "trial", "protocol"],
            DataUsage.PUBLIC_HEALTH: ["public health", "epidemiology", "surveillance"],
            DataUsage.LEGAL_REQUIREMENTS: ["legal", "court", "subpoena", "mandatory"]
        }
        
        detected_usage = []
        content_lower = full_content.lower()
        
        for usage, indicators in usage_indicators.items():
            if any(indicator in content_lower for indicator in indicators):
                detected_usage.append(usage)
        
        # 如果没有检测到特定用途，默认为治疗用途
        if not detected_usage:
            detected_usage.append(DataUsage.TREATMENT)
        
        return detected_usage
    
    def _get_retention_period(self, data_category: DataCategory) -> int:
        """获取保留期限"""
        retention_policy = self.retention_policies.get(data_category.value, {})
        return retention_policy.get("retention_period", 365)  # 默认1年
    
    def _get_sharing_restrictions(self, data_category: DataCategory) -> List[str]:
        """获取共享限制"""
        restrictions = []
        
        if data_category == DataCategory.PATIENT_IDENTIFIERS:
            restrictions.extend(["no_external_sharing", "consent_required", "limited_access"])
        elif data_category in [DataCategory.MEDICAL_RECORDS, DataCategory.DIAGNOSTIC_DATA]:
            restrictions.extend(["medical_team_only", "consent_required"])
        elif data_category == DataCategory.FINANCIAL_DATA:
            restrictions.extend(["financial_team_only", "audit_required"])
        elif data_category == DataCategory.RESEARCH_DATA:
            restrictions.extend(["research_team_only", "consent_required", "irb_approval"])
        
        return restrictions
    
    def _generate_access_control_recommendations(self, classification_results: List[DataClassificationResult]) -> Dict[str, List[str]]:
        """生成访问控制建议"""
        recommendations = {
            "authentication": [],
            "authorization": [],
            "encryption": [],
            "audit": [],
            "sharing": []
        }
        
        for result in classification_results:
            # 认证建议
            if result.sensitivity_level.value >= 4:
                recommendations["authentication"].append("实施多因素身份验证")
                recommendations["authentication"].append("使用强密码策略")
            
            # 授权建议
            if "role_based_access" in result.access_controls:
                recommendations["authorization"].append("实施基于角色的访问控制")
                recommendations["authorization"].append("定期审查访问权限")
            
            # 加密建议
            if result.encryption_required:
                recommendations["encryption"].append("实施数据加密存储")
                recommendations["encryption"].append("使用传输加密")
            
            # 审计建议
            if result.audit_required:
                recommendations["audit"].append("实施访问日志记录")
                recommendations["audit"].append("定期审计访问记录")
            
            # 共享建议
            if result.sharing_restrictions:
                recommendations["sharing"].append("实施数据共享限制")
                recommendations["sharing"].append("建立共享审批流程")
        
        # 去重
        for key in recommendations:
            recommendations[key] = list(set(recommendations[key]))
        
        return recommendations
    
    def _generate_retention_recommendations(self, classification_results: List[DataClassificationResult]) -> Dict[str, Any]:
        """生成保留策略建议"""
        retention_recommendations = {
            "retention_periods": {},
            "disposal_methods": {},
            "compliance_requirements": []
        }
        
        for result in classification_results:
            category = result.data_category.value
            retention_period = result.retention_period
            
            retention_recommendations["retention_periods"][category] = {
                "period": retention_period,
                "unit": "days",
                "reason": self.retention_policies.get(category, {}).get("retention_reason", "operational_necessity")
            }
            
            retention_recommendations["disposal_methods"][category] = {
                "method": self.retention_policies.get(category, {}).get("disposal_method", "standard_destruction"),
                "requirements": ["secure_destruction", "certificate_of_destruction"]
            }
        
        # 合规要求
        if any(result.sensitivity_level.value >= 4 for result in classification_results):
            retention_recommendations["compliance_requirements"].append("HIPAA合规要求")
            retention_recommendations["compliance_requirements"].append("数据保护法规要求")
        
        return retention_recommendations
    
    def _calculate_classification_confidence(self, classification_results: List[DataClassificationResult]) -> float:
        """计算分类置信度"""
        if not classification_results:
            return 0.0
        
        total_confidence = sum(result.classification_confidence for result in classification_results)
        avg_confidence = total_confidence / len(classification_results)
        
        return max(0.0, min(1.0, avg_confidence))
    
    def _determine_overall_sensitivity_level(self, classification_results: List[DataClassificationResult]) -> str:
        """确定总体敏感性级别"""
        if not classification_results:
            return "unknown"
        
        max_sensitivity = max(result.sensitivity_level.value for result in classification_results)
        
        if max_sensitivity >= 5:
            return "top_secret"
        elif max_sensitivity >= 4:
            return "restricted"
        elif max_sensitivity >= 3:
            return "confidential"
        elif max_sensitivity >= 2:
            return "internal"
        else:
            return "public"
    
    def _identify_compliance_requirements(self, classification_results: List[DataClassificationResult]) -> List[str]:
        """识别合规要求"""
        requirements = []
        
        # 检查是否有高敏感性数据
        high_sensitivity_data = [r for r in classification_results if r.sensitivity_level.value >= 4]
        
        if high_sensitivity_data:
            requirements.append("HIPAA合规要求")
            requirements.append("数据保护法规要求")
            requirements.append("患者隐私保护要求")
        
        # 检查是否有财务数据
        financial_data = [r for r in classification_results if r.data_category == DataCategory.FINANCIAL_DATA]
        if financial_data:
            requirements.append("财务数据保护要求")
            requirements.append("PCI DSS合规要求")
        
        # 检查是否有研究数据
        research_data = [r for r in classification_results if r.data_category == DataCategory.RESEARCH_DATA]
        if research_data:
            requirements.append("研究伦理要求")
            requirements.append("IRB审批要求")
        
        return list(set(requirements))
    
    def _assess_classification_risk(self, classification_results: List[DataClassificationResult]) -> Dict[str, Any]:
        """评估分类风险"""
        risk_factors = {
            "high_sensitivity_count": len([r for r in classification_results if r.sensitivity_level.value >= 4]),
            "encryption_required_count": len([r for r in classification_results if r.encryption_required]),
            "audit_required_count": len([r for r in classification_results if r.audit_required]),
            "total_classifications": len(classification_results)
        }
        
        # 计算风险评分
        risk_score = 0
        risk_score += risk_factors["high_sensitivity_count"] * 10
        risk_score += risk_factors["encryption_required_count"] * 5
        risk_score += risk_factors["audit_required_count"] * 3
        
        # 确定风险级别
        if risk_score >= 50:
            risk_level = "high"
        elif risk_score >= 20:
            risk_level = "medium"
        elif risk_score >= 5:
            risk_level = "low"
        else:
            risk_level = "minimal"
        
        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "recommendations": self._generate_risk_mitigation_recommendations(risk_factors)
        }
    
    def _generate_risk_mitigation_recommendations(self, risk_factors: Dict[str, int]) -> List[str]:
        """生成风险缓解建议"""
        recommendations = []
        
        if risk_factors["high_sensitivity_count"] > 0:
            recommendations.append("加强高敏感性数据的保护措施")
            recommendations.append("实施额外的访问控制")
        
        if risk_factors["encryption_required_count"] > 0:
            recommendations.append("实施数据加密措施")
            recommendations.append("建立密钥管理系统")
        
        if risk_factors["audit_required_count"] > 0:
            recommendations.append("建立审计日志系统")
            recommendations.append("实施定期审计流程")
        
        return recommendations
    
    def generate_classification_report(self, classification_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成分类报告"""
        return {
            "report_type": "Medical Data Classification Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "total_classifications": len(classification_result["classification_results"]),
                "overall_sensitivity_level": classification_result["overall_sensitivity_level"],
                "classification_confidence": classification_result["classification_confidence"],
                "risk_level": classification_result["risk_assessment"]["risk_level"]
            },
            "detailed_classification": classification_result,
            "recommendations": {
                "access_control": classification_result["access_control_recommendations"],
                "retention": classification_result["retention_recommendations"],
                "risk_mitigation": classification_result["risk_assessment"]["recommendations"]
            },
            "compliance_requirements": classification_result["compliance_requirements"],
            "action_plan": [
                "实施建议的访问控制措施",
                "建立数据保留和销毁策略",
                "实施风险缓解措施",
                "建立持续监控机制",
                "培训相关人员数据分类知识"
            ]
        }
