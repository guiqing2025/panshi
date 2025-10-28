"""
网络安全法合规检查器
专门用于网络安全法合规性检查的模块
"""

import re
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)

class CybersecurityArticle(Enum):
    """网络安全法条款"""
    ARTICLE_21 = "article_21"  # 网络安全等级保护
    ARTICLE_22 = "article_22"  # 关键信息基础设施保护
    ARTICLE_23 = "article_23"  # 关键信息基础设施保护
    ARTICLE_24 = "article_24"  # 网络产品和服务安全
    ARTICLE_25 = "article_25"  # 网络安全事件应急
    ARTICLE_26 = "article_26"  # 网络安全事件应急
    ARTICLE_27 = "article_27"  # 网络安全事件应急
    ARTICLE_28 = "article_28"  # 网络安全事件应急
    ARTICLE_29 = "article_29"  # 网络安全事件应急
    ARTICLE_30 = "article_30"  # 网络安全事件应急
    ARTICLE_31 = "article_31"  # 网络安全事件应急
    ARTICLE_32 = "article_32"  # 网络安全事件应急
    ARTICLE_33 = "article_33"  # 网络安全事件应急
    ARTICLE_34 = "article_34"  # 网络安全事件应急
    ARTICLE_35 = "article_35"  # 网络安全事件应急
    ARTICLE_36 = "article_36"  # 网络安全事件应急
    ARTICLE_37 = "article_37"  # 网络安全事件应急
    ARTICLE_38 = "article_38"  # 网络安全事件应急
    ARTICLE_39 = "article_39"  # 网络安全事件应急
    ARTICLE_40 = "article_40"  # 网络安全事件应急
    ARTICLE_41 = "article_41"  # 网络安全事件应急
    ARTICLE_42 = "article_42"  # 网络安全事件应急
    ARTICLE_43 = "article_43"  # 网络安全事件应急
    ARTICLE_44 = "article_44"  # 网络安全事件应急
    ARTICLE_45 = "article_45"  # 网络安全事件应急
    ARTICLE_46 = "article_46"  # 网络安全事件应急
    ARTICLE_47 = "article_47"  # 网络安全事件应急
    ARTICLE_48 = "article_48"  # 网络安全事件应急
    ARTICLE_49 = "article_49"  # 网络安全事件应急
    ARTICLE_50 = "article_50"  # 网络安全事件应急
    ARTICLE_51 = "article_51"  # 网络安全事件应急
    ARTICLE_52 = "article_52"  # 网络安全事件应急
    ARTICLE_53 = "article_53"  # 网络安全事件应急
    ARTICLE_54 = "article_54"  # 网络安全事件应急
    ARTICLE_55 = "article_55"  # 网络安全事件应急
    ARTICLE_56 = "article_56"  # 网络安全事件应急
    ARTICLE_57 = "article_57"  # 网络安全事件应急
    ARTICLE_58 = "article_58"  # 网络安全事件应急
    ARTICLE_59 = "article_59"  # 网络安全事件应急
    ARTICLE_60 = "article_60"  # 网络安全事件应急
    ARTICLE_61 = "article_61"  # 网络安全事件应急
    ARTICLE_62 = "article_62"  # 网络安全事件应急
    ARTICLE_63 = "article_63"  # 网络安全事件应急
    ARTICLE_64 = "article_64"  # 网络安全事件应急
    ARTICLE_65 = "article_65"  # 网络安全事件应急
    ARTICLE_66 = "article_66"  # 网络安全事件应急
    ARTICLE_67 = "article_67"  # 网络安全事件应急
    ARTICLE_68 = "article_68"  # 网络安全事件应急
    ARTICLE_69 = "article_69"  # 网络安全事件应急
    ARTICLE_70 = "article_70"  # 网络安全事件应急
    ARTICLE_71 = "article_71"  # 网络安全事件应急
    ARTICLE_72 = "article_72"  # 网络安全事件应急
    ARTICLE_73 = "article_73"  # 网络安全事件应急
    ARTICLE_74 = "article_74"  # 网络安全事件应急
    ARTICLE_75 = "article_75"  # 网络安全事件应急
    ARTICLE_76 = "article_76"  # 网络安全事件应急
    ARTICLE_77 = "article_77"  # 网络安全事件应急
    ARTICLE_78 = "article_78"  # 网络安全事件应急
    ARTICLE_79 = "article_79"  # 网络安全事件应急
    ARTICLE_80 = "article_80"  # 网络安全事件应急
    ARTICLE_81 = "article_81"  # 网络安全事件应急
    ARTICLE_82 = "article_82"  # 网络安全事件应急
    ARTICLE_83 = "article_83"  # 网络安全事件应急
    ARTICLE_84 = "article_84"  # 网络安全事件应急
    ARTICLE_85 = "article_85"  # 网络安全事件应急
    ARTICLE_86 = "article_86"  # 网络安全事件应急
    ARTICLE_87 = "article_87"  # 网络安全事件应急
    ARTICLE_88 = "article_88"  # 网络安全事件应急
    ARTICLE_89 = "article_89"  # 网络安全事件应急
    ARTICLE_90 = "article_90"  # 网络安全事件应急
    ARTICLE_91 = "article_91"  # 网络安全事件应急
    ARTICLE_92 = "article_92"  # 网络安全事件应急
    ARTICLE_93 = "article_93"  # 网络安全事件应急
    ARTICLE_94 = "article_94"  # 网络安全事件应急
    ARTICLE_95 = "article_95"  # 网络安全事件应急
    ARTICLE_96 = "article_96"  # 网络安全事件应急
    ARTICLE_97 = "article_97"  # 网络安全事件应急
    ARTICLE_98 = "article_98"  # 网络安全事件应急
    ARTICLE_99 = "article_99"  # 网络安全事件应急
    ARTICLE_100 = "article_100"  # 网络安全事件应急

