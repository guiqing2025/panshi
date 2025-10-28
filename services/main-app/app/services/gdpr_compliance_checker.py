"""
GDPR合规检查器
专门用于GDPR合规性检查的模块
"""

import re
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)

class GDPRArticle(Enum):
    """GDPR条款"""
    ARTICLE_5 = "article_5"  # 数据处理原则
    ARTICLE_6 = "article_6"  # 处理的合法性
    ARTICLE_7 = "article_7"  # 同意的条件
    ARTICLE_8 = "article_8"  # 儿童同意的条件
    ARTICLE_9 = "article_9"  # 特殊类别个人数据的处理
    ARTICLE_10 = "article_10"  # 与刑事定罪和犯罪有关的数据
    ARTICLE_11 = "article_11"  # 不需要识别的处理
    ARTICLE_12 = "article_12"  # 透明信息、通信和行使数据主体权利的便利
    ARTICLE_13 = "article_13"  # 从数据主体收集数据时的信息
    ARTICLE_14 = "article_14"  # 未从数据主体收集数据时的信息
    ARTICLE_15 = "article_15"  # 数据主体的访问权
    ARTICLE_16 = "article_16"  # 更正权
    ARTICLE_17 = "article_17"  # 删除权（"被遗忘权"）
    ARTICLE_18 = "article_18"  # 限制处理权
    ARTICLE_19 = "article_19"  # 关于更正或删除个人数据或限制处理的通知义务
    ARTICLE_20 = "article_20"  # 数据可携带权
    ARTICLE_21 = "article_21"  # 反对权
    ARTICLE_22 = "article_22"  # 自动化个人决策，包括分析
    ARTICLE_25 = "article_25"  # 数据保护设计
    ARTICLE_26 = "article_26"  # 联合控制者
    ARTICLE_27 = "article_27"  # 欧盟代表
    ARTICLE_28 = "article_28"  # 处理者
    ARTICLE_29 = "article_29"  # 处理者或处理者代表下的处理
    ARTICLE_30 = "article_30"  # 处理活动记录
    ARTICLE_31 = "article_31"  # 与监管机构的合作
    ARTICLE_32 = "article_32"  # 处理的安全性
    ARTICLE_33 = "article_33"  # 向监管机构通知个人数据泄露
    ARTICLE_34 = "article_34"  # 向数据主体通知个人数据泄露
    ARTICLE_35 = "article_35"  # 数据保护影响评估
    ARTICLE_36 = "article_36"  # 监管机构的事先咨询
    ARTICLE_37 = "article_37"  # 数据保护官指定
    ARTICLE_38 = "article_38"  # 数据保护官的地位
    ARTICLE_39 = "article_39"  # 数据保护官的任务
    ARTICLE_40 = "article_40"  # 行为准则
    ARTICLE_41 = "article_41"  # 行为准则的监督
    ARTICLE_42 = "article_42"  # 认证
    ARTICLE_43 = "article_43"  # 认证机构
    ARTICLE_44 = "article_44"  # 一般原则
    ARTICLE_45 = "article_45"  # 基于充分性决定的转移
    ARTICLE_46 = "article_46"  # 有适当保障措施的转移
    ARTICLE_47 = "article_47"  # 有约束力的公司规则
    ARTICLE_48 = "article_48"  # 第三国法院或法庭的判决和当局的决定
    ARTICLE_49 = "article_49"  # 特定情况下的减损
    ARTICLE_50 = "article_50"  # 国际合作
    ARTICLE_51 = "article_51"  # 监管机构
    ARTICLE_52 = "article_52"  # 独立性
    ARTICLE_53 = "article_53"  # 监管机构成员的一般条件
    ARTICLE_54 = "article_54"  # 监管机构成员不得从事的活动
    ARTICLE_55 = "article_55"  # 权限
    ARTICLE_56 = "article_56"  # 主要监管机构的权限
    ARTICLE_57 = "article_57"  # 任务
    ARTICLE_58 = "article_58"  # 权力
    ARTICLE_59 = "article_59"  # 活动报告
    ARTICLE_60 = "article_60"  # 监管机构之间的合作
    ARTICLE_61 = "article_61"  # 相互协助
    ARTICLE_62 = "article_62"  # 联合行动
    ARTICLE_63 = "article_63"  # 一致性机制
    ARTICLE_64 = "article_64"  # 意见
    ARTICLE_65 = "article_65"  # 争议解决
    ARTICLE_66 = "article_66"  # 紧急程序
    ARTICLE_67 = "article_67"  # 信息交换
    ARTICLE_68 = "article_68"  # 欧洲数据保护委员会
    ARTICLE_69 = "article_69"  # 独立性
    ARTICLE_70 = "article_70"  # 任务
    ARTICLE_71 = "article_71"  # 报告
    ARTICLE_72 = "article_72"  # 程序
    ARTICLE_73 = "article_73"  # 主席
    ARTICLE_74 = "article_74"  # 主席的任务
    ARTICLE_75 = "article_75"  # 秘书处
    ARTICLE_76 = "article_76"  # 保密性
    ARTICLE_77 = "article_77"  # 向监管机构投诉的权利
    ARTICLE_78 = "article_78"  # 向法院起诉监管机构的权利
    ARTICLE_79 = "article_79"  # 向法院起诉控制者或处理者的权利
    ARTICLE_80 = "article_80"  # 代表数据主体
    ARTICLE_81 = "article_81"  # 诉讼中止
    ARTICLE_82 = "article_82"  # 获得赔偿的权利
    ARTICLE_83 = "article_83"  # 一般条件
    ARTICLE_84 = "article_84"  # 处罚
    ARTICLE_85 = "article_85"  # 处理与言论自由和信息自由
    ARTICLE_86 = "article_86"  # 处理与公共访问官方文件
    ARTICLE_87 = "article_87"  # 处理国家身份号码
    ARTICLE_88 = "article_88"  # 处理就业背景
    ARTICLE_89 = "article_89"  # 处理与档案目的
    ARTICLE_90 = "article_90"  # 处理与宗教或哲学信仰
    ARTICLE_91 = "article_91"  # 现有数据保护规则
    ARTICLE_92 = "article_92"  # 行使授权
    ARTICLE_93 = "article_93"  # 委员会程序
    ARTICLE_94 = "article_94"  # 废除指令95/46/EC
    ARTICLE_95 = "article_95"  # 与指令2002/58/EC的关系
    ARTICLE_96 = "article_96"  # 与已缔结的国际协议的关系
    ARTICLE_97 = "article_97"  # 委员会报告
    ARTICLE_98 = "article_98"  # 其他联盟法律对个人数据保护的具体规则
    ARTICLE_99 = "article_99"  # 生效和适用

