"""
金融行业合规服务
实现金融行业特定的合规检查功能，包括PCI DSS合规、反洗钱检测、客户身份识别等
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

class PCIComplianceLevel(Enum):
    """PCI合规级别"""
    COMPLIANT = "compliant"
    MINOR_VIOLATION = "minor_violation"
    MAJOR_VIOLATION = "major_violation"
    CRITICAL_VIOLATION = "critical_violation"

class AMLRiskLevel(Enum):
    """反洗钱风险级别"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class KYCStatus(Enum):
    """客户身份识别状态"""
    VERIFIED = "verified"
    PENDING = "pending"
    FAILED = "failed"
    EXPIRED = "expired"

@dataclass
class PCIViolation:
    """PCI违规记录"""
    violation_id: str
    requirement_id: str
    requirement_name: str
    severity: str
    description: str
    location: str
    remediation: str
    timestamp: datetime

@dataclass
class AMLAlert:
    """反洗钱告警"""
    alert_id: str
    alert_type: str
    risk_score: float
    description: str
    suspicious_activities: List[str]
    customer_id: Optional[str] = None
    transaction_amount: Optional[float] = None
    timestamp: datetime = None

@dataclass
class KYCRecord:
    """客户身份识别记录"""
    kyc_id: str
    customer_id: str
    verification_status: KYCStatus
    verification_method: str
    documents_verified: List[str]
    risk_assessment: str
    verification_date: datetime
    expiry_date: Optional[datetime] = None

