"""
客户身份识别(KYC)验证服务
专门用于客户身份识别和验证的模块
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

class KYCStatus(Enum):
    """KYC状态"""
    VERIFIED = "verified"
    PENDING = "pending"
    FAILED = "failed"
    EXPIRED = "expired"
    UNDER_REVIEW = "under_review"

class VerificationMethod(Enum):
    """验证方法"""
    DOCUMENT_VERIFICATION = "document_verification"
    DATABASE_VERIFICATION = "database_verification"
    BIOMETRIC_VERIFICATION = "biometric_verification"
    THIRD_PARTY_VERIFICATION = "third_party_verification"
    MANUAL_REVIEW = "manual_review"

class RiskLevel(Enum):
    """风险级别"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class DocumentInfo:
    """文档信息"""
    document_type: str
    document_number: str
    issue_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    issuing_authority: Optional[str] = None
    country: Optional[str] = None

@dataclass
class KYCRecord:
    """KYC记录"""
    kyc_id: str
    customer_id: str
    verification_status: KYCStatus
    verification_method: VerificationMethod
    risk_level: RiskLevel
    documents_verified: List[DocumentInfo]
    verification_date: datetime
    expiry_date: Optional[datetime] = None
    review_frequency: int = 365  # 天
    notes: Optional[str] = None

@dataclass
class VerificationResult:
    """验证结果"""
    document_type: str
    is_valid: bool
    confidence_score: float
    verification_details: Dict[str, Any]
    issues: List[str]

