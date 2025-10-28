"""
个保法合规检查器
专门用于个保法合规性检查的模块
"""

import re
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)

class PIPLArticle(Enum):
    """个保法条款"""
    ARTICLE_5 = "article_5"  # 个人信息处理原则
    ARTICLE_6 = "article_6"  # 个人信息处理规则
    ARTICLE_7 = "article_7"  # 个人信息处理规则
    ARTICLE_8 = "article_8"  # 个人信息处理规则
    ARTICLE_9 = "article_9"  # 个人信息处理规则
    ARTICLE_10 = "article_10"  # 个人信息处理规则
    ARTICLE_11 = "article_11"  # 个人信息处理规则
    ARTICLE_12 = "article_12"  # 个人信息处理规则
    ARTICLE_13 = "article_13"  # 个人信息处理规则
    ARTICLE_14 = "article_14"  # 个人信息处理规则
    ARTICLE_15 = "article_15"  # 个人信息处理规则
    ARTICLE_16 = "article_16"  # 个人信息处理规则
    ARTICLE_17 = "article_17"  # 个人信息处理者的义务
    ARTICLE_18 = "article_18"  # 个人信息处理者的义务
    ARTICLE_19 = "article_19"  # 个人信息处理者的义务
    ARTICLE_20 = "article_20"  # 个人信息处理者的义务
    ARTICLE_21 = "article_21"  # 个人信息处理者的义务
    ARTICLE_22 = "article_22"  # 个人信息处理者的义务
    ARTICLE_23 = "article_23"  # 个人信息处理者的义务
    ARTICLE_24 = "article_24"  # 个人信息处理者的义务
    ARTICLE_25 = "article_25"  # 个人信息处理者的义务
    ARTICLE_26 = "article_26"  # 个人信息处理者的义务
    ARTICLE_27 = "article_27"  # 个人信息处理者的义务
    ARTICLE_28 = "article_28"  # 个人信息处理者的义务
    ARTICLE_29 = "article_29"  # 个人信息处理者的义务
    ARTICLE_30 = "article_30"  # 个人信息处理者的义务
    ARTICLE_31 = "article_31"  # 个人信息处理者的义务
    ARTICLE_32 = "article_32"  # 个人信息处理者的义务
    ARTICLE_33 = "article_33"  # 个人信息处理者的义务
    ARTICLE_34 = "article_34"  # 个人信息处理者的义务
    ARTICLE_35 = "article_35"  # 个人信息处理者的义务
    ARTICLE_36 = "article_36"  # 个人信息处理者的义务
    ARTICLE_37 = "article_37"  # 个人信息处理者的义务
    ARTICLE_38 = "article_38"  # 个人信息处理者的义务
    ARTICLE_39 = "article_39"  # 个人信息处理者的义务
    ARTICLE_40 = "article_40"  # 个人信息处理者的义务
    ARTICLE_41 = "article_41"  # 个人信息处理者的义务
    ARTICLE_42 = "article_42"  # 个人信息处理者的义务
    ARTICLE_43 = "article_43"  # 个人信息处理者的义务
    ARTICLE_44 = "article_44"  # 个人信息处理者的义务
    ARTICLE_45 = "article_45"  # 个人信息处理者的义务
    ARTICLE_46 = "article_46"  # 个人信息处理者的义务
    ARTICLE_47 = "article_47"  # 个人信息处理者的义务
    ARTICLE_48 = "article_48"  # 个人信息处理者的义务
    ARTICLE_49 = "article_49"  # 个人信息处理者的义务
    ARTICLE_50 = "article_50"  # 个人信息处理者的义务
    ARTICLE_51 = "article_51"  # 个人信息保护影响评估
    ARTICLE_52 = "article_52"  # 个人信息保护影响评估
    ARTICLE_53 = "article_53"  # 个人信息保护影响评估
    ARTICLE_54 = "article_54"  # 个人信息保护影响评估
    ARTICLE_55 = "article_55"  # 个人信息保护影响评估
    ARTICLE_56 = "article_56"  # 个人信息保护影响评估
    ARTICLE_57 = "article_57"  # 个人信息保护影响评估
    ARTICLE_58 = "article_58"  # 个人信息保护影响评估
    ARTICLE_59 = "article_59"  # 个人信息保护影响评估
    ARTICLE_60 = "article_60"  # 个人信息保护影响评估
    ARTICLE_61 = "article_61"  # 个人信息保护影响评估
    ARTICLE_62 = "article_62"  # 个人信息保护影响评估
    ARTICLE_63 = "article_63"  # 个人信息保护影响评估
    ARTICLE_64 = "article_64"  # 个人信息保护影响评估
    ARTICLE_65 = "article_65"  # 个人信息保护影响评估
    ARTICLE_66 = "article_66"  # 个人信息保护影响评估
    ARTICLE_67 = "article_67"  # 个人信息保护影响评估
    ARTICLE_68 = "article_68"  # 个人信息保护影响评估
    ARTICLE_69 = "article_69"  # 个人信息保护影响评估
    ARTICLE_70 = "article_70"  # 个人信息保护影响评估
    ARTICLE_71 = "article_71"  # 个人信息保护影响评估
    ARTICLE_72 = "article_72"  # 个人信息保护影响评估
    ARTICLE_73 = "article_73"  # 个人信息保护影响评估
    ARTICLE_74 = "article_74"  # 个人信息保护影响评估
    ARTICLE_75 = "article_75"  # 个人信息保护影响评估
    ARTICLE_76 = "article_76"  # 个人信息保护影响评估
    ARTICLE_77 = "article_77"  # 个人信息保护影响评估
    ARTICLE_78 = "article_78"  # 个人信息保护影响评估
    ARTICLE_79 = "article_79"  # 个人信息保护影响评估
    ARTICLE_80 = "article_80"  # 个人信息保护影响评估
    ARTICLE_81 = "article_81"  # 个人信息保护影响评估
    ARTICLE_82 = "article_82"  # 个人信息保护影响评估
    ARTICLE_83 = "article_83"  # 个人信息保护影响评估
    ARTICLE_84 = "article_84"  # 个人信息保护影响评估
    ARTICLE_85 = "article_85"  # 个人信息保护影响评估
    ARTICLE_86 = "article_86"  # 个人信息保护影响评估
    ARTICLE_87 = "article_87"  # 个人信息保护影响评估
    ARTICLE_88 = "article_88"  # 个人信息保护影响评估
    ARTICLE_89 = "article_89"  # 个人信息保护影响评估
    ARTICLE_90 = "article_90"  # 个人信息保护影响评估
    ARTICLE_91 = "article_91"  # 个人信息保护影响评估
    ARTICLE_92 = "article_92"  # 个人信息保护影响评估
    ARTICLE_93 = "article_93"  # 个人信息保护影响评估
    ARTICLE_94 = "article_94"  # 个人信息保护影响评估
    ARTICLE_95 = "article_95"  # 个人信息保护影响评估
    ARTICLE_96 = "article_96"  # 个人信息保护影响评估
    ARTICLE_97 = "article_97"  # 个人信息保护影响评估
    ARTICLE_98 = "article_98"  # 个人信息保护影响评估
    ARTICLE_99 = "article_99"  # 个人信息保护影响评估
    ARTICLE_100 = "article_100"  # 个人信息保护影响评估