class FinancialComplianceService:
    """金融合规服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.compliance_service = ComplianceService(db)
        self.pci_requirements = self._initialize_pci_requirements()
        self.aml_patterns = self._initialize_aml_patterns()
        self.kyc_requirements = self._initialize_kyc_requirements()
        self.financial_data_patterns = self._initialize_financial_data_patterns()
    
    def _initialize_pci_requirements(self) -> Dict[str, Dict]:
        """初始化PCI DSS要求"""
        return {
            "pci_1": {
                "name": "安装和维护防火墙配置",
                "description": "保护持卡人数据环境",
                "requirements": [
                    "建立防火墙和路由器配置标准",
                    "禁止直接公共访问",
                    "安装个人防火墙软件",
                    "记录防火墙规则"
                ],
                "severity": "critical"
            },
            "pci_2": {
                "name": "不使用供应商提供的默认密码",
                "description": "保护系统密码和安全性",
                "requirements": [
                    "更改所有默认密码",
                    "使用强密码策略",
                    "禁用不必要的默认账户",
                    "定期更改密码"
                ],
                "severity": "critical"
            },
            "pci_3": {
                "name": "保护存储的持卡人数据",
                "description": "保护持卡人数据存储",
                "requirements": [
                    "限制持卡人数据存储",
                    "加密存储的持卡人数据",
                    "保护加密密钥",
                    "记录数据访问"
                ],
                "severity": "critical"
            },
            "pci_4": {
                "name": "加密持卡人数据传输",
                "description": "保护持卡人数据传输",
                "requirements": [
                    "使用强加密传输",
                    "验证传输完整性",
                    "记录传输日志",
                    "保护传输密钥"
                ],
                "severity": "critical"
            },
            "pci_5": {
                "name": "使用防病毒软件",
                "description": "保护系统免受恶意软件",
                "requirements": [
                    "部署防病毒软件",
                    "保持防病毒软件更新",
                    "定期扫描系统",
                    "记录防病毒活动"
                ],
                "severity": "high"
            },
            "pci_6": {
                "name": "开发安全的系统和应用程序",
                "description": "确保应用程序安全",
                "requirements": [
                    "遵循安全编码实践",
                    "实施安全测试",
                    "修复安全漏洞",
                    "记录安全开发过程"
                ],
                "severity": "high"
            }
        }
    
    def _initialize_aml_patterns(self) -> Dict[str, Dict]:
        """初始化反洗钱模式"""
        return {
            "suspicious_transactions": {
                "patterns": [
                    r"\b\d{4}-\d{4}-\d{4}-\d{4}\b",  # 信用卡号
                    r"\b\d{16}\b",  # 16位数字
                    r"\bCash\s*Deposit\s*:\s*\$[\d,]+\.?\d*\b",  # 现金存款
                    r"\bWire\s*Transfer\s*:\s*\$[\d,]+\.?\d*\b",  # 电汇
                    r"\bInternational\s*Transfer\b"  # 国际转账
                ],
                "risk_factors": ["high_amount", "international", "cash", "unusual_pattern"],
                "threshold_amount": 10000.0
            },
            "structuring_activities": {
                "patterns": [
                    r"\bMultiple\s*Deposits\b",
                    r"\bFrequent\s*Transactions\b",
                    r"\bRound\s*Amounts\b",
                    r"\bSame\s*Day\s*Transactions\b"
                ],
                "risk_factors": ["structuring", "frequent", "round_amounts"],
                "threshold_count": 5
            },
            "high_risk_customers": {
                "patterns": [
                    r"\bPEP\b",  # 政治敏感人物
                    r"\bHigh\s*Risk\s*Country\b",
                    r"\bSanctioned\s*Entity\b",
                    r"\bShell\s*Company\b"
                ],
                "risk_factors": ["pep", "high_risk_country", "sanctioned"],
                "risk_level": "high"
            }
        }
    
    def _initialize_kyc_requirements(self) -> Dict[str, Dict]:
        """初始化KYC要求"""
        return {
            "identity_verification": {
                "requirements": [
                    "政府颁发的身份证件",
                    "地址证明文件",
                    "收入证明文件",
                    "职业证明文件"
                ],
                "verification_methods": [
                    "文档验证",
                    "生物识别验证",
                    "数据库验证",
                    "第三方验证"
                ]
            },
            "risk_assessment": {
                "factors": [
                    "客户类型",
                    "地理位置",
                    "业务性质",
                    "交易模式",
                    "资金来源"
                ],
                "risk_levels": ["low", "medium", "high", "critical"]
            },
            "ongoing_monitoring": {
                "requirements": [
                    "定期审查客户信息",
                    "监控交易活动",
                    "更新风险评级",
                    "记录监控活动"
                ],
                "review_frequency": {
                    "low_risk": 365,  # 天
                    "medium_risk": 180,
                    "high_risk": 90,
                    "critical_risk": 30
                }
            }
        }
    
    def _initialize_financial_data_patterns(self) -> Dict[str, Dict]:
        """初始化金融数据模式"""
        return {
            "credit_card": {
                "patterns": [
                    r"\b\d{4}-\d{4}-\d{4}-\d{4}\b",  # 信用卡号
                    r"\b\d{16}\b",  # 16位数字
                    r"\bVisa\b", r"\bMasterCard\b", r"\bAmerican\s*Express\b"
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
            },
            "bank_account": {
                "patterns": [
                    r"\bAccount\s*Number\s*:\s*\d+\b",
                    r"\bRouting\s*Number\s*:\s*\d{9}\b",
                    r"\bIBAN\s*:\s*[A-Z]{2}\d{2}[A-Z0-9]+\b"
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
            },
            "ssn": {
                "patterns": [
                    r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
                    r"\bSocial\s*Security\s*Number\b"
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
            },
            "financial_transaction": {
                "patterns": [
                    r"\bTransaction\s*Amount\s*:\s*\$[\d,]+\.?\d*\b",
                    r"\bBalance\s*:\s*\$[\d,]+\.?\d*\b",
                    r"\bTransfer\s*:\s*\$[\d,]+\.?\d*\b"
                ],
                "sensitivity": 4,
                "protection_required": "access_control"
            }
        }
    
    def analyze_pci_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """分析PCI DSS合规性"""
        try:
            logger.info("开始PCI DSS合规分析")
            
            # 检测金融数据
            financial_data = self._detect_financial_data(document_content)
            
            # 检查PCI要求
            pci_violations = self._check_pci_requirements(document_content, financial_data)
            
            # 评估安全措施
            security_assessment = self._assess_pci_security_measures(document_content)
            
            # 计算合规评分
            compliance_score = self._calculate_pci_compliance_score(pci_violations, security_assessment)
            
            # 生成合规报告
            compliance_report = {
                "analysis_id": f"pci_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "analysis_time": datetime.now(),
                "compliance_level": self._determine_pci_compliance_level(compliance_score),
                "compliance_score": compliance_score,
                "pci_violations": [violation.__dict__ for violation in pci_violations],
                "financial_data_found": financial_data,
                "security_assessment": security_assessment,
                "recommendations": self._generate_pci_recommendations(pci_violations, security_assessment),
                "risk_level": self._assess_pci_risk_level(pci_violations),
                "compliance_status": "compliant" if compliance_score >= 80 else "non_compliant"
            }
            
            logger.info(f"PCI DSS合规分析完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"PCI DSS合规分析失败: {str(e)}")
            raise
    
    def _detect_financial_data(self, content: str) -> List[Dict[str, Any]]:
        """检测金融数据"""
        detected_data = []
        
        for data_type, config in self.financial_data_patterns.items():
            for pattern in config["patterns"]:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    detected_data.append({
                        "type": data_type,
                        "content": match.group(),
                        "position": match.span(),
                        "sensitivity": config["sensitivity"],
                        "protection_required": config["protection_required"],
                        "context": content[max(0, match.start()-50):match.end()+50]
                    })
        
        return detected_data
    
    def _check_pci_requirements(self, content: str, financial_data: List[Dict]) -> List[PCIViolation]:
        """检查PCI要求"""
        violations = []
        
        for req_id, requirement in self.pci_requirements.items():
            # 检查要求指标
            indicators_found = self._check_requirement_indicators(content, requirement["requirements"])
            
            # 如果指标不足，记录违规
            if len(indicators_found) < len(requirement["requirements"]) * 0.5:
                violations.append(PCIViolation(
                    violation_id=f"pci_violation_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    requirement_id=req_id,
                    requirement_name=requirement["name"],
                    severity=requirement["severity"],
                    description=f"缺乏{requirement['name']}相关措施",
                    location="文档整体",
                    remediation=self._generate_remediation_advice(req_id),
                    timestamp=datetime.now()
                ))
        
        return violations
    
    def _check_requirement_indicators(self, content: str, requirements: List[str]) -> List[str]:
        """检查要求指标"""
        found_indicators = []
        content_lower = content.lower()
        
        for requirement in requirements:
            # 简化的关键词匹配
            if any(keyword in content_lower for keyword in requirement.lower().split()):
                found_indicators.append(requirement)
        
        return found_indicators
    
    def _assess_pci_security_measures(self, content: str) -> Dict[str, Any]:
        """评估PCI安全措施"""
        security_measures = {
            "firewall": self._check_firewall_measures(content),
            "encryption": self._check_encryption_measures(content),
            "access_control": self._check_access_control_measures(content),
            "monitoring": self._check_monitoring_measures(content),
            "vulnerability_management": self._check_vulnerability_management(content)
        }
        
        # 计算安全措施评分
        total_score = sum(security_measures.values())
        max_score = len(security_measures) * 100
        security_score = (total_score / max_score) * 100 if max_score > 0 else 0
        
        return {
            "security_score": security_score,
            "security_measures": security_measures,
            "overall_status": "adequate" if security_score >= 70 else "inadequate"
        }
    
    def _check_firewall_measures(self, content: str) -> int:
        """检查防火墙措施"""
        firewall_indicators = [
            "firewall", "network security", "access control", "routing"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in firewall_indicators if indicator in content_lower]) * 25
    
    def _check_encryption_measures(self, content: str) -> int:
        """检查加密措施"""
        encryption_indicators = [
            "encryption", "ssl", "tls", "cryptography", "secure transmission"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in encryption_indicators if indicator in content_lower]) * 25
    
    def _check_access_control_measures(self, content: str) -> int:
        """检查访问控制措施"""
        access_indicators = [
            "access control", "authentication", "authorization", "user management"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in access_indicators if indicator in content_lower]) * 25
    
    def _check_monitoring_measures(self, content: str) -> int:
        """检查监控措施"""
        monitoring_indicators = [
            "monitoring", "logging", "audit", "surveillance", "detection"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in monitoring_indicators if indicator in content_lower]) * 25
    
    def _check_vulnerability_management(self, content: str) -> int:
        """检查漏洞管理"""
        vulnerability_indicators = [
            "vulnerability", "patch", "update", "security testing", "penetration"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in vulnerability_indicators if indicator in content_lower]) * 25
    
    def _calculate_pci_compliance_score(self, violations: List[PCIViolation], security_assessment: Dict) -> float:
        """计算PCI合规评分"""
        base_score = 100.0
        
        # 根据违规严重程度扣分
        for violation in violations:
            if violation.severity == "critical":
                base_score -= 25
            elif violation.severity == "high":
                base_score -= 15
            elif violation.severity == "medium":
                base_score -= 10
            elif violation.severity == "low":
                base_score -= 5
        
        # 根据安全措施评分调整
        security_score = security_assessment.get("security_score", 0)
        base_score = (base_score + security_score) / 2
        
        return max(0.0, min(100.0, base_score))
    
    def _determine_pci_compliance_level(self, score: float) -> str:
        """确定PCI合规级别"""
        if score >= 90:
            return PCIComplianceLevel.COMPLIANT.value
        elif score >= 70:
            return PCIComplianceLevel.MINOR_VIOLATION.value
        elif score >= 50:
            return PCIComplianceLevel.MAJOR_VIOLATION.value
        else:
            return PCIComplianceLevel.CRITICAL_VIOLATION.value
    
    def _assess_pci_risk_level(self, violations: List[PCIViolation]) -> str:
        """评估PCI风险级别"""
        critical_violations = len([v for v in violations if v.severity == "critical"])
        high_violations = len([v for v in violations if v.severity == "high"])
        
        if critical_violations > 0:
            return "critical"
        elif high_violations > 2:
            return "high"
        elif high_violations > 0:
            return "medium"
        else:
            return "low"
    
    def _generate_remediation_advice(self, requirement_id: str) -> str:
        """生成修复建议"""
        remediation_advice = {
            "pci_1": "实施防火墙配置标准，禁止直接公共访问",
            "pci_2": "更改所有默认密码，实施强密码策略",
            "pci_3": "加密存储的持卡人数据，保护加密密钥",
            "pci_4": "使用强加密传输，验证传输完整性",
            "pci_5": "部署防病毒软件，保持软件更新",
            "pci_6": "遵循安全编码实践，实施安全测试"
        }
        return remediation_advice.get(requirement_id, "实施相应的安全措施")
    
    def _generate_pci_recommendations(self, violations: List[PCIViolation], security_assessment: Dict) -> List[str]:
        """生成PCI建议"""
        recommendations = []
        
        # 基于违规生成建议
        for violation in violations:
            recommendations.append(violation.remediation)
        
        # 基于安全评估生成建议
        if security_assessment.get("overall_status") == "inadequate":
            recommendations.append("加强整体安全措施")
            recommendations.append("实施全面的安全监控")
        
        return list(set(recommendations))  # 去重
    
    def detect_aml_activities(self, transaction_data: List[Dict], customer_data: Dict = None) -> List[AMLAlert]:
        """检测反洗钱活动"""
        try:
            logger.info("开始反洗钱检测")
            
            alerts = []
            
            # 检测可疑交易
            suspicious_transactions = self._detect_suspicious_transactions(transaction_data)
            if suspicious_transactions:
                alerts.append(AMLAlert(
                    alert_id=f"aml_alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    alert_type="suspicious_transaction",
                    risk_score=8.5,
                    description="检测到可疑交易模式",
                    suspicious_activities=suspicious_transactions,
                    customer_id=customer_data.get("customer_id") if customer_data else None,
                    timestamp=datetime.now()
                ))
            
            # 检测结构化活动
            structuring_activities = self._detect_structuring_activities(transaction_data)
            if structuring_activities:
                alerts.append(AMLAlert(
                    alert_id=f"aml_structuring_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    alert_type="structuring",
                    risk_score=7.0,
                    description="检测到结构化活动",
                    suspicious_activities=structuring_activities,
                    customer_id=customer_data.get("customer_id") if customer_data else None,
                    timestamp=datetime.now()
                ))
            
            # 检测高风险客户
            if customer_data:
                high_risk_indicators = self._detect_high_risk_customer(customer_data)
                if high_risk_indicators:
                    alerts.append(AMLAlert(
                        alert_id=f"aml_high_risk_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        alert_type="high_risk_customer",
                        risk_score=9.0,
                        description="检测到高风险客户指标",
                        suspicious_activities=high_risk_indicators,
                        customer_id=customer_data.get("customer_id"),
                        timestamp=datetime.now()
                    ))
            
            logger.info(f"反洗钱检测完成，发现 {len(alerts)} 个告警")
            return alerts
            
        except Exception as e:
            logger.error(f"反洗钱检测失败: {str(e)}")
            raise
    
    def _detect_suspicious_transactions(self, transaction_data: List[Dict]) -> List[str]:
        """检测可疑交易"""
        suspicious_activities = []
        
        for transaction in transaction_data:
            amount = transaction.get("amount", 0)
            transaction_type = transaction.get("type", "")
            
            # 检查大额交易
            if amount > 10000:
                suspicious_activities.append(f"大额交易: ${amount}")
            
            # 检查现金交易
            if "cash" in transaction_type.lower():
                suspicious_activities.append(f"现金交易: {transaction_type}")
            
            # 检查国际交易
            if "international" in transaction_type.lower():
                suspicious_activities.append(f"国际交易: {transaction_type}")
        
        return suspicious_activities
    
    def _detect_structuring_activities(self, transaction_data: List[Dict]) -> List[str]:
        """检测结构化活动"""
        structuring_activities = []
        
        # 检查同日多次交易
        same_day_transactions = {}
        for transaction in transaction_data:
            date = transaction.get("date", "")
            if date in same_day_transactions:
                same_day_transactions[date] += 1
            else:
                same_day_transactions[date] = 1
        
        for date, count in same_day_transactions.items():
            if count >= 5:
                structuring_activities.append(f"同日多次交易: {count}次")
        
        return structuring_activities
    
    def _detect_high_risk_customer(self, customer_data: Dict) -> List[str]:
        """检测高风险客户"""
        high_risk_indicators = []
        
        # 检查客户类型
        customer_type = customer_data.get("type", "")
        if "pep" in customer_type.lower():
            high_risk_indicators.append("政治敏感人物")
        
        # 检查地理位置
        country = customer_data.get("country", "")
        high_risk_countries = ["iran", "north korea", "syria"]
        if any(risk_country in country.lower() for risk_country in high_risk_countries):
            high_risk_indicators.append("高风险国家")
        
        return high_risk_indicators
    
    def perform_kyc_verification(self, customer_data: Dict, documents: List[Dict]) -> KYCRecord:
        """执行客户身份识别"""
        try:
            logger.info("开始KYC验证")
            
            # 验证身份文档
            verification_status = self._verify_identity_documents(documents)
            
            # 评估风险
            risk_assessment = self._assess_customer_risk(customer_data)
            
            # 确定验证方法
            verification_method = self._determine_verification_method(risk_assessment)
            
            # 创建KYC记录
            kyc_record = KYCRecord(
                kyc_id=f"kyc_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                customer_id=customer_data.get("customer_id", "unknown"),
                verification_status=verification_status,
                verification_method=verification_method,
                documents_verified=[doc.get("type", "") for doc in documents],
                risk_assessment=risk_assessment,
                verification_date=datetime.now(),
                expiry_date=datetime.now() + timedelta(days=365)  # 1年有效期
            )
            
            logger.info(f"KYC验证完成，状态: {verification_status.value}")
            return kyc_record
            
        except Exception as e:
            logger.error(f"KYC验证失败: {str(e)}")
            raise
    
    def _verify_identity_documents(self, documents: List[Dict]) -> KYCStatus:
        """验证身份文档"""
        required_documents = ["passport", "driver_license", "national_id"]
        verified_documents = [doc.get("type", "") for doc in documents]
        
        # 检查是否有足够的身份文档
        if len(set(verified_documents) & set(required_documents)) >= 2:
            return KYCStatus.VERIFIED
        elif len(set(verified_documents) & set(required_documents)) >= 1:
            return KYCStatus.PENDING
        else:
            return KYCStatus.FAILED
    
    def _assess_customer_risk(self, customer_data: Dict) -> str:
        """评估客户风险"""
        risk_factors = 0
        
        # 检查客户类型
        customer_type = customer_data.get("type", "")
        if "pep" in customer_type.lower():
            risk_factors += 3
        elif "business" in customer_type.lower():
            risk_factors += 1
        
        # 检查地理位置
        country = customer_data.get("country", "")
        high_risk_countries = ["iran", "north korea", "syria"]
        if any(risk_country in country.lower() for risk_country in high_risk_countries):
            risk_factors += 3
        
        # 检查业务性质
        business_nature = customer_data.get("business_nature", "")
        if "cash" in business_nature.lower():
            risk_factors += 2
        
        # 确定风险级别
        if risk_factors >= 5:
            return "critical"
        elif risk_factors >= 3:
            return "high"
        elif risk_factors >= 1:
            return "medium"
        else:
            return "low"
    
    def _determine_verification_method(self, risk_assessment: str) -> str:
        """确定验证方法"""
        verification_methods = {
            "low": "文档验证",
            "medium": "文档验证 + 数据库验证",
            "high": "文档验证 + 数据库验证 + 生物识别",
            "critical": "文档验证 + 数据库验证 + 生物识别 + 第三方验证"
        }
        return verification_methods.get(risk_assessment, "文档验证")
    
    def generate_financial_compliance_report(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """生成金融合规报告"""
        return {
            "report_type": "Financial Compliance Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "pci_compliance_score": analysis_results.get("pci_compliance", {}).get("compliance_score", 0),
                "aml_alerts_count": len(analysis_results.get("aml_alerts", [])),
                "kyc_verification_status": analysis_results.get("kyc_verification", {}).get("verification_status", "unknown"),
                "overall_risk_level": analysis_results.get("overall_risk_level", "unknown")
            },
            "detailed_analysis": analysis_results,
            "recommendations": analysis_results.get("recommendations", []),
            "action_plan": [
                "立即处理严重合规问题",
                "实施建议的安全措施",
                "加强AML监控",
                "完善KYC流程",
                "建立持续合规监控"
            ],
            "compliance_timeline": {
                "immediate_actions": "1-7天",
                "short_term_improvements": "1-3个月",
                "long_term_goals": "6-12个月"
            }
        }