class KYCVerificationService:
    """客户身份识别验证服务类"""
    
    def __init__(self):
        self.document_patterns = self._initialize_document_patterns()
        self.verification_rules = self._initialize_verification_rules()
        self.risk_factors = self._initialize_risk_factors()
        self.sanctions_lists = self._initialize_sanctions_lists()
        self.pep_indicators = self._initialize_pep_indicators()
    
    def _initialize_document_patterns(self) -> Dict[str, Dict]:
        """初始化文档模式"""
        return {
            "passport": {
                "patterns": [
                    r"\b[A-Z]{2}\d{7}\b",  # 护照号格式
                    r"\bPassport\s*No\s*:?\s*[A-Z0-9]+\b"
                ],
                "required_fields": ["document_number", "issue_date", "expiry_date", "issuing_authority"],
                "validity_period": 10  # 年
            },
            "driver_license": {
                "patterns": [
                    r"\b[A-Z]\d{8}\b",  # 驾照号格式
                    r"\bDriver\s*License\s*:?\s*[A-Z0-9]+\b"
                ],
                "required_fields": ["document_number", "issue_date", "expiry_date"],
                "validity_period": 5  # 年
            },
            "national_id": {
                "patterns": [
                    r"\b\d{18}\b",  # 身份证号格式
                    r"\bNational\s*ID\s*:?\s*\d+\b"
                ],
                "required_fields": ["document_number", "issue_date"],
                "validity_period": 20  # 年
            },
            "utility_bill": {
                "patterns": [
                    r"\bUtility\s*Bill\b",
                    r"\bElectricity\s*Bill\b",
                    r"\bWater\s*Bill\b",
                    r"\bGas\s*Bill\b"
                ],
                "required_fields": ["document_number", "issue_date"],
                "validity_period": 3  # 月
            },
            "bank_statement": {
                "patterns": [
                    r"\bBank\s*Statement\b",
                    r"\bAccount\s*Statement\b"
                ],
                "required_fields": ["document_number", "issue_date"],
                "validity_period": 3  # 月
            }
        }
    
    def _initialize_verification_rules(self) -> Dict[str, Dict]:
        """初始化验证规则"""
        return {
            "identity_verification": {
                "required_documents": ["passport", "driver_license", "national_id"],
                "minimum_documents": 2,
                "verification_methods": ["document_verification", "database_verification"]
            },
            "address_verification": {
                "required_documents": ["utility_bill", "bank_statement"],
                "minimum_documents": 1,
                "verification_methods": ["document_verification"]
            },
            "income_verification": {
                "required_documents": ["bank_statement", "pay_slip", "tax_return"],
                "minimum_documents": 1,
                "verification_methods": ["document_verification", "third_party_verification"]
            }
        }
    
    def _initialize_risk_factors(self) -> Dict[str, List[str]]:
        """初始化风险因素"""
        return {
            "geographic_risk": [
                "high_risk_country", "sanctions_country", "tax_haven",
                "offshore", "conflict_zone", "terrorism_financing"
            ],
            "customer_risk": [
                "pep", "politically_exposed", "high_risk_occupation",
                "cash_intensive_business", "money_service_business"
            ],
            "document_risk": [
                "expired_document", "suspicious_document", "forged_document",
                "incomplete_document", "unclear_document"
            ],
            "behavioral_risk": [
                "unusual_verification", "multiple_attempts", "suspicious_pattern",
                "inconsistent_information", "refusal_to_provide"
            ]
        }
    
    def _initialize_sanctions_lists(self) -> Dict[str, List[str]]:
        """初始化制裁名单"""
        return {
            "ofac": [
                "iran", "north korea", "syria", "cuba", "venezuela",
                "russia", "china", "terrorist", "drug_trafficker"
            ],
            "eu_sanctions": [
                "belarus", "myanmar", "afghanistan", "terrorist",
                "weapons", "nuclear"
            ],
            "un_sanctions": [
                "terrorist", "al_qaeda", "isis", "taliban",
                "weapons_proliferation", "nuclear"
            ]
        }
    
    def _initialize_pep_indicators(self) -> Dict[str, List[str]]:
        """初始化政治敏感人物指标"""
        return {
            "heads_of_state": [
                "president", "prime minister", "king", "queen",
                "emperor", "sultan", "ruler"
            ],
            "government_officials": [
                "minister", "secretary", "director", "commissioner",
                "governor", "mayor", "senator", "congressman"
            ],
            "military_officials": [
                "general", "admiral", "colonel", "commander",
                "military", "defense", "security"
            ],
            "judicial_officials": [
                "judge", "prosecutor", "attorney general",
                "supreme court", "court", "justice"
            ]
        }
    
    def perform_kyc_verification(self, customer_data: Dict, documents: List[Dict]) -> KYCRecord:
        """执行KYC验证"""
        try:
            logger.info("开始KYC验证")
            
            # 验证身份文档
            identity_verification = self._verify_identity_documents(documents)
            
            # 验证地址文档
            address_verification = self._verify_address_documents(documents)
            
            # 验证收入文档
            income_verification = self._verify_income_documents(documents)
            
            # 评估风险
            risk_assessment = self._assess_customer_risk(customer_data, documents)
            
            # 检查制裁名单
            sanctions_check = self._check_sanctions_lists(customer_data)
            
            # 检查政治敏感人物
            pep_check = self._check_pep_indicators(customer_data)
            
            # 确定验证状态
            verification_status = self._determine_verification_status(
                identity_verification, address_verification, income_verification,
                risk_assessment, sanctions_check, pep_check
            )
            
            # 确定验证方法
            verification_method = self._determine_verification_method(risk_assessment)
            
            # 创建KYC记录
            kyc_record = KYCRecord(
                kyc_id=f"kyc_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                customer_id=customer_data.get("customer_id", "unknown"),
                verification_status=verification_status,
                verification_method=verification_method,
                risk_level=risk_assessment["risk_level"],
                documents_verified=self._extract_document_info(documents),
                verification_date=datetime.now(),
                expiry_date=datetime.now() + timedelta(days=self._get_verification_period(risk_assessment)),
                review_frequency=self._get_review_frequency(risk_assessment),
                notes=self._generate_verification_notes(identity_verification, address_verification, income_verification)
            )
            
            logger.info(f"KYC验证完成，状态: {verification_status.value}")
            return kyc_record
            
        except Exception as e:
            logger.error(f"KYC验证失败: {str(e)}")
            raise
    
    def _verify_identity_documents(self, documents: List[Dict]) -> Dict[str, Any]:
        """验证身份文档"""
        verification_results = []
        
        for document in documents:
            doc_type = document.get("type", "").lower()
            if doc_type in ["passport", "driver_license", "national_id"]:
                result = self._verify_document(document)
                verification_results.append(result)
        
        # 计算验证评分
        valid_documents = len([r for r in verification_results if r["is_valid"]])
        total_documents = len(verification_results)
        verification_score = (valid_documents / total_documents * 100) if total_documents > 0 else 0
        
        return {
            "verification_score": verification_score,
            "valid_documents": valid_documents,
            "total_documents": total_documents,
            "verification_results": verification_results,
            "status": "passed" if verification_score >= 70 else "failed"
        }
    
    def _verify_address_documents(self, documents: List[Dict]) -> Dict[str, Any]:
        """验证地址文档"""
        verification_results = []
        
        for document in documents:
            doc_type = document.get("type", "").lower()
            if doc_type in ["utility_bill", "bank_statement"]:
                result = self._verify_document(document)
                verification_results.append(result)
        
        # 计算验证评分
        valid_documents = len([r for r in verification_results if r["is_valid"]])
        total_documents = len(verification_results)
        verification_score = (valid_documents / total_documents * 100) if total_documents > 0 else 0
        
        return {
            "verification_score": verification_score,
            "valid_documents": valid_documents,
            "total_documents": total_documents,
            "verification_results": verification_results,
            "status": "passed" if verification_score >= 50 else "failed"
        }
    
    def _verify_income_documents(self, documents: List[Dict]) -> Dict[str, Any]:
        """验证收入文档"""
        verification_results = []
        
        for document in documents:
            doc_type = document.get("type", "").lower()
            if doc_type in ["bank_statement", "pay_slip", "tax_return"]:
                result = self._verify_document(document)
                verification_results.append(result)
        
        # 计算验证评分
        valid_documents = len([r for r in verification_results if r["is_valid"]])
        total_documents = len(verification_results)
        verification_score = (valid_documents / total_documents * 100) if total_documents > 0 else 0
        
        return {
            "verification_score": verification_score,
            "valid_documents": valid_documents,
            "total_documents": total_documents,
            "verification_results": verification_results,
            "status": "passed" if verification_score >= 50 else "failed"
        }
    
    def _verify_document(self, document: Dict) -> Dict[str, Any]:
        """验证单个文档"""
        doc_type = document.get("type", "").lower()
        doc_number = document.get("number", "")
        issue_date = document.get("issue_date")
        expiry_date = document.get("expiry_date")
        
        # 检查文档类型模式
        patterns = self.document_patterns.get(doc_type, {}).get("patterns", [])
        pattern_match = any(re.search(pattern, doc_number, re.IGNORECASE) for pattern in patterns)
        
        # 检查有效期
        is_expired = False
        if expiry_date:
            try:
                expiry = datetime.strptime(expiry_date, "%Y-%m-%d")
                is_expired = expiry < datetime.now()
            except:
                is_expired = True
        
        # 计算验证评分
        confidence_score = 0.0
        issues = []
        
        if pattern_match:
            confidence_score += 40
        else:
            issues.append("文档号格式不正确")
        
        if not is_expired:
            confidence_score += 30
        else:
            issues.append("文档已过期")
        
        if issue_date:
            confidence_score += 20
        else:
            issues.append("缺少签发日期")
        
        if expiry_date:
            confidence_score += 10
        else:
            issues.append("缺少有效期")
        
        return {
            "document_type": doc_type,
            "is_valid": confidence_score >= 70 and not is_expired,
            "confidence_score": confidence_score,
            "verification_details": {
                "pattern_match": pattern_match,
                "is_expired": is_expired,
                "has_issue_date": bool(issue_date),
                "has_expiry_date": bool(expiry_date)
            },
            "issues": issues
        }
    
    def _assess_customer_risk(self, customer_data: Dict, documents: List[Dict]) -> Dict[str, Any]:
        """评估客户风险"""
        risk_factors = []
        risk_score = 0
        
        # 检查客户类型
        customer_type = customer_data.get("type", "").lower()
        if "pep" in customer_type or "politically_exposed" in customer_type:
            risk_factors.append("政治敏感人物")
            risk_score += 3
        elif "business" in customer_type:
            risk_factors.append("商业客户")
            risk_score += 1
        
        # 检查地理位置
        country = customer_data.get("country", "").lower()
        high_risk_countries = ["iran", "north korea", "syria", "cuba"]
        if any(risk_country in country for risk_country in high_risk_countries):
            risk_factors.append("高风险国家")
            risk_score += 3
        
        # 检查业务性质
        business_nature = customer_data.get("business_nature", "").lower()
        if "cash" in business_nature:
            risk_factors.append("现金密集型业务")
            risk_score += 2
        
        # 检查文档质量
        document_issues = self._assess_document_quality(documents)
        if document_issues:
            risk_factors.append("文档质量问题")
            risk_score += 1
        
        # 确定风险级别
        if risk_score >= 5:
            risk_level = RiskLevel.CRITICAL
        elif risk_score >= 3:
            risk_level = RiskLevel.HIGH
        elif risk_score >= 1:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW
        
        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "risk_factors": risk_factors,
            "document_issues": document_issues
        }
    
    def _assess_document_quality(self, documents: List[Dict]) -> List[str]:
        """评估文档质量"""
        issues = []
        
        for document in documents:
            doc_type = document.get("type", "").lower()
            if not document.get("number"):
                issues.append(f"{doc_type}缺少文档号")
            if not document.get("issue_date"):
                issues.append(f"{doc_type}缺少签发日期")
            if not document.get("expiry_date"):
                issues.append(f"{doc_type}缺少有效期")
        
        return issues
    
    def _check_sanctions_lists(self, customer_data: Dict) -> Dict[str, Any]:
        """检查制裁名单"""
        customer_name = customer_data.get("name", "").lower()
        sanctions_matches = []
        
        for list_name, sanctions in self.sanctions_lists.items():
            for sanction in sanctions:
                if sanction.lower() in customer_name:
                    sanctions_matches.append({
                        "list": list_name,
                        "match": sanction
                    })
        
        return {
            "has_matches": len(sanctions_matches) > 0,
            "matches": sanctions_matches,
            "risk_level": "critical" if sanctions_matches else "low"
        }
    
    def _check_pep_indicators(self, customer_data: Dict) -> Dict[str, Any]:
        """检查政治敏感人物指标"""
        customer_name = customer_data.get("name", "").lower()
        customer_title = customer_data.get("title", "").lower()
        pep_matches = []
        
        for category, indicators in self.pep_indicators.items():
            for indicator in indicators:
                if indicator.lower() in customer_name or indicator.lower() in customer_title:
                    pep_matches.append({
                        "category": category,
                        "indicator": indicator
                    })
        
        return {
            "has_matches": len(pep_matches) > 0,
            "matches": pep_matches,
            "risk_level": "critical" if pep_matches else "low"
        }
    
    def _determine_verification_status(self, identity_verification: Dict, address_verification: Dict,
                                     income_verification: Dict, risk_assessment: Dict,
                                     sanctions_check: Dict, pep_check: Dict) -> KYCStatus:
        """确定验证状态"""
        # 检查制裁名单匹配
        if sanctions_check["has_matches"]:
            return KYCStatus.FAILED
        
        # 检查身份验证
        if identity_verification["status"] != "passed":
            return KYCStatus.FAILED
        
        # 检查高风险客户
        if risk_assessment["risk_level"] == RiskLevel.CRITICAL:
            return KYCStatus.UNDER_REVIEW
        
        # 检查政治敏感人物
        if pep_check["has_matches"]:
            return KYCStatus.UNDER_REVIEW
        
        # 检查地址和收入验证
        if address_verification["status"] == "passed" and income_verification["status"] == "passed":
            return KYCStatus.VERIFIED
        elif address_verification["status"] == "passed" or income_verification["status"] == "passed":
            return KYCStatus.PENDING
        else:
            return KYCStatus.FAILED
    
    def _determine_verification_method(self, risk_assessment: Dict) -> VerificationMethod:
        """确定验证方法"""
        risk_level = risk_assessment["risk_level"]
        
        if risk_level == RiskLevel.CRITICAL:
            return VerificationMethod.THIRD_PARTY_VERIFICATION
        elif risk_level == RiskLevel.HIGH:
            return VerificationMethod.BIOMETRIC_VERIFICATION
        elif risk_level == RiskLevel.MEDIUM:
            return VerificationMethod.DATABASE_VERIFICATION
        else:
            return VerificationMethod.DOCUMENT_VERIFICATION
    
    def _extract_document_info(self, documents: List[Dict]) -> List[DocumentInfo]:
        """提取文档信息"""
        document_info = []
        
        for document in documents:
            doc_info = DocumentInfo(
                document_type=document.get("type", ""),
                document_number=document.get("number", ""),
                issue_date=datetime.strptime(document.get("issue_date", ""), "%Y-%m-%d") if document.get("issue_date") else None,
                expiry_date=datetime.strptime(document.get("expiry_date", ""), "%Y-%m-%d") if document.get("expiry_date") else None,
                issuing_authority=document.get("issuing_authority"),
                country=document.get("country")
            )
            document_info.append(doc_info)
        
        return document_info
    
    def _get_verification_period(self, risk_assessment: Dict) -> int:
        """获取验证期限"""
        risk_level = risk_assessment["risk_level"]
        
        if risk_level == RiskLevel.CRITICAL:
            return 30  # 30天
        elif risk_level == RiskLevel.HIGH:
            return 90  # 90天
        elif risk_level == RiskLevel.MEDIUM:
            return 180  # 180天
        else:
            return 365  # 365天
    
    def _get_review_frequency(self, risk_assessment: Dict) -> int:
        """获取审查频率"""
        risk_level = risk_assessment["risk_level"]
        
        if risk_level == RiskLevel.CRITICAL:
            return 30  # 30天
        elif risk_level == RiskLevel.HIGH:
            return 90  # 90天
        elif risk_level == RiskLevel.MEDIUM:
            return 180  # 180天
        else:
            return 365  # 365天
    
    def _generate_verification_notes(self, identity_verification: Dict, address_verification: Dict,
                                   income_verification: Dict) -> str:
        """生成验证备注"""
        notes = []
        
        if identity_verification["status"] == "passed":
            notes.append("身份验证通过")
        else:
            notes.append("身份验证未通过")
        
        if address_verification["status"] == "passed":
            notes.append("地址验证通过")
        else:
            notes.append("地址验证未通过")
        
        if income_verification["status"] == "passed":
            notes.append("收入验证通过")
        else:
            notes.append("收入验证未通过")
        
        return "; ".join(notes)
    
    def update_kyc_record(self, kyc_record: KYCRecord, new_documents: List[Dict]) -> KYCRecord:
        """更新KYC记录"""
        try:
            logger.info("开始更新KYC记录")
            
            # 重新验证文档
            identity_verification = self._verify_identity_documents(new_documents)
            address_verification = self._verify_address_documents(new_documents)
            income_verification = self._verify_income_documents(new_documents)
            
            # 更新验证状态
            if identity_verification["status"] == "passed" and address_verification["status"] == "passed":
                kyc_record.verification_status = KYCStatus.VERIFIED
            elif identity_verification["status"] == "passed" or address_verification["status"] == "passed":
                kyc_record.verification_status = KYCStatus.PENDING
            else:
                kyc_record.verification_status = KYCStatus.FAILED
            
            # 更新文档信息
            kyc_record.documents_verified = self._extract_document_info(new_documents)
            kyc_record.verification_date = datetime.now()
            
            logger.info(f"KYC记录更新完成，新状态: {kyc_record.verification_status.value}")
            return kyc_record
            
        except Exception as e:
            logger.error(f"KYC记录更新失败: {str(e)}")
            raise
    
    def generate_kyc_report(self, kyc_record: KYCRecord) -> Dict[str, Any]:
        """生成KYC报告"""
        return {
            "report_type": "KYC Verification Report",
            "generated_at": datetime.now(),
            "kyc_summary": {
                "kyc_id": kyc_record.kyc_id,
                "customer_id": kyc_record.customer_id,
                "verification_status": kyc_record.verification_status.value,
                "risk_level": kyc_record.risk_level.value,
                "verification_method": kyc_record.verification_method.value,
                "verification_date": kyc_record.verification_date,
                "expiry_date": kyc_record.expiry_date
            },
            "document_verification": {
                "total_documents": len(kyc_record.documents_verified),
                "document_types": [doc.document_type for doc in kyc_record.documents_verified]
            },
            "risk_assessment": {
                "risk_level": kyc_record.risk_level.value,
                "review_frequency": kyc_record.review_frequency
            },
            "recommendations": self._generate_kyc_recommendations(kyc_record),
            "next_steps": [
                "定期审查客户信息",
                "监控客户活动",
                "更新风险评估",
                "保持文档更新"
            ]
        }
    
    def _generate_kyc_recommendations(self, kyc_record: KYCRecord) -> List[str]:
        """生成KYC建议"""
        recommendations = []
        
        if kyc_record.verification_status == KYCStatus.FAILED:
            recommendations.append("重新收集和验证客户文档")
            recommendations.append("加强客户尽职调查")
        
        if kyc_record.risk_level == RiskLevel.CRITICAL:
            recommendations.append("实施最高级别监控")
            recommendations.append("定期审查客户活动")
        
        if kyc_record.risk_level == RiskLevel.HIGH:
            recommendations.append("加强客户监控")
            recommendations.append("增加审查频率")
        
        if kyc_record.verification_status == KYCStatus.PENDING:
            recommendations.append("收集缺失的文档")
            recommendations.append("完成验证流程")
        
        return recommendations