class PIPLViolationType(Enum):
    """个保法违规类型"""
    PRINCIPLES_VIOLATION = "principles_violation"
    LAWFULNESS_VIOLATION = "lawfulness_violation"
    CONSENT_VIOLATION = "consent_violation"
    TRANSPARENCY_VIOLATION = "transparency_violation"
    DATA_SUBJECT_RIGHTS_VIOLATION = "data_subject_rights_violation"
    SECURITY_VIOLATION = "security_violation"
    BREACH_NOTIFICATION_VIOLATION = "breach_notification_violation"
    DPIA_VIOLATION = "dpia_violation"
    CROSS_BORDER_VIOLATION = "cross_border_violation"

class PIPLSeverity(Enum):
    """个保法违规严重程度"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class PIPLRequirement:
    """个保法要求"""
    article_id: str
    title: str
    description: str
    category: str
    severity: PIPLSeverity
    requirements: List[str]
    indicators: List[str]
    violations: List[str]

class PIPLComplianceChecker:
    """个保法合规检查器"""
    
    def __init__(self):
        self.pipl_requirements = self._initialize_pipl_requirements()
        self.personal_info_patterns = self._initialize_personal_info_patterns()
        self.privacy_indicators = self._initialize_privacy_indicators()
        self.data_subject_rights = self._initialize_data_subject_rights()
    
    def _initialize_pipl_requirements(self) -> Dict[str, PIPLRequirement]:
        """初始化个保法要求"""
        return {
            "article_5": PIPLRequirement(
                article_id="5",
                title="个人信息处理原则",
                description="确保个人信息处理符合个保法原则",
                category="Principles",
                severity=PIPLSeverity.CRITICAL,
                requirements=[
                    "合法、正当、必要",
                    "目的明确",
                    "最小化原则",
                    "公开透明",
                    "准确性",
                    "安全保护"
                ],
                indicators=[
                    "lawful", "legitimate", "necessary", "purpose clear",
                    "minimization", "transparent", "accurate", "secure"
                ],
                violations=[
                    "个人信息处理不合法",
                    "缺乏正当性",
                    "目的不明确",
                    "违反最小化原则",
                    "缺乏透明度",
                    "信息不准确",
                    "缺乏安全保护"
                ]
            ),
            "article_6": PIPLRequirement(
                article_id="6",
                title="个人信息处理规则",
                description="确保个人信息处理符合个保法规则",
                category="Processing Rules",
                severity=PIPLSeverity.CRITICAL,
                requirements=[
                    "获得个人同意",
                    "履行合同义务",
                    "遵守法律义务",
                    "保护重要利益",
                    "执行公共任务",
                    "新闻报道"
                ],
                indicators=[
                    "personal consent", "contract performance", "legal obligation",
                    "vital interests", "public task", "news reporting"
                ],
                violations=[
                    "缺乏个人同意",
                    "合同义务不明确",
                    "法律义务不明确",
                    "重要利益不明确",
                    "公共任务不明确",
                    "新闻报道不明确"
                ]
            ),
            "article_13": PIPLRequirement(
                article_id="13",
                title="个人信息处理规则",
                description="确保个人信息处理符合个保法规则",
                category="Processing Rules",
                severity=PIPLSeverity.HIGH,
                requirements=[
                    "获得个人同意",
                    "履行合同义务",
                    "遵守法律义务",
                    "保护重要利益",
                    "执行公共任务",
                    "新闻报道"
                ],
                indicators=[
                    "personal consent", "contract performance", "legal obligation",
                    "vital interests", "public task", "news reporting"
                ],
                violations=[
                    "缺乏个人同意",
                    "合同义务不明确",
                    "法律义务不明确",
                    "重要利益不明确",
                    "公共任务不明确",
                    "新闻报道不明确"
                ]
            ),
            "article_17": PIPLRequirement(
                article_id="17",
                title="个人信息处理者的义务",
                description="确保个人信息处理者履行义务",
                category="Processor Obligations",
                severity=PIPLSeverity.HIGH,
                requirements=[
                    "制定处理规则",
                    "实施安全措施",
                    "进行影响评估",
                    "记录处理活动",
                    "培训人员"
                ],
                indicators=[
                    "processing rules", "security measures", "impact assessment",
                    "processing records", "staff training", "compliance"
                ],
                violations=[
                    "缺乏处理规则",
                    "安全措施不足",
                    "缺乏影响评估",
                    "处理记录不完整",
                    "人员培训不足"
                ]
            ),
            "article_18": PIPLRequirement(
                article_id="18",
                title="个人信息处理者的义务",
                description="确保个人信息处理者履行义务",
                category="Processor Obligations",
                severity=PIPLSeverity.HIGH,
                requirements=[
                    "制定处理规则",
                    "实施安全措施",
                    "进行影响评估",
                    "记录处理活动",
                    "培训人员"
                ],
                indicators=[
                    "processing rules", "security measures", "impact assessment",
                    "processing records", "staff training", "compliance"
                ],
                violations=[
                    "缺乏处理规则",
                    "安全措施不足",
                    "缺乏影响评估",
                    "处理记录不完整",
                    "人员培训不足"
                ]
            ),
            "article_51": PIPLRequirement(
                article_id="51",
                title="个人信息保护影响评估",
                description="进行个人信息保护影响评估",
                category="DPIA",
                severity=PIPLSeverity.HIGH,
                requirements=[
                    "进行影响评估",
                    "识别处理风险",
                    "评估保护措施",
                    "记录评估结果",
                    "定期更新评估"
                ],
                indicators=[
                    "impact assessment", "risk identification", "protection measures",
                    "assessment records", "regular updates", "privacy protection"
                ],
                violations=[
                    "缺乏影响评估",
                    "风险识别不足",
                    "保护措施不足",
                    "评估记录不完整",
                    "缺乏定期更新"
                ]
            ),
            "article_52": PIPLRequirement(
                article_id="52",
                title="个人信息保护影响评估",
                description="进行个人信息保护影响评估",
                category="DPIA",
                severity=PIPLSeverity.HIGH,
                requirements=[
                    "进行影响评估",
                    "识别处理风险",
                    "评估保护措施",
                    "记录评估结果",
                    "定期更新评估"
                ],
                indicators=[
                    "impact assessment", "risk identification", "protection measures",
                    "assessment records", "regular updates", "privacy protection"
                ],
                violations=[
                    "缺乏影响评估",
                    "风险识别不足",
                    "保护措施不足",
                    "评估记录不完整",
                    "缺乏定期更新"
                ]
            )
        }
    
    def _initialize_personal_info_patterns(self) -> Dict[str, Dict]:
        """初始化个人信息模式"""
        return {
            "name": {
                "patterns": [
                    r"\b[A-Z][a-z]+\s+[A-Z][a-z]+\b",
                    r"\b姓名\s*:?\s*[A-Za-z\s]+\b",
                    r"\bName\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity": 2,
                "protection_required": "access_control"
            },
            "id_number": {
                "patterns": [
                    r"\b\d{18}\b",  # 18位身份证
                    r"\b身份证号\s*:?\s*\d{18}\b",
                    r"\bID\s*Number\s*:?\s*\d{18}\b"
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
            },
            "phone_number": {
                "patterns": [
                    r"\b\d{11}\b",  # 11位手机号
                    r"\b手机号\s*:?\s*\d{11}\b",
                    r"\bPhone\s*:?\s*\d{11}\b"
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "email_address": {
                "patterns": [
                    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "address": {
                "patterns": [
                    r"\b地址\s*:?\s*[A-Za-z0-9\s,.-]+\b",
                    r"\bAddress\s*:?\s*[A-Za-z0-9\s,.-]+\b"
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "date_of_birth": {
                "patterns": [
                    r"\b出生日期\s*:?\s*\d{4}-\d{2}-\d{2}\b",
                    r"\bDate\s*of\s*Birth\s*:?\s*\d{4}-\d{2}-\d{2}\b"
                ],
                "sensitivity": 4,
                "protection_required": "encryption"
            },
            "financial_info": {
                "patterns": [
                    r"\b银行卡号\s*:?\s*\d{16,19}\b",
                    r"\bBank\s*Card\s*:?\s*\d{16,19}\b",
                    r"\b账户\s*:?\s*\d+\b"
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
            }
        }
    
    def _initialize_privacy_indicators(self) -> Dict[str, List[str]]:
        """初始化隐私指标"""
        return {
            "consent_management": [
                "同意", "consent", "授权", "authorization", "许可", "permission",
                "选择退出", "opt-out", "撤回", "withdraw", "撤销", "revoke"
            ],
            "privacy_notice": [
                "隐私政策", "privacy policy", "个人信息保护", "data protection",
                "个人信息", "personal information", "处理", "processing", "目的", "purpose"
            ],
            "data_subject_rights": [
                "访问权", "access right", "更正权", "rectification", "删除权", "erasure",
                "可携带权", "portability", "反对权", "objection", "限制权", "restriction"
            ],
            "security_measures": [
                "加密", "encryption", "访问控制", "access control", "身份验证", "authentication",
                "安全", "security", "保护", "protection", "措施", "measures"
            ],
            "breach_management": [
                "泄露", "breach", "事件", "incident", "通知", "notification", "响应", "response",
                "恢复", "recovery", "缓解", "mitigation", "评估", "assessment"
            ],
            "data_protection_officer": [
                "个人信息保护负责人", "data protection officer", "隐私官", "privacy officer",
                "合规官", "compliance officer", "个人信息保护", "data protection"
            ]
        }
    
    def _initialize_data_subject_rights(self) -> Dict[str, Dict]:
        """初始化数据主体权利"""
        return {
            "access": {
                "description": "访问权",
                "requirements": [
                    "确认处理",
                    "提供访问权",
                    "提供信息副本",
                    "提供处理信息"
                ]
            },
            "rectification": {
                "description": "更正权",
                "requirements": [
                    "提供更正权",
                    "及时更正",
                    "通知第三方",
                    "记录更正"
                ]
            },
            "erasure": {
                "description": "删除权",
                "requirements": [
                    "提供删除权",
                    "及时删除",
                    "通知第三方",
                    "记录删除"
                ]
            },
            "portability": {
                "description": "可携带权",
                "requirements": [
                    "提供信息副本",
                    "结构化格式",
                    "常用格式",
                    "直接传输"
                ]
            },
            "objection": {
                "description": "反对权",
                "requirements": [
                    "提供反对权",
                    "处理反对",
                    "停止处理",
                    "记录反对"
                ]
            },
            "restriction": {
                "description": "限制处理权",
                "requirements": [
                    "提供限制权",
                    "限制处理",
                    "通知第三方",
                    "记录限制"
                ]
            }
        }
    
    def check_pipl_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """检查个保法合规性"""
        try:
            logger.info("开始个保法合规检查")
            
            # 检测个人信息
            personal_info = self._detect_personal_info(document_content)
            
            # 检查个保法要求
            compliance_results = self._check_pipl_requirements(document_content, personal_info)
            
            # 评估隐私保护措施
            privacy_assessment = self._assess_privacy_protection(document_content)
            
            # 计算合规评分
            compliance_score = self._calculate_compliance_score(compliance_results, privacy_assessment)
            
            # 生成合规报告
            compliance_report = {
                "check_id": f"pipl_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "check_time": datetime.now(),
                "compliance_score": compliance_score,
                "compliance_level": self._determine_compliance_level(compliance_score),
                "personal_info_found": personal_info,
                "compliance_results": compliance_results,
                "privacy_assessment": privacy_assessment,
                "violations": self._identify_violations(compliance_results),
                "recommendations": self._generate_recommendations(compliance_results, privacy_assessment),
                "risk_assessment": self._assess_risk_level(compliance_results, personal_info)
            }
            
            logger.info(f"个保法合规检查完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"个保法合规检查失败: {str(e)}")
            raise
    
    def _detect_personal_info(self, content: str) -> List[Dict[str, Any]]:
        """检测个人信息"""
        detected_data = []
        
        for data_type, config in self.personal_info_patterns.items():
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
    
    def _check_pipl_requirements(self, content: str, personal_info: List[Dict]) -> Dict[str, Any]:
        """检查个保法要求"""
        compliance_results = {}
        
        for req_id, requirement in self.pipl_requirements.items():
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
    
    def _check_requirement_violations(self, content: str, requirement: PIPLRequirement, indicators_found: List[str]) -> List[str]:
        """检查要求违规"""
        violations = []
        
        # 如果指标不足，记录违规
        if len(indicators_found) < len(requirement.requirements) * 0.5:
            violations.extend(requirement.violations)
        
        return violations
    
    def _assess_privacy_protection(self, content: str) -> Dict[str, Any]:
        """评估隐私保护措施"""
        privacy_scores = {}
        
        for privacy_type, indicators in self.privacy_indicators.items():
            found_indicators = []
            content_lower = content.lower()
            
            for indicator in indicators:
                if indicator.lower() in content_lower:
                    found_indicators.append(indicator)
            
            # 计算隐私保护评分
            score = (len(found_indicators) / len(indicators)) * 100 if indicators else 0
            privacy_scores[privacy_type] = {
                "score": max(0.0, min(100.0, score)),
                "indicators_found": found_indicators,
                "indicators_total": len(indicators),
                "status": "adequate" if score >= 50 else "inadequate"
            }
        
        return privacy_scores
    
    def _calculate_compliance_score(self, compliance_results: Dict, privacy_assessment: Dict) -> float:
        """计算总体合规评分"""
        # 计算个保法要求评分
        requirement_scores = [result["compliance_score"] for result in compliance_results.values()]
        avg_requirement_score = sum(requirement_scores) / len(requirement_scores) if requirement_scores else 0
        
        # 计算隐私保护评分
        privacy_scores = [assessment["score"] for assessment in privacy_assessment.values()]
        avg_privacy_score = sum(privacy_scores) / len(privacy_scores) if privacy_scores else 0
        
        # 综合评分（个保法要求70%，隐私保护30%）
        overall_score = (avg_requirement_score * 0.7) + (avg_privacy_score * 0.3)
        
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
    
    def _generate_recommendations(self, compliance_results: Dict, privacy_assessment: Dict) -> List[str]:
        """生成建议"""
        recommendations = []
        
        # 基于合规结果生成建议
        for req_id, result in compliance_results.items():
            if result["status"] == "non_compliant":
                if req_id == "article_5":
                    recommendations.append("实施个人信息处理原则，确保合法、正当、必要")
                elif req_id == "article_6":
                    recommendations.append("建立合法的个人信息处理基础")
                elif req_id == "article_13":
                    recommendations.append("建立合法的个人信息处理基础")
                elif req_id == "article_17":
                    recommendations.append("履行个人信息处理者义务")
                elif req_id == "article_18":
                    recommendations.append("履行个人信息处理者义务")
                elif req_id == "article_51":
                    recommendations.append("进行个人信息保护影响评估")
                elif req_id == "article_52":
                    recommendations.append("进行个人信息保护影响评估")
        
        # 基于隐私评估生成建议
        for privacy_type, assessment in privacy_assessment.items():
            if assessment["status"] == "inadequate":
                if privacy_type == "consent_management":
                    recommendations.append("加强同意管理机制")
                elif privacy_type == "privacy_notice":
                    recommendations.append("完善隐私通知")
                elif privacy_type == "data_subject_rights":
                    recommendations.append("实施数据主体权利")
                elif privacy_type == "security_measures":
                    recommendations.append("加强安全措施")
                elif privacy_type == "breach_management":
                    recommendations.append("建立泄露管理机制")
                elif privacy_type == "data_protection_officer":
                    recommendations.append("指定个人信息保护负责人")
        
        return list(set(recommendations))  # 去重
    
    def _assess_risk_level(self, compliance_results: Dict, personal_info: List[Dict]) -> str:
        """评估风险级别"""
        # 计算违规严重程度
        critical_violations = len([r for r in compliance_results.values() if r["severity"] == "critical" and r["status"] == "non_compliant"])
        high_violations = len([r for r in compliance_results.values() if r["severity"] == "high" and r["status"] == "non_compliant"])
        
        # 计算个人信息敏感度
        high_sensitivity_data = len([data for data in personal_info if data["sensitivity"] >= 4])
        
        # 确定风险级别
        if critical_violations > 0 or high_sensitivity_data > 5:
            return "critical"
        elif high_violations > 2 or high_sensitivity_data > 2:
            return "high"
        elif high_violations > 0 or high_sensitivity_data > 0:
            return "medium"
        else:
            return "low"
    
    def generate_pipl_compliance_report(self, check_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成个保法合规报告"""
        return {
            "report_type": "PIPL Compliance Check Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "compliance_level": check_result["compliance_level"],
                "compliance_score": check_result["compliance_score"],
                "risk_level": check_result["risk_assessment"],
                "personal_info_count": len(check_result["personal_info_found"]),
                "violation_count": len(check_result["violations"])
            },
            "detailed_findings": check_result,
            "recommendations": check_result["recommendations"],
            "action_plan": [
                "立即处理严重违规",
                "实施建议的改进措施",
                "加强个人信息保护措施",
                "建立持续监控机制",
                "定期进行合规性审查"
            ],
            "compliance_timeline": {
                "immediate_actions": "1-7天",
                "short_term_improvements": "1-3个月",
                "long_term_goals": "6-12个月"
            }
        }
