"""
通用企业合规服务
实现通用企业合规检查功能，包括GDPR合规、个保法合规、网络安全法合规等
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

class ComplianceFramework(Enum):
    """合规框架"""
    GDPR = "gdpr"
    PIPL = "pipl"  # 个保法
    CYBERSECURITY = "cybersecurity"  # 网络安全法
    SOX = "sox"  # 萨班斯法案
    ISO27001 = "iso27001"

class ComplianceLevel(Enum):
    """合规级别"""
    COMPLIANT = "compliant"
    MINOR_VIOLATION = "minor_violation"
    MAJOR_VIOLATION = "major_violation"
    CRITICAL_VIOLATION = "critical_violation"

class DataSubjectRights(Enum):
    """数据主体权利"""
    ACCESS = "access"
    RECTIFICATION = "rectification"
    ERASURE = "erasure"
    PORTABILITY = "portability"
    OBJECTION = "objection"
    RESTRICTION = "restriction"

@dataclass
class ComplianceViolation:
    """合规违规记录"""
    violation_id: str
    framework: ComplianceFramework
    article_id: str
    article_title: str
    severity: str
    description: str
    location: str
    remediation: str
    timestamp: datetime

@dataclass
class DataProcessingActivity:
    """数据处理活动"""
    activity_id: str
    purpose: str
    legal_basis: str
    data_categories: List[str]
    data_subjects: List[str]
    retention_period: int
    security_measures: List[str]
    third_parties: List[str]

class GeneralComplianceService:
    """通用企业合规服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.compliance_service = ComplianceService(db)
        self.gdpr_requirements = self._initialize_gdpr_requirements()
        self.pipl_requirements = self._initialize_pipl_requirements()
        self.cybersecurity_requirements = self._initialize_cybersecurity_requirements()
        self.data_patterns = self._initialize_data_patterns()
        self.privacy_controls = self._initialize_privacy_controls()
    
    def _initialize_gdpr_requirements(self) -> Dict[str, Dict]:
        """初始化GDPR要求"""
        return {
            "article_5": {
                "title": "数据处理原则",
                "description": "确保数据处理符合GDPR原则",
                "requirements": [
                    "合法、公平、透明",
                    "目的限制",
                    "数据最小化",
                    "准确性",
                    "存储限制",
                    "完整性和保密性"
                ],
                "severity": "critical"
            },
            "article_6": {
                "title": "处理的合法性",
                "description": "确保数据处理有合法基础",
                "requirements": [
                    "获得数据主体同意",
                    "履行合同义务",
                    "遵守法律义务",
                    "保护重要利益",
                    "执行公共任务",
                    "追求合法利益"
                ],
                "severity": "critical"
            },
            "article_7": {
                "title": "同意的条件",
                "description": "确保同意符合GDPR要求",
                "requirements": [
                    "明确同意",
                    "具体同意",
                    "知情同意",
                    "可撤销同意",
                    "同意记录"
                ],
                "severity": "high"
            },
            "article_25": {
                "title": "数据保护设计",
                "description": "实施数据保护设计原则",
                "requirements": [
                    "默认数据保护",
                    "隐私设计",
                    "技术措施",
                    "组织措施"
                ],
                "severity": "high"
            },
            "article_32": {
                "title": "处理的安全性",
                "description": "确保处理的安全性",
                "requirements": [
                    "数据加密",
                    "访问控制",
                    "系统安全",
                    "定期测试",
                    "事件响应"
                ],
                "severity": "critical"
            }
        }
    
    def _initialize_pipl_requirements(self) -> Dict[str, Dict]:
        """初始化个保法要求"""
        return {
            "article_5": {
                "title": "个人信息处理原则",
                "description": "确保个人信息处理符合个保法原则",
                "requirements": [
                    "合法、正当、必要",
                    "目的明确",
                    "最小化原则",
                    "公开透明",
                    "准确性",
                    "安全保护"
                ],
                "severity": "critical"
            },
            "article_13": {
                "title": "个人信息处理规则",
                "description": "遵守个人信息处理规则",
                "requirements": [
                    "获得个人同意",
                    "履行合同义务",
                    "遵守法律义务",
                    "保护重要利益",
                    "执行公共任务",
                    "新闻报道"
                ],
                "severity": "critical"
            },
            "article_17": {
                "title": "个人信息处理者的义务",
                "description": "履行个人信息处理者义务",
                "requirements": [
                    "制定处理规则",
                    "实施安全措施",
                    "进行影响评估",
                    "记录处理活动",
                    "培训人员"
                ],
                "severity": "high"
            },
            "article_51": {
                "title": "个人信息保护影响评估",
                "description": "进行个人信息保护影响评估",
                "requirements": [
                    "评估处理风险",
                    "识别保护措施",
                    "记录评估结果",
                    "定期更新评估"
                ],
                "severity": "high"
            }
        }
    
    def _initialize_cybersecurity_requirements(self) -> Dict[str, Dict]:
        """初始化网络安全法要求"""
        return {
            "article_21": {
                "title": "网络安全等级保护",
                "description": "实施网络安全等级保护制度",
                "requirements": [
                    "确定安全等级",
                    "实施保护措施",
                    "定期评估",
                    "安全监测",
                    "事件响应"
                ],
                "severity": "critical"
            },
            "article_22": {
                "title": "关键信息基础设施保护",
                "description": "保护关键信息基础设施",
                "requirements": [
                    "识别关键设施",
                    "实施特殊保护",
                    "安全评估",
                    "应急响应",
                    "国际合作"
                ],
                "severity": "critical"
            },
            "article_24": {
                "title": "网络产品和服务安全",
                "description": "确保网络产品和服务安全",
                "requirements": [
                    "安全认证",
                    "安全检测",
                    "安全评估",
                    "安全监测"
                ],
                "severity": "high"
            },
            "article_25": {
                "title": "网络安全事件应急",
                "description": "建立网络安全事件应急机制",
                "requirements": [
                    "应急预案",
                    "应急响应",
                    "事件报告",
                    "恢复措施"
                ],
                "severity": "high"
            }
        }
    
    def _initialize_data_patterns(self) -> Dict[str, Dict]:
        """初始化数据模式"""
        return {
            "personal_data": {
                "patterns": [
                    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # 邮箱
                    r"\b\d{3}-\d{3}-\d{4}\b",  # 电话号码
                    r"\b\d{4}-\d{2}-\d{2}\b",  # 日期
                    r"\b[A-Za-z\s]+\b"  # 姓名
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "sensitive_data": {
                "patterns": [
                    r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
                    r"\b[A-Z]{2}\d{6}\b",  # 身份证号
                    r"\b\d{18}\b",  # 18位身份证
                    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"  # 邮箱
                ],
                "sensitivity": 4,
                "protection_required": "encryption"
            },
            "financial_data": {
                "patterns": [
                    r"\b\d{4}-\d{4}-\d{4}-\d{4}\b",  # 信用卡号
                    r"\b\d{16}\b",  # 16位数字
                    r"\bAccount\s*Number\s*:?\s*\d+\b"
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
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
    
    def analyze_gdpr_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """分析GDPR合规性"""
        try:
            logger.info("开始GDPR合规分析")
            
            # 检测个人数据
            personal_data = self._detect_personal_data(document_content)
            
            # 检查GDPR要求
            gdpr_violations = self._check_gdpr_requirements(document_content, personal_data)
            
            # 评估隐私保护措施
            privacy_assessment = self._assess_privacy_protection(document_content)
            
            # 计算合规评分
            compliance_score = self._calculate_gdpr_compliance_score(gdpr_violations, privacy_assessment)
            
            # 生成合规报告
            compliance_report = {
                "analysis_id": f"gdpr_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "analysis_time": datetime.now(),
                "compliance_level": self._determine_compliance_level(compliance_score),
                "compliance_score": compliance_score,
                "gdpr_violations": [violation.__dict__ for violation in gdpr_violations],
                "personal_data_found": personal_data,
                "privacy_assessment": privacy_assessment,
                "recommendations": self._generate_gdpr_recommendations(gdpr_violations, privacy_assessment),
                "risk_level": self._assess_gdpr_risk_level(gdpr_violations),
                "compliance_status": "compliant" if compliance_score >= 80 else "non_compliant"
            }
            
            logger.info(f"GDPR合规分析完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"GDPR合规分析失败: {str(e)}")
            raise
    
    def analyze_pipl_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """分析个保法合规性"""
        try:
            logger.info("开始个保法合规分析")
            
            # 检测个人信息
            personal_info = self._detect_personal_info(document_content)
            
            # 检查个保法要求
            pipl_violations = self._check_pipl_requirements(document_content, personal_info)
            
            # 评估保护措施
            protection_assessment = self._assess_protection_measures(document_content)
            
            # 计算合规评分
            compliance_score = self._calculate_pipl_compliance_score(pipl_violations, protection_assessment)
            
            # 生成合规报告
            compliance_report = {
                "analysis_id": f"pipl_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "analysis_time": datetime.now(),
                "compliance_level": self._determine_compliance_level(compliance_score),
                "compliance_score": compliance_score,
                "pipl_violations": [violation.__dict__ for violation in pipl_violations],
                "personal_info_found": personal_info,
                "protection_assessment": protection_assessment,
                "recommendations": self._generate_pipl_recommendations(pipl_violations, protection_assessment),
                "risk_level": self._assess_pipl_risk_level(pipl_violations),
                "compliance_status": "compliant" if compliance_score >= 80 else "non_compliant"
            }
            
            logger.info(f"个保法合规分析完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"个保法合规分析失败: {str(e)}")
            raise
    
    def analyze_cybersecurity_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """分析网络安全法合规性"""
        try:
            logger.info("开始网络安全法合规分析")
            
            # 检测网络数据
            network_data = self._detect_network_data(document_content)
            
            # 检查网络安全法要求
            cybersecurity_violations = self._check_cybersecurity_requirements(document_content, network_data)
            
            # 评估安全措施
            security_assessment = self._assess_security_measures(document_content)
            
            # 计算合规评分
            compliance_score = self._calculate_cybersecurity_compliance_score(cybersecurity_violations, security_assessment)
            
            # 生成合规报告
            compliance_report = {
                "analysis_id": f"cybersecurity_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "analysis_time": datetime.now(),
                "compliance_level": self._determine_compliance_level(compliance_score),
                "compliance_score": compliance_score,
                "cybersecurity_violations": [violation.__dict__ for violation in cybersecurity_violations],
                "network_data_found": network_data,
                "security_assessment": security_assessment,
                "recommendations": self._generate_cybersecurity_recommendations(cybersecurity_violations, security_assessment),
                "risk_level": self._assess_cybersecurity_risk_level(cybersecurity_violations),
                "compliance_status": "compliant" if compliance_score >= 80 else "non_compliant"
            }
            
            logger.info(f"网络安全法合规分析完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"网络安全法合规分析失败: {str(e)}")
            raise
    
    def _detect_personal_data(self, content: str) -> List[Dict[str, Any]]:
        """检测个人数据"""
        detected_data = []
        
        for data_type, config in self.data_patterns.items():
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
    
    def _detect_personal_info(self, content: str) -> List[Dict[str, Any]]:
        """检测个人信息"""
        # 与个人数据检测类似，但针对个保法
        return self._detect_personal_data(content)
    
    def _detect_network_data(self, content: str) -> List[Dict[str, Any]]:
        """检测网络数据"""
        network_patterns = {
            "ip_address": {
                "patterns": [r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "domain_name": {
                "patterns": [r"\b[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"],
                "sensitivity": 2,
                "protection_required": "access_control"
            },
            "network_config": {
                "patterns": [r"\bNetwork\s*Config\b", r"\bFirewall\s*Rules\b"],
                "sensitivity": 4,
                "protection_required": "encryption"
            }
        }
        
        detected_data = []
        for data_type, config in network_patterns.items():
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
    
    def _check_gdpr_requirements(self, content: str, personal_data: List[Dict]) -> List[ComplianceViolation]:
        """检查GDPR要求"""
        violations = []
        
        for req_id, requirement in self.gdpr_requirements.items():
            # 检查要求指标
            indicators_found = self._check_requirement_indicators(content, requirement["requirements"])
            
            # 如果指标不足，记录违规
            if len(indicators_found) < len(requirement["requirements"]) * 0.5:
                violations.append(ComplianceViolation(
                    violation_id=f"gdpr_violation_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    framework=ComplianceFramework.GDPR,
                    article_id=req_id,
                    article_title=requirement["title"],
                    severity=requirement["severity"],
                    description=f"缺乏{requirement['title']}相关措施",
                    location="文档整体",
                    remediation=self._generate_gdpr_remediation_advice(req_id),
                    timestamp=datetime.now()
                ))
        
        return violations
    
    def _check_pipl_requirements(self, content: str, personal_info: List[Dict]) -> List[ComplianceViolation]:
        """检查个保法要求"""
        violations = []
        
        for req_id, requirement in self.pipl_requirements.items():
            # 检查要求指标
            indicators_found = self._check_requirement_indicators(content, requirement["requirements"])
            
            # 如果指标不足，记录违规
            if len(indicators_found) < len(requirement["requirements"]) * 0.5:
                violations.append(ComplianceViolation(
                    violation_id=f"pipl_violation_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    framework=ComplianceFramework.PIPL,
                    article_id=req_id,
                    article_title=requirement["title"],
                    severity=requirement["severity"],
                    description=f"缺乏{requirement['title']}相关措施",
                    location="文档整体",
                    remediation=self._generate_pipl_remediation_advice(req_id),
                    timestamp=datetime.now()
                ))
        
        return violations
    
    def _check_cybersecurity_requirements(self, content: str, network_data: List[Dict]) -> List[ComplianceViolation]:
        """检查网络安全法要求"""
        violations = []
        
        for req_id, requirement in self.cybersecurity_requirements.items():
            # 检查要求指标
            indicators_found = self._check_requirement_indicators(content, requirement["requirements"])
            
            # 如果指标不足，记录违规
            if len(indicators_found) < len(requirement["requirements"]) * 0.5:
                violations.append(ComplianceViolation(
                    violation_id=f"cybersecurity_violation_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    framework=ComplianceFramework.CYBERSECURITY,
                    article_id=req_id,
                    article_title=requirement["title"],
                    severity=requirement["severity"],
                    description=f"缺乏{requirement['title']}相关措施",
                    location="文档整体",
                    remediation=self._generate_cybersecurity_remediation_advice(req_id),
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
    
    def _assess_protection_measures(self, content: str) -> Dict[str, Any]:
        """评估保护措施"""
        # 与隐私保护评估类似
        return self._assess_privacy_protection(content)
    
    def _assess_security_measures(self, content: str) -> Dict[str, Any]:
        """评估安全措施"""
        security_measures = {
            "network_security": self._check_network_security(content),
            "data_protection": self._check_data_protection(content),
            "access_control": self._check_access_control(content),
            "monitoring": self._check_monitoring(content),
            "incident_response": self._check_incident_response(content)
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
    
    def _check_network_security(self, content: str) -> int:
        """检查网络安全"""
        network_indicators = [
            "firewall", "network security", "intrusion detection", "network monitoring"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in network_indicators if indicator in content_lower]) * 25
    
    def _check_data_protection(self, content: str) -> int:
        """检查数据保护"""
        data_protection_indicators = [
            "data encryption", "data backup", "data recovery", "data classification"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in data_protection_indicators if indicator in content_lower]) * 25
    
    def _check_access_control(self, content: str) -> int:
        """检查访问控制"""
        access_control_indicators = [
            "access control", "authentication", "authorization", "user management"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in access_control_indicators if indicator in content_lower]) * 25
    
    def _check_monitoring(self, content: str) -> int:
        """检查监控"""
        monitoring_indicators = [
            "monitoring", "logging", "audit", "surveillance"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in monitoring_indicators if indicator in content_lower]) * 25
    
    def _check_incident_response(self, content: str) -> int:
        """检查事件响应"""
        incident_response_indicators = [
            "incident response", "emergency plan", "disaster recovery", "business continuity"
        ]
        content_lower = content.lower()
        return len([indicator for indicator in incident_response_indicators if indicator in content_lower]) * 25
    
    def _calculate_gdpr_compliance_score(self, violations: List[ComplianceViolation], privacy_assessment: Dict) -> float:
        """计算GDPR合规评分"""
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
        
        # 根据隐私保护评分调整
        privacy_scores = [assessment["score"] for assessment in privacy_assessment.values()]
        avg_privacy_score = sum(privacy_scores) / len(privacy_scores) if privacy_scores else 0
        base_score = (base_score + avg_privacy_score) / 2
        
        return max(0.0, min(100.0, base_score))
    
    def _calculate_pipl_compliance_score(self, violations: List[ComplianceViolation], protection_assessment: Dict) -> float:
        """计算个保法合规评分"""
        # 与GDPR计算类似
        return self._calculate_gdpr_compliance_score(violations, protection_assessment)
    
    def _calculate_cybersecurity_compliance_score(self, violations: List[ComplianceViolation], security_assessment: Dict) -> float:
        """计算网络安全法合规评分"""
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
    
    def _determine_compliance_level(self, score: float) -> str:
        """确定合规级别"""
        if score >= 90:
            return ComplianceLevel.COMPLIANT.value
        elif score >= 70:
            return ComplianceLevel.MINOR_VIOLATION.value
        elif score >= 50:
            return ComplianceLevel.MAJOR_VIOLATION.value
        else:
            return ComplianceLevel.CRITICAL_VIOLATION.value
    
    def _assess_gdpr_risk_level(self, violations: List[ComplianceViolation]) -> str:
        """评估GDPR风险级别"""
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
    
    def _assess_pipl_risk_level(self, violations: List[ComplianceViolation]) -> str:
        """评估个保法风险级别"""
        return self._assess_gdpr_risk_level(violations)
    
    def _assess_cybersecurity_risk_level(self, violations: List[ComplianceViolation]) -> str:
        """评估网络安全法风险级别"""
        return self._assess_gdpr_risk_level(violations)
    
    def _generate_gdpr_remediation_advice(self, article_id: str) -> str:
        """生成GDPR修复建议"""
        remediation_advice = {
            "article_5": "实施数据处理原则，确保合法、公平、透明",
            "article_6": "建立合法的数据处理基础",
            "article_7": "实施明确的同意机制",
            "article_25": "实施数据保护设计原则",
            "article_32": "加强处理安全性措施"
        }
        return remediation_advice.get(article_id, "实施相应的合规措施")
    
    def _generate_pipl_remediation_advice(self, article_id: str) -> str:
        """生成个保法修复建议"""
        remediation_advice = {
            "article_5": "实施个人信息处理原则",
            "article_13": "建立合法的个人信息处理基础",
            "article_17": "履行个人信息处理者义务",
            "article_51": "进行个人信息保护影响评估"
        }
        return remediation_advice.get(article_id, "实施相应的合规措施")
    
    def _generate_cybersecurity_remediation_advice(self, article_id: str) -> str:
        """生成网络安全法修复建议"""
        remediation_advice = {
            "article_21": "实施网络安全等级保护制度",
            "article_22": "保护关键信息基础设施",
            "article_24": "确保网络产品和服务安全",
            "article_25": "建立网络安全事件应急机制"
        }
        return remediation_advice.get(article_id, "实施相应的合规措施")
    
    def _generate_gdpr_recommendations(self, violations: List[ComplianceViolation], privacy_assessment: Dict) -> List[str]:
        """生成GDPR建议"""
        recommendations = []
        
        # 基于违规生成建议
        for violation in violations:
            recommendations.append(violation.remediation)
        
        # 基于隐私评估生成建议
        for control_type, assessment in privacy_assessment.items():
            if assessment["status"] == "inadequate":
                if control_type == "access_controls":
                    recommendations.append("加强访问控制措施")
                elif control_type == "data_encryption":
                    recommendations.append("加强数据加密措施")
                elif control_type == "audit_logging":
                    recommendations.append("建立审计日志系统")
                elif control_type == "consent_management":
                    recommendations.append("建立同意管理系统")
                elif control_type == "data_retention":
                    recommendations.append("建立数据保留机制")
        
        return list(set(recommendations))  # 去重
    
    def _generate_pipl_recommendations(self, violations: List[ComplianceViolation], protection_assessment: Dict) -> List[str]:
        """生成个保法建议"""
        # 与GDPR建议类似
        return self._generate_gdpr_recommendations(violations, protection_assessment)
    
    def _generate_cybersecurity_recommendations(self, violations: List[ComplianceViolation], security_assessment: Dict) -> List[str]:
        """生成网络安全法建议"""
        recommendations = []
        
        # 基于违规生成建议
        for violation in violations:
            recommendations.append(violation.remediation)
        
        # 基于安全评估生成建议
        if security_assessment.get("overall_status") == "inadequate":
            recommendations.append("加强整体安全措施")
            recommendations.append("实施全面的安全监控")
        
        return list(set(recommendations))  # 去重
    
    def generate_general_compliance_report(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """生成通用合规报告"""
        return {
            "report_type": "General Compliance Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "gdpr_score": analysis_results.get("gdpr_compliance", {}).get("compliance_score", 0),
                "pipl_score": analysis_results.get("pipl_compliance", {}).get("compliance_score", 0),
                "cybersecurity_score": analysis_results.get("cybersecurity_compliance", {}).get("compliance_score", 0),
                "overall_risk_level": analysis_results.get("overall_risk_level", "unknown")
            },
            "detailed_analysis": analysis_results,
            "recommendations": analysis_results.get("recommendations", []),
            "action_plan": [
                "立即处理严重合规问题",
                "实施建议的改进措施",
                "建立持续合规监控",
                "定期进行合规性审查",
                "培训相关人员"
            ],
            "compliance_timeline": {
                "immediate_actions": "1-7天",
                "short_term_improvements": "1-3个月",
                "long_term_goals": "6-12个月"
            }
        }