class GDPRViolationType(Enum):
    """GDPR违规类型"""
    PRINCIPLES_VIOLATION = "principles_violation"
    LAWFULNESS_VIOLATION = "lawfulness_violation"
    CONSENT_VIOLATION = "consent_violation"
    TRANSPARENCY_VIOLATION = "transparency_violation"
    DATA_SUBJECT_RIGHTS_VIOLATION = "data_subject_rights_violation"
    SECURITY_VIOLATION = "security_violation"
    BREACH_NOTIFICATION_VIOLATION = "breach_notification_violation"
    DPO_VIOLATION = "dpo_violation"
    DPIA_VIOLATION = "dpia_violation"
    CROSS_BORDER_VIOLATION = "cross_border_violation"

class GDPRSeverity(Enum):
    """GDPR违规严重程度"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class GDPRRequirement:
    """GDPR要求"""
    article_id: str
    title: str
    description: str
    category: str
    severity: GDPRSeverity
    requirements: List[str]
    indicators: List[str]
    violations: List[str]

class GDPRComplianceChecker:
    """GDPR合规检查器"""
    
    def __init__(self):
        self.gdpr_requirements = self._initialize_gdpr_requirements()
        self.personal_data_patterns = self._initialize_personal_data_patterns()
        self.privacy_indicators = self._initialize_privacy_indicators()
        self.data_subject_rights = self._initialize_data_subject_rights()
    
    def _initialize_gdpr_requirements(self) -> Dict[str, GDPRRequirement]:
        """初始化GDPR要求"""
        return {
            "article_5": GDPRRequirement(
                article_id="5",
                title="数据处理原则",
                description="确保数据处理符合GDPR原则",
                category="Principles",
                severity=GDPRSeverity.CRITICAL,
                requirements=[
                    "合法、公平、透明",
                    "目的限制",
                    "数据最小化",
                    "准确性",
                    "存储限制",
                    "完整性和保密性"
                ],
                indicators=[
                    "lawful", "fair", "transparent", "purpose limitation",
                    "data minimization", "accuracy", "storage limitation",
                    "integrity", "confidentiality"
                ],
                violations=[
                    "数据处理不合法",
                    "缺乏透明度",
                    "目的不明确",
                    "数据过度收集",
                    "数据不准确",
                    "存储时间过长",
                    "缺乏完整性保护"
                ]
            ),
            "article_6": GDPRRequirement(
                article_id="6",
                title="处理的合法性",
                description="确保数据处理有合法基础",
                category="Lawfulness",
                severity=GDPRSeverity.CRITICAL,
                requirements=[
                    "获得数据主体同意",
                    "履行合同义务",
                    "遵守法律义务",
                    "保护重要利益",
                    "执行公共任务",
                    "追求合法利益"
                ],
                indicators=[
                    "consent", "contract", "legal obligation", "vital interests",
                    "public task", "legitimate interests", "lawful basis"
                ],
                violations=[
                    "缺乏合法处理基础",
                    "同意不明确",
                    "合同义务不明确",
                    "法律义务不明确",
                    "重要利益不明确",
                    "公共任务不明确",
                    "合法利益不明确"
                ]
            ),
            "article_7": GDPRRequirement(
                article_id="7",
                title="同意的条件",
                description="确保同意符合GDPR要求",
                category="Consent",
                severity=GDPRSeverity.HIGH,
                requirements=[
                    "明确同意",
                    "具体同意",
                    "知情同意",
                    "可撤销同意",
                    "同意记录"
                ],
                indicators=[
                    "explicit consent", "specific consent", "informed consent",
                    "withdrawable consent", "consent records", "consent management"
                ],
                violations=[
                    "同意不明确",
                    "同意不具体",
                    "缺乏知情同意",
                    "同意不可撤销",
                    "缺乏同意记录"
                ]
            ),
            "article_12": GDPRRequirement(
                article_id="12",
                title="透明信息、通信和行使数据主体权利的便利",
                description="确保数据主体权利行使的便利性",
                category="Transparency",
                severity=GDPRSeverity.HIGH,
                requirements=[
                    "提供透明信息",
                    "便于通信",
                    "便利权利行使",
                    "提供清晰信息",
                    "及时响应"
                ],
                indicators=[
                    "transparent information", "clear communication", "easy access",
                    "rights exercise", "timely response", "user-friendly"
                ],
                violations=[
                    "信息不透明",
                    "通信不便",
                    "权利行使困难",
                    "信息不清晰",
                    "响应不及时"
                ]
            ),
            "article_13": GDPRRequirement(
                article_id="13",
                title="从数据主体收集数据时的信息",
                description="确保数据主体了解数据处理信息",
                category="Information",
                severity=GDPRSeverity.HIGH,
                requirements=[
                    "提供身份信息",
                    "提供处理目的",
                    "提供法律基础",
                    "提供权利信息",
                    "提供联系方式"
                ],
                indicators=[
                    "identity information", "processing purpose", "legal basis",
                    "rights information", "contact details", "privacy notice"
                ],
                violations=[
                    "缺乏身份信息",
                    "目的不明确",
                    "法律基础不明确",
                    "权利信息缺失",
                    "联系方式缺失"
                ]
            ),
            "article_15": GDPRRequirement(
                article_id="15",
                title="数据主体的访问权",
                description="确保数据主体有权访问其个人数据",
                category="Data Subject Rights",
                severity=GDPRSeverity.HIGH,
                requirements=[
                    "确认处理",
                    "提供访问权",
                    "提供数据副本",
                    "提供处理信息",
                    "及时响应"
                ],
                indicators=[
                    "access right", "data copy", "processing information",
                    "confirmation", "timely response", "data portability"
                ],
                violations=[
                    "缺乏访问权",
                    "无法提供数据副本",
                    "处理信息不完整",
                    "响应不及时",
                    "确认处理失败"
                ]
            ),
            "article_17": GDPRRequirement(
                article_id="17",
                title="删除权（被遗忘权）",
                description="确保数据主体有权要求删除其个人数据",
                category="Data Subject Rights",
                severity=GDPRSeverity.HIGH,
                requirements=[
                    "提供删除权",
                    "及时删除",
                    "通知第三方",
                    "记录删除",
                    "处理删除请求"
                ],
                indicators=[
                    "right to erasure", "right to be forgotten", "deletion",
                    "third party notification", "deletion records", "data removal"
                ],
                violations=[
                    "缺乏删除权",
                    "删除不及时",
                    "未通知第三方",
                    "缺乏删除记录",
                    "处理删除请求失败"
                ]
            ),
            "article_25": GDPRRequirement(
                article_id="25",
                title="数据保护设计",
                description="实施数据保护设计原则",
                category="Privacy by Design",
                severity=GDPRSeverity.HIGH,
                requirements=[
                    "默认数据保护",
                    "隐私设计",
                    "技术措施",
                    "组织措施",
                    "持续改进"
                ],
                indicators=[
                    "privacy by design", "privacy by default", "technical measures",
                    "organizational measures", "continuous improvement", "data protection"
                ],
                violations=[
                    "缺乏默认数据保护",
                    "缺乏隐私设计",
                    "技术措施不足",
                    "组织措施不足",
                    "缺乏持续改进"
                ]
            ),
            "article_32": GDPRRequirement(
                article_id="32",
                title="处理的安全性",
                description="确保处理的安全性",
                category="Security",
                severity=GDPRSeverity.CRITICAL,
                requirements=[
                    "数据加密",
                    "访问控制",
                    "系统安全",
                    "定期测试",
                    "事件响应"
                ],
                indicators=[
                    "data encryption", "access control", "system security",
                    "regular testing", "incident response", "security measures"
                ],
                violations=[
                    "缺乏数据加密",
                    "访问控制不足",
                    "系统安全不足",
                    "缺乏定期测试",
                    "事件响应不足"
                ]
            ),
            "article_33": GDPRRequirement(
                article_id="33",
                title="向监管机构通知个人数据泄露",
                description="确保及时通知监管机构数据泄露",
                category="Breach Notification",
                severity=GDPRSeverity.CRITICAL,
                requirements=[
                    "及时通知",
                    "详细描述",
                    "影响评估",
                    "补救措施",
                    "记录保存"
                ],
                indicators=[
                    "timely notification", "detailed description", "impact assessment",
                    "remedial measures", "record keeping", "breach notification"
                ],
                violations=[
                    "通知不及时",
                    "描述不详细",
                    "缺乏影响评估",
                    "补救措施不足",
                    "记录保存不完整"
                ]
            ),
            "article_35": GDPRRequirement(
                article_id="35",
                title="数据保护影响评估",
                description="进行数据保护影响评估",
                category="DPIA",
                severity=GDPRSeverity.HIGH,
                requirements=[
                    "进行DPIA",
                    "识别风险",
                    "评估影响",
                    "制定措施",
                    "记录评估"
                ],
                indicators=[
                    "data protection impact assessment", "risk identification",
                    "impact assessment", "mitigation measures", "assessment records"
                ],
                violations=[
                    "缺乏DPIA",
                    "风险识别不足",
                    "影响评估不足",
                    "措施不足",
                    "评估记录不完整"
                ]
            ),
            "article_37": GDPRRequirement(
                article_id="37",
                title="数据保护官指定",
                description="指定数据保护官",
                category="DPO",
                severity=GDPRSeverity.MEDIUM,
                requirements=[
                    "指定DPO",
                    "DPO资格",
                    "DPO独立性",
                    "DPO资源",
                    "DPO培训"
                ],
                indicators=[
                    "data protection officer", "DPO appointment", "DPO qualifications",
                    "DPO independence", "DPO resources", "DPO training"
                ],
                violations=[
                    "未指定DPO",
                    "DPO资格不足",
                    "DPO缺乏独立性",
                    "DPO资源不足",
                    "DPO培训不足"
                ]
            )
        }
    
    def _initialize_personal_data_patterns(self) -> Dict[str, Dict]:
        """初始化个人数据模式"""
        return {
            "email_address": {
                "patterns": [
                    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "phone_number": {
                "patterns": [
                    r"\b\d{3}-\d{3}-\d{4}\b",
                    r"\b\+\d{1,3}\s*\d{3,4}\s*\d{3,4}\s*\d{3,4}\b"
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "name": {
                "patterns": [
                    r"\b[A-Z][a-z]+\s+[A-Z][a-z]+\b",
                    r"\bName\s*:?\s*[A-Za-z\s]+\b"
                ],
                "sensitivity": 2,
                "protection_required": "access_control"
            },
            "address": {
                "patterns": [
                    r"\bAddress\s*:?\s*[A-Za-z0-9\s,.-]+\b",
                    r"\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln)\b"
                ],
                "sensitivity": 3,
                "protection_required": "access_control"
            },
            "date_of_birth": {
                "patterns": [
                    r"\b\d{4}-\d{2}-\d{2}\b",
                    r"\b\d{2}/\d{2}/\d{4}\b",
                    r"\bDate\s*of\s*Birth\s*:?\s*\d{1,2}/\d{1,2}/\d{4}\b"
                ],
                "sensitivity": 4,
                "protection_required": "encryption"
            },
            "national_id": {
                "patterns": [
                    r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
                    r"\b[A-Z]{2}\d{6}\b",  # 其他ID
                    r"\b\d{18}\b"  # 18位身份证
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
            },
            "financial_info": {
                "patterns": [
                    r"\b\d{4}-\d{4}-\d{4}-\d{4}\b",  # 信用卡
                    r"\bAccount\s*Number\s*:?\s*\d+\b",
                    r"\bBank\s*Account\s*:?\s*\d+\b"
                ],
                "sensitivity": 5,
                "protection_required": "encryption"
            }
        }
    
    def _initialize_privacy_indicators(self) -> Dict[str, List[str]]:
        """初始化隐私指标"""
        return {
            "consent_management": [
                "consent", "agreement", "authorization", "permission",
                "opt-in", "opt-out", "withdraw", "revoke"
            ],
            "privacy_notice": [
                "privacy notice", "privacy policy", "data protection",
                "personal data", "processing", "purpose"
            ],
            "data_subject_rights": [
                "access right", "rectification", "erasure", "portability",
                "objection", "restriction", "data subject", "rights"
            ],
            "security_measures": [
                "encryption", "access control", "authentication", "authorization",
                "security", "protection", "safeguards", "measures"
            ],
            "breach_management": [
                "breach", "incident", "notification", "response",
                "recovery", "mitigation", "assessment"
            ],
            "data_protection_officer": [
                "data protection officer", "DPO", "privacy officer",
                "compliance officer", "data protection"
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
                    "提供数据副本",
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
                "description": "数据可携带权",
                "requirements": [
                    "提供数据副本",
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
    
    def check_gdpr_compliance(self, document_content: str, document_metadata: Dict = None) -> Dict[str, Any]:
        """检查GDPR合规性"""
        try:
            logger.info("开始GDPR合规检查")
            
            # 检测个人数据
            personal_data = self._detect_personal_data(document_content)
            
            # 检查GDPR要求
            compliance_results = self._check_gdpr_requirements(document_content, personal_data)
            
            # 评估隐私保护措施
            privacy_assessment = self._assess_privacy_protection(document_content)
            
            # 计算合规评分
            compliance_score = self._calculate_compliance_score(compliance_results, privacy_assessment)
            
            # 生成合规报告
            compliance_report = {
                "check_id": f"gdpr_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "document_id": document_metadata.get("document_id", "unknown") if document_metadata else "unknown",
                "check_time": datetime.now(),
                "compliance_score": compliance_score,
                "compliance_level": self._determine_compliance_level(compliance_score),
                "personal_data_found": personal_data,
                "compliance_results": compliance_results,
                "privacy_assessment": privacy_assessment,
                "violations": self._identify_violations(compliance_results),
                "recommendations": self._generate_recommendations(compliance_results, privacy_assessment),
                "risk_assessment": self._assess_risk_level(compliance_results, personal_data)
            }
            
            logger.info(f"GDPR合规检查完成，合规评分: {compliance_score}")
            return compliance_report
            
        except Exception as e:
            logger.error(f"GDPR合规检查失败: {str(e)}")
            raise
    
    def _detect_personal_data(self, content: str) -> List[Dict[str, Any]]:
        """检测个人数据"""
        detected_data = []
        
        for data_type, config in self.personal_data_patterns.items():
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
    
    def _check_gdpr_requirements(self, content: str, personal_data: List[Dict]) -> Dict[str, Any]:
        """检查GDPR要求"""
        compliance_results = {}
        
        for req_id, requirement in self.gdpr_requirements.items():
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
    
    def _check_requirement_violations(self, content: str, requirement: GDPRRequirement, indicators_found: List[str]) -> List[str]:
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
        # 计算GDPR要求评分
        requirement_scores = [result["compliance_score"] for result in compliance_results.values()]
        avg_requirement_score = sum(requirement_scores) / len(requirement_scores) if requirement_scores else 0
        
        # 计算隐私保护评分
        privacy_scores = [assessment["score"] for assessment in privacy_assessment.values()]
        avg_privacy_score = sum(privacy_scores) / len(privacy_scores) if privacy_scores else 0
        
        # 综合评分（GDPR要求70%，隐私保护30%）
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
                    recommendations.append("实施数据处理原则，确保合法、公平、透明")
                elif req_id == "article_6":
                    recommendations.append("建立合法的数据处理基础")
                elif req_id == "article_7":
                    recommendations.append("实施明确的同意机制")
                elif req_id == "article_12":
                    recommendations.append("提供透明信息和便利的权利行使")
                elif req_id == "article_13":
                    recommendations.append("提供完整的数据处理信息")
                elif req_id == "article_15":
                    recommendations.append("实施数据主体访问权")
                elif req_id == "article_17":
                    recommendations.append("实施删除权（被遗忘权）")
                elif req_id == "article_25":
                    recommendations.append("实施数据保护设计原则")
                elif req_id == "article_32":
                    recommendations.append("加强处理安全性措施")
                elif req_id == "article_33":
                    recommendations.append("建立数据泄露通知机制")
                elif req_id == "article_35":
                    recommendations.append("进行数据保护影响评估")
                elif req_id == "article_37":
                    recommendations.append("指定数据保护官")
        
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
                    recommendations.append("指定数据保护官")
        
        return list(set(recommendations))  # 去重
    
    def _assess_risk_level(self, compliance_results: Dict, personal_data: List[Dict]) -> str:
        """评估风险级别"""
        # 计算违规严重程度
        critical_violations = len([r for r in compliance_results.values() if r["severity"] == "critical" and r["status"] == "non_compliant"])
        high_violations = len([r for r in compliance_results.values() if r["severity"] == "high" and r["status"] == "non_compliant"])
        
        # 计算个人数据敏感度
        high_sensitivity_data = len([data for data in personal_data if data["sensitivity"] >= 4])
        
        # 确定风险级别
        if critical_violations > 0 or high_sensitivity_data > 5:
            return "critical"
        elif high_violations > 2 or high_sensitivity_data > 2:
            return "high"
        elif high_violations > 0 or high_sensitivity_data > 0:
            return "medium"
        else:
            return "low"
    
    def generate_gdpr_compliance_report(self, check_result: Dict[str, Any]) -> Dict[str, Any]:
        """生成GDPR合规报告"""
        return {
            "report_type": "GDPR Compliance Check Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "compliance_level": check_result["compliance_level"],
                "compliance_score": check_result["compliance_score"],
                "risk_level": check_result["risk_assessment"],
                "personal_data_count": len(check_result["personal_data_found"]),
                "violation_count": len(check_result["violations"])
            },
            "detailed_findings": check_result,
            "recommendations": check_result["recommendations"],
            "action_plan": [
                "立即处理严重违规",
                "实施建议的改进措施",
                "加强数据保护措施",
                "建立持续监控机制",
                "定期进行合规性审查"
            ],
            "compliance_timeline": {
                "immediate_actions": "1-7天",
                "short_term_improvements": "1-3个月",
                "long_term_goals": "6-12个月"
            }
        }