class CybersecurityViolationType(Enum):
    """网络安全法违规类型"""
    LEVEL_PROTECTION_VIOLATION = "level_protection_violation"
    CRITICAL_INFRASTRUCTURE_VIOLATION = "critical_infrastructure_violation"
    PRODUCT_SECURITY_VIOLATION = "product_security_violation"
    INCIDENT_RESPONSE_VIOLATION = "incident_response_violation"
    SECURITY_ASSESSMENT_VIOLATION = "security_assessment_violation"
    MONITORING_VIOLATION = "monitoring_violation"
    REPORTING_VIOLATION = "reporting_violation"
    COOPERATION_VIOLATION = "cooperation_violation"

class CybersecuritySeverity(Enum):
    """网络安全法违规严重程度"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class CybersecurityRequirement:
    """网络安全法要求"""
    article_id: str
    title: str
    description: str
    category: str
    severity: CybersecuritySeverity
    requirements: List[str]
    indicators: List[str]
    violations: List[str]

class CybersecurityComplianceChecker:
    """网络安全法合规检查器"""
    
    def __init__(self):
        self.cybersecurity_requirements = self._initialize_cybersecurity_requirements()
        self.network_data_patterns = self._initialize_network_data_patterns()
        self.security_indicators = self._initialize_security_indicators()
        self.protection_levels = self._initialize_protection_levels()
    
    def _initialize_cybersecurity_requirements(self) -> Dict[str, CybersecurityRequirement]:
        """初始化网络安全法要求"""
        return {
            "article_21": CybersecurityRequirement(
                article_id="21",
                title="网络安全等级保护",
                description="实施网络安全等级保护制度",
                category="Level Protection",
                severity=CybersecuritySeverity.CRITICAL,
                requirements=[
                    "确定安全等级",
                    "实施保护措施",
                    "定期评估",
                    "安全监测",
                    "事件响应"
                ],
                indicators=[
                    "security level", "protection measures", "regular assessment",
                    "security monitoring", "incident response", "level protection"
                ],
                violations=[
                    "未确定安全等级",
                    "保护措施不足",
                    "缺乏定期评估",
                    "安全监测不足",
                    "事件响应不足"
                ]
            ),
            "article_22": CybersecurityRequirement(
                article_id="22",
                title="关键信息基础设施保护",
                description="保护关键信息基础设施",
                category="Critical Infrastructure",
                severity=CybersecuritySeverity.CRITICAL,
                requirements=[
                    "识别关键设施",
                    "实施特殊保护",
                    "安全评估",
                    "应急响应",
                    "国际合作"
                ],
                indicators=[
                    "critical infrastructure", "special protection", "security assessment",
                    "emergency response", "international cooperation", "infrastructure protection"
                ],
                violations=[
                    "未识别关键设施",
                    "特殊保护不足",
                    "安全评估不足",
                    "应急响应不足",
                    "国际合作不足"
                ]
            ),
            "article_24": CybersecurityRequirement(
                article_id="24",
                title="网络产品和服务安全",
                description="确保网络产品和服务安全",
                category="Product Security",
                severity=CybersecuritySeverity.HIGH,
                requirements=[
                    "安全认证",
                    "安全检测",
                    "安全评估",
                    "安全监测"
                ],
                indicators=[
                    "security certification", "security testing", "security assessment",
                    "security monitoring", "product security", "service security"
                ],
                violations=[
                    "缺乏安全认证",
                    "安全检测不足",
                    "安全评估不足",
                    "安全监测不足"
                ]
            ),
            "article_25": CybersecurityRequirement(
                article_id="25",
                title="网络安全事件应急",
                description="建立网络安全事件应急机制",
                category="Incident Response",
                severity=CybersecuritySeverity.HIGH,
                requirements=[
                    "应急预案",
                    "应急响应",
                    "事件报告",
                    "恢复措施"
                ],
                indicators=[
                    "emergency plan", "emergency response", "incident reporting",
                    "recovery measures", "incident response", "cybersecurity incident"
                ],
                violations=[
                    "缺乏应急预案",
                    "应急响应不足",
                    "事件报告不足",
                    "恢复措施不足"
                ]
            ),
            "article_26": CybersecurityRequirement(
                article_id="26",
                title="网络安全事件应急",
                description="建立网络安全事件应急机制",
                category="Incident Response",
                severity=CybersecuritySeverity.HIGH,
                requirements=[
                    "应急预案",
                    "应急响应",
                    "事件报告",
                    "恢复措施"
                ],
                indicators=[
                    "emergency plan", "emergency response", "incident reporting",
                    "recovery measures", "incident response", "cybersecurity incident"
                ],
                violations=[
                    "缺乏应急预案",
                    "应急响应不足",
                    "事件报告不足",
                    "恢复措施不足"
                ]
            )
        }
    
    def _initialize_network_data_patterns(self) -> Dict[str, Dict]:
        """初始化网络数据模式"""
        return {
            "ip_address": {
                "patterns": [
                    r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
                    r"\bIP\s*Address\s*:?\s*\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "domain_name": {
                "patterns": [
                    r"\b[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
                    r"\bDomain\s*:?\s*[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
                ],
                "sensitivity": 2,
                "protection_required": "access_control"
            },
            "network_config": {
                "patterns": [
                    r"\bNetwork\s*Config\b",
                    r"\bFirewall\s*Rules\b",
                    r"\bRouter\s*Config\b",
                    r"\bSwitch\s*Config\b"
                ],
                "sensitivity": 4,
                "protection_required": "encryption"
            },
            "security_certificate": {
                "patterns": [
                    r"\bCertificate\s*:?\s*[A-Za-z0-9]+\b",
                    r"\bSSL\s*Certificate\b",
                    r"\bTLS\s*Certificate\b"
                ],
                "sensitivity": 4,
                "protection_required": "encryption"
            },
            "user_credentials": {
                "patterns": [
                    r"\bUsername\s*:?\s*[A-Za-z0-9]+\b",
                    r"\bPassword\s*:?\s*[A-Za-z0-9]+\b",
                    r"\bLogin\s*:?\s*[A-Za-z0-9]+\b"
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
            },
            "system_logs": {
                "patterns": [
                    r"\bSystem\s*Log\b",
                    r"\bAccess\s*Log\b",
                    r"\bError\s*Log\b",
                    r"\bSecurity\s*Log\b"
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            }
        }
    
    def _initialize_security_indicators(self) -> Dict[str, List[str]]:
        """初始化安全指标"""
        return {
            "network_security": [
                "firewall", "network security", "intrusion detection", "network monitoring",
                "network segmentation", "access control", "network protection"
            ],
            "data_protection": [
                "data encryption", "data protection", "data security", "data classification",
                "data backup", "data recovery", "data retention"
            ],
            "access_control": [
                "authentication", "authorization", "access control", "user management",
                "role-based access", "multi-factor authentication", "single sign-on"
            ],
            "monitoring": [
                "monitoring", "logging", "audit", "surveillance", "detection",
                "alerting", "incident response", "security monitoring"
            ],
            "vulnerability_management": [
                "vulnerability", "patch management", "security update", "penetration testing",
                "security testing", "vulnerability scan", "security assessment"
            ],
            "incident_response": [
                "incident response", "emergency plan", "disaster recovery", "business continuity",
                "crisis management", "emergency procedures", "response team"
            ]
        }
    
    def _initialize_protection_levels(self) -> Dict[str, Dict]:
        """初始化保护级别"""
        return {
            "level_1": {
                "description": "一般信息系统",
                "requirements": [
                    "基本安全措施",
                    "访问控制",
                    "数据备份",
                    "安全监控"
                ],
                "protection_measures": [
                    "防火墙",
                    "防病毒软件",
                    "访问控制",
                    "数据备份"
                ]
            },
            "level_2": {
                "description": "重要信息系统",
                "requirements": [
                    "增强安全措施",
                    "身份认证",
                    "数据加密",
                    "安全审计"
                ],
                "protection_measures": [
                    "防火墙",
                    "入侵检测",
                    "身份认证",
                    "数据加密"
                ]
            },
            "level_3": {
                "description": "重要信息系统",
                "requirements": [
                    "高级安全措施",
                    "多因素认证",
                    "数据分类",
                    "安全评估"
                ],
                "protection_measures": [
                    "防火墙",
                    "入侵检测",
                    "多因素认证",
                    "数据分类"
                ]
            },
            "level_4": {
                "description": "重要信息系统",
                "requirements": [
                    "最高安全措施",
                    "生物识别",
                    "数据脱敏",
                    "持续监控"
                ],
                "protection_measures": [
                    "防火墙",
                    "入侵检测",
                    "生物识别",
                    "数据脱敏"
                ]
            },
            "level_5": {
                "description": "重要信息系统",
                "requirements": [
                    "最高安全措施",
                    "生物识别",
                    "数据脱敏",
                    "持续监控"
                ],
                "protection_measures": [
                    "防火墙",
                    "入侵检测",
                    "生物识别",
                    "数据脱敏"
                ]
            }
        }
    
    def check_cybersecurity_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """检查网络安全法合规性"""
        try:
            logger.info("开始网络安全法合规检查")
            
            # 检测网络数据
            network_data = self._detect_network_data(document_content)
            
            # 检查网络安全法要求
            compliance_results = self._check_cybersecurity_requirements(document_content, network_data)
            
            # 评估安全措施
            security_assessment = self._assess_security_measures(document_content)
            
            # 计算合规评分
            compliance_score = self._calculate_compliance_score(compliance_results, security_assessment)
            
            # 生成合规报告
            compliance_report = {
                "check_id": f"cybersecurity_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "check_time": datetime.now(),
                "compliance_score": compliance_score,
                "compliance_level": self._determine_compliance_level(compliance_score),
                "network_data_found": network_data,
                "compliance_results": compliance_results,
                "security_assessment": security_assessment,
                "violations": self._identify_violations(compliance_results),
                "recommendations": self._generate_recommendations(compliance_results, security_assessment),
                "risk_assessment": self._assess_risk_level(compliance_results, network_data)
            }
            
            logger.info(f"网络安全法合规检查完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"网络安全法合规检查失败: {str(e)}")
            raise
    
    def _detect_network_data(self, content: str) -> List[Dict[str, Any]]:
        """检测网络数据"""
        detected_data = []
        
        for data_type, config in self.network_data_patterns.items():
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
    
    def _check_cybersecurity_requirements(self, content: str, network_data: List[Dict]) -> Dict[str, Any]:
        """检查网络安全法要求"""
        compliance_results = {}
        
        for req_id, requirement in self.cybersecurity_requirements.items():
            # 检查要求指标
            indicators_found = self._check_requirement_indicators(content, requirement.indicators)
            
            # 计算合规评分
            compliance_score = self._calculate_requirement_score(indicators_found, requirement.requirements)
            
            # 检查违规
            violations = self._check_requirement_violations(content, requirement, indicators_found)
            
            compliance_results[req_id] = {
                "article_id": requirement.article_id,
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
    
    def _check_requirement_violations(self, content: str, requirement: CybersecurityRequirement, indicators_found: List[str]) -> List[str]:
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
        # 计算网络安全法要求评分
        requirement_scores = [result["compliance_score"] for result in compliance_results.values()]
        avg_requirement_score = sum(requirement_scores) / len(requirement_scores) if requirement_scores else 0
        
        # 计算安全措施评分
        security_scores = [assessment["score"] for assessment in security_assessment.values()]
        avg_security_score = sum(security_scores) / len(security_scores) if security_scores else 0
        
        # 综合评分（网络安全法要求70%，安全措施30%）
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
                    "article_id": result["article_id"],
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
                if req_id == "article_21":
                    recommendations.append("实施网络安全等级保护制度")
                elif req_id == "article_22":
                    recommendations.append("保护关键信息基础设施")
                elif req_id == "article_24":
                    recommendations.append("确保网络产品和服务安全")
                elif req_id == "article_25":
                    recommendations.append("建立网络安全事件应急机制")
                elif req_id == "article_26":
                    recommendations.append("建立网络安全事件应急机制")
        
        # 基于安全评估生成建议
        for security_type, assessment in security_assessment.items():
            if assessment["status"] == "inadequate":
                if security_type == "network_security":
                    recommendations.append("加强网络安全措施")
                elif security_type == "data_protection":
                    recommendations.append("加强数据保护措施")
                elif security_type == "access_control":
                    recommendations.append("加强访问控制措施")
                elif security_type == "monitoring":
                    recommendations.append("加强监控措施")
                elif security_type == "vulnerability_management":
                    recommendations.append("加强漏洞管理措施")
                elif security_type == "incident_response":
                    recommendations.append("加强事件响应措施")
        
        return list(set(recommendations))  # 去重
    
    def _assess_risk_level(self, compliance_results: Dict, network_data: List[Dict]) -> str:
        """评估风险级别"""
        # 计算违规严重程度
        critical_violations = len([r for r in compliance_results.values() if r["severity"] == "critical" and r["status"] == "non_compliant"])
        high_violations = len([r for r in compliance_results.values() if r["severity"] == "high" and r["status"] == "non_compliant"])
        
        # 计算网络数据敏感度
        high_sensitivity_data = len([data for data in network_data if data["sensitivity"] >= 4])
        
        # 确定风险级别
        if critical_violations > 0 or high_sensitivity_data > 5:
            return "critical"
        elif high_violations > 2 or high_sensitivity_data > 2:
            return "high"
        elif high_violations > 0 or high_sensitivity_data > 0:
            return "medium"
        else:
            return "low"
    
    def generate_cybersecurity_compliance_report(self, check_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成网络安全法合规报告"""
        return {
            "report_type": "Cybersecurity Law Compliance Check Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "compliance_level": check_result["compliance_level"],
                "compliance_score": check_result["compliance_score"],
                "risk_level": check_result["risk_assessment"],
                "network_data_count": len(check_result["network_data_found"]),
                "violation_count": len(check_result["violations"])
            },
            "detailed_findings": check_result,
            "recommendations": check_result["recommendations"],
            "action_plan": [
                "立即处理严重违规",
                "实施建议的改进措施",
                "加强网络安全措施",
                "建立持续监控机制",
                "定期进行合规性审查"
            ],
            "compliance_timeline": {
                "immediate_actions": "1-7天",
                "short_term_improvements": "1-3个月",
                "long_term_goals": "6-12个月"
            }
        }
