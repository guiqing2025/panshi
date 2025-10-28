"""
PCI DSS合规检查器
专门用于PCI DSS合规性检查的模块
"""

import re
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)

class PCIViolationType(Enum):
    """PCI违规类型"""
    FIREWALL_CONFIGURATION = "firewall_configuration"
    DEFAULT_PASSWORDS = "default_passwords"
    CARDHOLDER_DATA_PROTECTION = "cardholder_data_protection"
    ENCRYPTED_TRANSMISSION = "encrypted_transmission"
    ANTIVIRUS_SOFTWARE = "antivirus_software"
    SECURE_APPLICATIONS = "secure_applications"
    ACCESS_RESTRICTION = "access_restriction"
    UNIQUE_IDS = "unique_ids"
    PHYSICAL_ACCESS = "physical_access"
    NETWORK_MONITORING = "network_monitoring"
    SECURITY_TESTING = "security_testing"
    SECURITY_POLICIES = "security_policies"

class PCISeverity(Enum):
    """PCI违规严重程度"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class PCIRequirement:
    """PCI要求"""
    requirement_id: str
    title: str
    description: str
    category: str
    severity: PCISeverity
    requirements: List[str]
    indicators: List[str]
    violations: List[str]

class PCIDSSComplianceChecker:
    """PCI DSS合规检查器"""
    
    def __init__(self):
        self.pci_requirements = self._initialize_pci_requirements()
        self.cardholder_data_patterns = self._initialize_cardholder_data_patterns()
        self.security_indicators = self._initialize_security_indicators()
    
    def _initialize_pci_requirements(self) -> Dict[str, PCIRequirement]:
        """初始化PCI要求"""
        return {
            "1": PCIRequirement(
                requirement_id="1",
                title="安装和维护防火墙配置",
                description="保护持卡人数据环境",
                category="Build and Maintain a Secure Network",
                severity=PCISeverity.CRITICAL,
                requirements=[
                    "建立防火墙和路由器配置标准",
                    "禁止直接公共访问",
                    "安装个人防火墙软件",
                    "记录防火墙规则"
                ],
                indicators=[
                    "firewall", "router", "network security", "access control",
                    "public access", "personal firewall", "firewall rules"
                ],
                violations=[
                    "缺乏防火墙配置标准",
                    "存在直接公共访问",
                    "未安装个人防火墙",
                    "未记录防火墙规则"
                ]
            ),
            "2": PCIRequirement(
                requirement_id="2",
                title="不使用供应商提供的默认密码",
                description="保护系统密码和安全性",
                category="Build and Maintain a Secure Network",
                severity=PCISeverity.CRITICAL,
                requirements=[
                    "更改所有默认密码",
                    "使用强密码策略",
                    "禁用不必要的默认账户",
                    "定期更改密码"
                ],
                indicators=[
                    "default password", "password policy", "strong password",
                    "default account", "password change", "authentication"
                ],
                violations=[
                    "使用默认密码",
                    "缺乏强密码策略",
                    "未禁用默认账户",
                    "未定期更改密码"
                ]
            ),
            "3": PCIRequirement(
                requirement_id="3",
                title="保护存储的持卡人数据",
                description="保护持卡人数据存储",
                category="Protect Cardholder Data",
                severity=PCISeverity.CRITICAL,
                requirements=[
                    "限制持卡人数据存储",
                    "加密存储的持卡人数据",
                    "保护加密密钥",
                    "记录数据访问"
                ],
                indicators=[
                    "data storage", "encryption", "encryption key", "data access",
                    "cardholder data", "data protection", "key management"
                ],
                violations=[
                    "过度存储持卡人数据",
                    "未加密存储数据",
                    "未保护加密密钥",
                    "未记录数据访问"
                ]
            ),
            "4": PCIRequirement(
                requirement_id="4",
                title="加密持卡人数据传输",
                description="保护持卡人数据传输",
                category="Protect Cardholder Data",
                severity=PCISeverity.CRITICAL,
                requirements=[
                    "使用强加密传输",
                    "验证传输完整性",
                    "记录传输日志",
                    "保护传输密钥"
                ],
                indicators=[
                    "encrypted transmission", "ssl", "tls", "data integrity",
                    "transmission log", "encryption key", "secure transmission"
                ],
                violations=[
                    "未使用加密传输",
                    "未验证传输完整性",
                    "未记录传输日志",
                    "未保护传输密钥"
                ]
            ),
            "5": PCIRequirement(
                requirement_id="5",
                title="使用防病毒软件",
                description="保护系统免受恶意软件",
                category="Maintain a Vulnerability Management Program",
                severity=PCISeverity.HIGH,
                requirements=[
                    "部署防病毒软件",
                    "保持防病毒软件更新",
                    "定期扫描系统",
                    "记录防病毒活动"
                ],
                indicators=[
                    "antivirus", "malware protection", "virus scan", "security software",
                    "antivirus update", "malware detection", "security scan"
                ],
                violations=[
                    "未部署防病毒软件",
                    "防病毒软件未更新",
                    "未定期扫描系统",
                    "未记录防病毒活动"
                ]
            ),
            "6": PCIRequirement(
                requirement_id="6",
                title="开发安全的系统和应用程序",
                description="确保应用程序安全",
                category="Maintain a Vulnerability Management Program",
                severity=PCISeverity.HIGH,
                requirements=[
                    "遵循安全编码实践",
                    "实施安全测试",
                    "修复安全漏洞",
                    "记录安全开发过程"
                ],
                indicators=[
                    "secure coding", "security testing", "vulnerability", "secure development",
                    "code review", "penetration testing", "security patch"
                ],
                violations=[
                    "未遵循安全编码实践",
                    "缺乏安全测试",
                    "未修复安全漏洞",
                    "未记录开发过程"
                ]
            ),
            "7": PCIRequirement(
                requirement_id="7",
                title="限制持卡人数据访问",
                description="基于业务需要限制访问",
                category="Implement Strong Access Control Measures",
                severity=PCISeverity.CRITICAL,
                requirements=[
                    "实施基于角色的访问控制",
                    "限制数据访问权限",
                    "定期审查访问权限",
                    "记录访问控制"
                ],
                indicators=[
                    "access control", "role-based access", "data access", "permission",
                    "access review", "access log", "user management"
                ],
                violations=[
                    "缺乏访问控制",
                    "过度访问权限",
                    "未定期审查权限",
                    "未记录访问控制"
                ]
            ),
            "8": PCIRequirement(
                requirement_id="8",
                title="为每个有计算机访问权限的人分配唯一ID",
                description="识别和验证访问",
                category="Implement Strong Access Control Measures",
                severity=PCISeverity.HIGH,
                requirements=[
                    "分配唯一用户ID",
                    "实施用户身份验证",
                    "记录用户活动",
                    "管理用户权限"
                ],
                indicators=[
                    "unique id", "user authentication", "user activity", "user management",
                    "user id", "access log", "user permission"
                ],
                violations=[
                    "未分配唯一ID",
                    "缺乏身份验证",
                    "未记录用户活动",
                    "未管理用户权限"
                ]
            ),
            "9": PCIRequirement(
                requirement_id="9",
                title="限制物理访问持卡人数据",
                description="保护物理设备",
                category="Regularly Monitor and Test Networks",
                severity=PCISeverity.HIGH,
                requirements=[
                    "限制物理访问",
                    "保护物理设备",
                    "记录物理访问",
                    "实施物理安全措施"
                ],
                indicators=[
                    "physical access", "physical security", "device protection",
                    "access control", "security camera", "physical barrier"
                ],
                violations=[
                    "缺乏物理访问控制",
                    "物理设备未保护",
                    "未记录物理访问",
                    "缺乏物理安全措施"
                ]
            ),
            "10": PCIRequirement(
                requirement_id="10",
                title="跟踪和监控所有网络资源访问",
                description="监控网络活动",
                category="Regularly Monitor and Test Networks",
                severity=PCISeverity.CRITICAL,
                requirements=[
                    "监控网络访问",
                    "记录网络活动",
                    "分析网络日志",
                    "实施实时监控"
                ],
                indicators=[
                    "network monitoring", "access tracking", "network log", "real-time monitoring",
                    "network activity", "log analysis", "network surveillance"
                ],
                violations=[
                    "缺乏网络监控",
                    "未记录网络活动",
                    "未分析网络日志",
                    "缺乏实时监控"
                ]
            ),
            "11": PCIRequirement(
                requirement_id="11",
                title="定期测试安全系统和流程",
                description="持续安全测试",
                category="Regularly Monitor and Test Networks",
                severity=PCISeverity.HIGH,
                requirements=[
                    "定期安全测试",
                    "漏洞扫描",
                    "渗透测试",
                    "安全评估"
                ],
                indicators=[
                    "security testing", "vulnerability scan", "penetration test",
                    "security assessment", "security audit", "security review"
                ],
                violations=[
                    "缺乏安全测试",
                    "未进行漏洞扫描",
                    "未进行渗透测试",
                    "缺乏安全评估"
                ]
            ),
            "12": PCIRequirement(
                requirement_id="12",
                title="维护信息安全政策",
                description="建立安全政策",
                category="Maintain an Information Security Policy",
                severity=PCISeverity.MEDIUM,
                requirements=[
                    "建立安全政策",
                    "定期审查政策",
                    "培训员工",
                    "记录安全事件"
                ],
                indicators=[
                    "security policy", "policy review", "employee training",
                    "security incident", "security awareness", "policy documentation"
                ],
                violations=[
                    "缺乏安全政策",
                    "未定期审查政策",
                    "缺乏员工培训",
                    "未记录安全事件"
                ]
            )
        }
    
    def _initialize_cardholder_data_patterns(self) -> Dict[str, Dict]:
        """初始化持卡人数据模式"""
        return {
            "primary_account_number": {
                "patterns": [
                    r"\b\d{4}-\d{4}-\d{4}-\d{4}\b",  # 信用卡号
                    r"\b\d{16}\b",  # 16位数字
                    r"\b\d{13,19}\b"  # 13-19位数字
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
            },
            "cardholder_name": {
                "patterns": [
                    r"\bCardholder\s*Name\s*:?\s*[A-Za-z\s]+\b",
                    r"\bName\s*on\s*Card\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "expiration_date": {
                "patterns": [
                    r"\bExp\s*:?\s*\d{2}/\d{2}\b",
                    r"\bExpiry\s*:?\s*\d{2}/\d{2}\b",
                    r"\bValid\s*Thru\s*:?\s*\d{2}/\d{2}\b"
                ],
                "sensitivity": 2,
                "protection_required": "access_control"
            },
            "service_code": {
                "patterns": [
                    r"\bService\s*Code\s*:?\s*\d{3}\b",
                    r"\bCVV\s*:?\s*\d{3,4}\b",
                    r"\bCVC\s*:?\s*\d{3,4}\b"
                ],
                "sensitivity": 4,
                "protection_required": "encryption"
            }
        }
    
    def _initialize_security_indicators(self) -> Dict[str, List[str]]:
        """初始化安全指标"""
        return {
            "network_security": [
                "firewall", "router", "network security", "access control",
                "network monitoring", "intrusion detection", "network segmentation"
            ],
            "data_protection": [
                "encryption", "data protection", "data security", "data classification",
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
            ]
        }
    
    def check_pci_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """检查PCI DSS合规性"""
        try:
            logger.info("开始PCI DSS合规检查")
            
            # 检测持卡人数据
            cardholder_data = self._detect_cardholder_data(document_content)
            
            # 检查PCI要求
            compliance_results = self._check_pci_requirements(document_content, cardholder_data)
            
            # 评估安全措施
            security_assessment = self._assess_security_measures(document_content)
            
            # 计算合规评分
            compliance_score = self._calculate_compliance_score(compliance_results, security_assessment)
            
            # 生成合规报告
            compliance_report = {
                "check_id": f"pci_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "check_time": datetime.now(),
                "compliance_score": compliance_score,
                "compliance_level": self._determine_compliance_level(compliance_score),
                "cardholder_data_found": cardholder_data,
                "compliance_results": compliance_results,
                "security_assessment": security_assessment,
                "violations": self._identify_violations(compliance_results),
                "recommendations": self._generate_recommendations(compliance_results, security_assessment),
                "risk_assessment": self._assess_risk_level(compliance_results, cardholder_data)
            }
            
            logger.info(f"PCI DSS合规检查完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"PCI DSS合规检查失败: {str(e)}")
            raise
    
    def _detect_cardholder_data(self, content: str) -> List[Dict[str, Any]]:
        """检测持卡人数据"""
        detected_data = []
        
        for data_type, config in self.cardholder_data_patterns.items():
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
    
    def _check_pci_requirements(self, content: str, cardholder_data: List[Dict]) -> Dict[str, Any]:
        """检查PCI要求"""
        compliance_results = {}
        
        for req_id, requirement in self.pci_requirements.items():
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
    
    def _check_requirement_violations(self, content: str, requirement: PCIRequirement, indicators_found: List[str]) -> List[str]:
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
        # 计算PCI要求评分
        requirement_scores = [result["compliance_score"] for result in compliance_results.values()]
        avg_requirement_score = sum(requirement_scores) / len(requirement_scores) if requirement_scores else 0
        
        # 计算安全措施评分
        security_scores = [assessment["score"] for assessment in security_assessment.values()]
        avg_security_score = sum(security_scores) / len(security_scores) if security_scores else 0
        
        # 综合评分（PCI要求70%，安全措施30%）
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
                if req_id == "1":
                    recommendations.append("实施防火墙配置标准，禁止直接公共访问")
                elif req_id == "2":
                    recommendations.append("更改所有默认密码，实施强密码策略")
                elif req_id == "3":
                    recommendations.append("加密存储的持卡人数据，保护加密密钥")
                elif req_id == "4":
                    recommendations.append("使用强加密传输，验证传输完整性")
                elif req_id == "5":
                    recommendations.append("部署防病毒软件，保持软件更新")
                elif req_id == "6":
                    recommendations.append("遵循安全编码实践，实施安全测试")
                elif req_id == "7":
                    recommendations.append("实施基于角色的访问控制")
                elif req_id == "8":
                    recommendations.append("为每个用户分配唯一ID")
                elif req_id == "9":
                    recommendations.append("限制物理访问持卡人数据")
                elif req_id == "10":
                    recommendations.append("监控所有网络资源访问")
                elif req_id == "11":
                    recommendations.append("定期测试安全系统和流程")
                elif req_id == "12":
                    recommendations.append("维护信息安全政策")
        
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
        
        return list(set(recommendations))  # 去重
    
    def _assess_risk_level(self, compliance_results: Dict, cardholder_data: List[Dict]) -> str:
        """评估风险级别"""
        # 计算违规严重程度
        critical_violations = len([r for r in compliance_results.values() if r["severity"] == "critical" and r["status"] == "non_compliant"])
        high_violations = len([r for r in compliance_results.values() if r["severity"] == "high" and r["status"] == "non_compliant"])
        
        # 计算持卡人数据敏感度
        high_sensitivity_data = len([data for data in cardholder_data if data["sensitivity"] >= 4])
        
        # 确定风险级别
        if critical_violations > 0 or high_sensitivity_data > 5:
            return "critical"
        elif high_violations > 2 or high_sensitivity_data > 2:
            return "high"
        elif high_violations > 0 or high_sensitivity_data > 0:
            return "medium"
        else:
            return "low"
    
    def generate_pci_compliance_report(self, check_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成PCI合规报告"""
        return {
            "report_type": "PCI DSS Compliance Check Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "compliance_level": check_result["compliance_level"],
                "compliance_score": check_result["compliance_score"],
                "risk_level": check_result["risk_assessment"],
                "cardholder_data_count": len(check_result["cardholder_data_found"]),
                "violation_count": len(check_result["violations"])
            },
            "detailed_findings": check_result,
            "recommendations": check_result["recommendations"],
            "action_plan": [
                "立即处理严重违规",
                "实施建议的安全措施",
                "加强持卡人数据保护",
                "建立持续监控机制",
                "定期进行合规性审查"
            ],
            "compliance_timeline": {
                "immediate_actions": "1-7天",
                "short_term_improvements": "1-3个月",
                "long_term_goals": "6-12个月"
            }
        }
