"""
反洗钱检测服务
专门用于反洗钱(AML)检测的模块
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

class AMLAlertType(Enum):
    """反洗钱告警类型"""
    SUSPICIOUS_TRANSACTION = "suspicious_transaction"
    STRUCTURING = "structuring"
    HIGH_RISK_CUSTOMER = "high_risk_customer"
    UNUSUAL_PATTERN = "unusual_pattern"
    SANCTIONS_MATCH = "sanctions_match"
    PEP_EXPOSURE = "pep_exposure"

class AMLRiskLevel(Enum):
    """反洗钱风险级别"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class AMLAlert:
    """反洗钱告警"""
    alert_id: str
    alert_type: AMLAlertType
    risk_level: AMLRiskLevel
    risk_score: float
    description: str
    suspicious_activities: List[str]
    customer_id: Optional[str] = None
    transaction_amount: Optional[float] = None
    detection_rules: List[str] = None
    timestamp: datetime = None
    status: str = "active"

@dataclass
class TransactionPattern:
    """交易模式"""
    pattern_id: str
    pattern_name: str
    description: str
    risk_factors: List[str]
    threshold_amount: float
    threshold_count: int
    time_window: int  # 时间窗口（小时）

class AMLDetectionService:
    """反洗钱检测服务类"""
    
    def __init__(self):
        self.aml_rules = self._initialize_aml_rules()
        self.suspicious_patterns = self._initialize_suspicious_patterns()
        self.high_risk_indicators = self._initialize_high_risk_indicators()
        self.sanctions_lists = self._initialize_sanctions_lists()
        self.pep_lists = self._initialize_pep_lists()
    
    def _initialize_aml_rules(self) -> Dict[str, Dict]:
        """初始化反洗钱规则"""
        return {
            "large_cash_transaction": {
                "name": "大额现金交易",
                "description": "检测超过阈值的大额现金交易",
                "threshold_amount": 10000.0,
                "risk_factors": ["high_amount", "cash", "unusual_timing"],
                "severity": "high"
            },
            "structuring": {
                "name": "结构化活动",
                "description": "检测故意拆分交易以规避报告要求",
                "threshold_amount": 3000.0,
                "threshold_count": 3,
                "time_window": 24,  # 24小时
                "risk_factors": ["structuring", "frequent", "round_amounts"],
                "severity": "high"
            },
            "international_transfer": {
                "name": "国际转账",
                "description": "检测高风险国家的国际转账",
                "high_risk_countries": ["iran", "north korea", "syria", "cuba"],
                "risk_factors": ["international", "high_risk_country"],
                "severity": "medium"
            },
            "unusual_pattern": {
                "name": "异常交易模式",
                "description": "检测不符合客户正常行为的交易模式",
                "risk_factors": ["unusual_timing", "unusual_amount", "unusual_frequency"],
                "severity": "medium"
            },
            "pep_transaction": {
                "name": "政治敏感人物交易",
                "description": "检测政治敏感人物相关交易",
                "risk_factors": ["pep", "high_risk_person"],
                "severity": "critical"
            },
            "sanctions_match": {
                "name": "制裁名单匹配",
                "description": "检测与制裁名单的匹配",
                "risk_factors": ["sanctions", "prohibited_entity"],
                "severity": "critical"
            }
        }
    
    def _initialize_suspicious_patterns(self) -> Dict[str, TransactionPattern]:
        """初始化可疑模式"""
        return {
            "round_amount_pattern": TransactionPattern(
                pattern_id="round_amount",
                pattern_name="整数金额模式",
                description="频繁的整数金额交易",
                risk_factors=["round_amounts", "frequent"],
                threshold_amount=1000.0,
                threshold_count=5,
                time_window=24
            ),
            "same_day_multiple": TransactionPattern(
                pattern_id="same_day_multiple",
                pattern_name="同日多次交易",
                description="同一天内多次交易",
                risk_factors=["frequent", "same_day"],
                threshold_amount=500.0,
                threshold_count=3,
                time_window=24
            ),
            "weekend_transaction": TransactionPattern(
                pattern_id="weekend_transaction",
                pattern_name="周末交易",
                description="非工作时间的交易",
                risk_factors=["unusual_timing", "weekend"],
                threshold_amount=2000.0,
                threshold_count=1,
                time_window=48
            ),
            "rapid_succession": TransactionPattern(
                pattern_id="rapid_succession",
                pattern_name="快速连续交易",
                description="短时间内连续交易",
                risk_factors=["rapid", "successive"],
                threshold_amount=1000.0,
                threshold_count=3,
                time_window=2
            )
        }
    
    def _initialize_high_risk_indicators(self) -> Dict[str, List[str]]:
        """初始化高风险指标"""
        return {
            "geographic_risk": [
                "high_risk_country", "sanctions_country", "tax_haven",
                "offshore", "conflict_zone", "terrorism_financing"
            ],
            "customer_risk": [
                "pep", "politically_exposed", "high_risk_occupation",
                "cash_intensive_business", "money_service_business"
            ],
            "transaction_risk": [
                "large_amount", "unusual_pattern", "structuring",
                "international", "cash", "third_party"
            ],
            "behavioral_risk": [
                "unusual_timing", "unusual_frequency", "unusual_amount",
                "unusual_location", "unusual_method"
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
    
    def _initialize_pep_lists(self) -> Dict[str, List[str]]:
        """初始化政治敏感人物名单"""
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
    
    def detect_aml_activities(self, transaction_data: List[Dict], customer_data: Dict = None) -> List[AMLAlert]:
        """检测反洗钱活动"""
        try:
            logger.info("开始反洗钱检测")
            
            alerts = []
            
            # 检测大额现金交易
            large_cash_alerts = self._detect_large_cash_transactions(transaction_data)
            alerts.extend(large_cash_alerts)
            
            # 检测结构化活动
            structuring_alerts = self._detect_structuring_activities(transaction_data)
            alerts.extend(structuring_alerts)
            
            # 检测国际转账
            international_alerts = self._detect_international_transfers(transaction_data)
            alerts.extend(international_alerts)
            
            # 检测异常模式
            pattern_alerts = self._detect_unusual_patterns(transaction_data)
            alerts.extend(pattern_alerts)
            
            # 检测高风险客户
            if customer_data:
                customer_alerts = self._detect_high_risk_customer(customer_data)
                alerts.extend(customer_alerts)
            
            # 检测制裁名单匹配
            sanctions_alerts = self._detect_sanctions_matches(transaction_data, customer_data)
            alerts.extend(sanctions_alerts)
            
            # 检测政治敏感人物
            pep_alerts = self._detect_pep_exposure(customer_data)
            alerts.extend(pep_alerts)
            
            logger.info(f"反洗钱检测完成，发现 {len(alerts)} 个告警")
            return alerts
            
        except Exception as e:
            logger.error(f"反洗钱检测失败: {str(e)}")
            raise
    
    def _detect_large_cash_transactions(self, transaction_data: List[Dict]) -> List[AMLAlert]:
        """检测大额现金交易"""
        alerts = []
        threshold = self.aml_rules["large_cash_transaction"]["threshold_amount"]
        
        for transaction in transaction_data:
            amount = transaction.get("amount", 0)
            transaction_type = transaction.get("type", "").lower()
            
            if amount >= threshold and "cash" in transaction_type:
                alert = AMLAlert(
                    alert_id=f"aml_large_cash_{uuid.uuid4().hex[:8]}",
                    alert_type=AMLAlertType.SUSPICIOUS_TRANSACTION,
                    risk_level=AMLRiskLevel.HIGH,
                    risk_score=8.5,
                    description=f"检测到大额现金交易: ${amount}",
                    suspicious_activities=[f"大额现金交易: ${amount}"],
                    customer_id=transaction.get("customer_id"),
                    transaction_amount=amount,
                    detection_rules=["large_cash_transaction"],
                    timestamp=datetime.now()
                )
                alerts.append(alert)
        
        return alerts
    
    def _detect_structuring_activities(self, transaction_data: List[Dict]) -> List[AMLAlert]:
        """检测结构化活动"""
        alerts = []
        rule = self.aml_rules["structuring"]
        threshold_amount = rule["threshold_amount"]
        threshold_count = rule["threshold_count"]
        time_window = rule["time_window"]
        
        # 按日期分组交易
        transactions_by_date = {}
        for transaction in transaction_data:
            date = transaction.get("date", "")
            if date not in transactions_by_date:
                transactions_by_date[date] = []
            transactions_by_date[date].append(transaction)
        
        # 检查结构化模式
        for date, transactions in transactions_by_date.items():
            cash_transactions = [t for t in transactions if "cash" in t.get("type", "").lower()]
            total_amount = sum(t.get("amount", 0) for t in cash_transactions)
            
            if len(cash_transactions) >= threshold_count and total_amount >= threshold_amount * threshold_count:
                alert = AMLAlert(
                    alert_id=f"aml_structuring_{uuid.uuid4().hex[:8]}",
                    alert_type=AMLAlertType.STRUCTURING,
                    risk_level=AMLRiskLevel.HIGH,
                    risk_score=9.0,
                    description=f"检测到结构化活动: {len(cash_transactions)}笔交易，总金额${total_amount}",
                    suspicious_activities=[f"结构化活动: {len(cash_transactions)}笔交易"],
                    customer_id=transactions[0].get("customer_id") if transactions else None,
                    transaction_amount=total_amount,
                    detection_rules=["structuring"],
                    timestamp=datetime.now()
                )
                alerts.append(alert)
        
        return alerts
    
    def _detect_international_transfers(self, transaction_data: List[Dict]) -> List[AMLAlert]:
        """检测国际转账"""
        alerts = []
        high_risk_countries = self.aml_rules["international_transfer"]["high_risk_countries"]
        
        for transaction in transaction_data:
            destination_country = transaction.get("destination_country", "").lower()
            amount = transaction.get("amount", 0)
            
            if any(country in destination_country for country in high_risk_countries):
                alert = AMLAlert(
                    alert_id=f"aml_international_{uuid.uuid4().hex[:8]}",
                    alert_type=AMLAlertType.SUSPICIOUS_TRANSACTION,
                    risk_level=AMLRiskLevel.MEDIUM,
                    risk_score=6.5,
                    description=f"检测到高风险国家转账: {destination_country}",
                    suspicious_activities=[f"高风险国家转账: {destination_country}"],
                    customer_id=transaction.get("customer_id"),
                    transaction_amount=amount,
                    detection_rules=["international_transfer"],
                    timestamp=datetime.now()
                )
                alerts.append(alert)
        
        return alerts
    
    def _detect_unusual_patterns(self, transaction_data: List[Dict]) -> List[AMLAlert]:
        """检测异常模式"""
        alerts = []
        
        for pattern_id, pattern in self.suspicious_patterns.items():
            pattern_alerts = self._check_transaction_pattern(transaction_data, pattern)
            alerts.extend(pattern_alerts)
        
        return alerts
    
    def _check_transaction_pattern(self, transaction_data: List[Dict], pattern: TransactionPattern) -> List[AMLAlert]:
        """检查交易模式"""
        alerts = []
        
        # 按时间窗口分组交易
        transactions_by_window = {}
        for transaction in transaction_data:
            timestamp = transaction.get("timestamp", datetime.now())
            window_key = timestamp.strftime("%Y-%m-%d-%H")
            if window_key not in transactions_by_window:
                transactions_by_window[window_key] = []
            transactions_by_window[window_key].append(transaction)
        
        # 检查模式
        for window, transactions in transactions_by_window.items():
            if len(transactions) >= pattern.threshold_count:
                total_amount = sum(t.get("amount", 0) for t in transactions)
                if total_amount >= pattern.threshold_amount:
                    alert = AMLAlert(
                        alert_id=f"aml_pattern_{uuid.uuid4().hex[:8]}",
                        alert_type=AMLAlertType.UNUSUAL_PATTERN,
                        risk_level=AMLRiskLevel.MEDIUM,
                        risk_score=7.0,
                        description=f"检测到异常模式: {pattern.pattern_name}",
                        suspicious_activities=[f"异常模式: {pattern.pattern_name}"],
                        customer_id=transactions[0].get("customer_id") if transactions else None,
                        transaction_amount=total_amount,
                        detection_rules=[pattern.pattern_id],
                        timestamp=datetime.now()
                    )
                    alerts.append(alert)
        
        return alerts
    
    def _detect_high_risk_customer(self, customer_data: Dict) -> List[AMLAlert]:
        """检测高风险客户"""
        alerts = []
        customer_id = customer_data.get("customer_id", "unknown")
        
        # 检查客户类型
        customer_type = customer_data.get("type", "").lower()
        if "pep" in customer_type or "politically_exposed" in customer_type:
            alert = AMLAlert(
                alert_id=f"aml_pep_{uuid.uuid4().hex[:8]}",
                alert_type=AMLAlertType.PEP_EXPOSURE,
                risk_level=AMLRiskLevel.CRITICAL,
                risk_score=9.5,
                description="检测到政治敏感人物",
                suspicious_activities=["政治敏感人物"],
                customer_id=customer_id,
                detection_rules=["pep_detection"],
                timestamp=datetime.now()
            )
            alerts.append(alert)
        
        # 检查业务类型
        business_type = customer_data.get("business_type", "").lower()
        if "cash" in business_type or "money_service" in business_type:
            alert = AMLAlert(
                alert_id=f"aml_high_risk_{uuid.uuid4().hex[:8]}",
                alert_type=AMLAlertType.HIGH_RISK_CUSTOMER,
                risk_level=AMLRiskLevel.HIGH,
                risk_score=8.0,
                description="检测到高风险客户类型",
                suspicious_activities=["高风险客户类型"],
                customer_id=customer_id,
                detection_rules=["high_risk_customer"],
                timestamp=datetime.now()
            )
            alerts.append(alert)
        
        return alerts
    
    def _detect_sanctions_matches(self, transaction_data: List[Dict], customer_data: Dict = None) -> List[AMLAlert]:
        """检测制裁名单匹配"""
        alerts = []
        
        # 检查客户数据
        if customer_data:
            customer_name = customer_data.get("name", "").lower()
            for list_name, sanctions in self.sanctions_lists.items():
                for sanction in sanctions:
                    if sanction.lower() in customer_name:
                        alert = AMLAlert(
                            alert_id=f"aml_sanctions_{uuid.uuid4().hex[:8]}",
                            alert_type=AMLAlertType.SANCTIONS_MATCH,
                            risk_level=AMLRiskLevel.CRITICAL,
                            risk_score=10.0,
                            description=f"检测到制裁名单匹配: {sanction}",
                            suspicious_activities=[f"制裁名单匹配: {sanction}"],
                            customer_id=customer_data.get("customer_id"),
                            detection_rules=["sanctions_match"],
                            timestamp=datetime.now()
                        )
                        alerts.append(alert)
        
        return alerts
    
    def _detect_pep_exposure(self, customer_data: Dict) -> List[AMLAlert]:
        """检测政治敏感人物暴露"""
        alerts = []
        
        if not customer_data:
            return alerts
        
        customer_name = customer_data.get("name", "").lower()
        customer_title = customer_data.get("title", "").lower()
        
        # 检查政治敏感人物指标
        for category, pep_indicators in self.pep_lists.items():
            for indicator in pep_indicators:
                if indicator.lower() in customer_name or indicator.lower() in customer_title:
                    alert = AMLAlert(
                        alert_id=f"aml_pep_{uuid.uuid4().hex[:8]}",
                        alert_type=AMLAlertType.PEP_EXPOSURE,
                        risk_level=AMLRiskLevel.CRITICAL,
                        risk_score=9.5,
                        description=f"检测到政治敏感人物指标: {indicator}",
                        suspicious_activities=[f"政治敏感人物指标: {indicator}"],
                        customer_id=customer_data.get("customer_id"),
                        detection_rules=["pep_detection"],
                        timestamp=datetime.now()
                    )
                    alerts.append(alert)
        
        return alerts
    
    def assess_aml_risk(self, alerts: List[AMLAlert]) -> Dict[str, Any]:
        """评估反洗钱风险"""
        if not alerts:
            return {
                "overall_risk_level": "low",
                "risk_score": 0.0,
                "alert_count": 0,
                "critical_alerts": 0,
                "high_alerts": 0,
                "medium_alerts": 0
            }
        
        # 计算风险评分
        total_risk_score = sum(alert.risk_score for alert in alerts)
        avg_risk_score = total_risk_score / len(alerts)
        
        # 统计告警级别
        critical_alerts = len([alert for alert in alerts if alert.risk_level == AMLRiskLevel.CRITICAL])
        high_alerts = len([alert for alert in alerts if alert.risk_level == AMLRiskLevel.HIGH])
        medium_alerts = len([alert for alert in alerts if alert.risk_level == AMLRiskLevel.MEDIUM])
        
        # 确定总体风险级别
        if critical_alerts > 0 or avg_risk_score >= 9.0:
            overall_risk_level = "critical"
        elif high_alerts > 0 or avg_risk_score >= 7.0:
            overall_risk_level = "high"
        elif medium_alerts > 0 or avg_risk_score >= 5.0:
            overall_risk_level = "medium"
        else:
            overall_risk_level = "low"
        
        return {
            "overall_risk_level": overall_risk_level,
            "risk_score": avg_risk_score,
            "alert_count": len(alerts),
            "critical_alerts": critical_alerts,
            "high_alerts": high_alerts,
            "medium_alerts": medium_alerts,
            "alerts_by_type": self._group_alerts_by_type(alerts)
        }
    
    def _group_alerts_by_type(self, alerts: List[AMLAlert]) -> Dict[str, int]:
        """按类型分组告警"""
        alerts_by_type = {}
        for alert in alerts:
            alert_type = alert.alert_type.value
            alerts_by_type[alert_type] = alerts_by_type.get(alert_type, 0) + 1
        return alerts_by_type
    
    def generate_aml_report(self, detection_results: Dict[str, Any]) -> Dict[str, Any]:
        """生成反洗钱报告"""
        return {
            "report_type": "AML Detection Report",
            "generated_at": datetime.now(),
            "executive_summary": {
                "total_alerts": len(detection_results.get("alerts", [])),
                "risk_level": detection_results.get("risk_assessment", {}).get("overall_risk_level", "unknown"),
                "risk_score": detection_results.get("risk_assessment", {}).get("risk_score", 0),
                "critical_alerts": detection_results.get("risk_assessment", {}).get("critical_alerts", 0)
            },
            "detailed_findings": detection_results,
            "recommendations": self._generate_aml_recommendations(detection_results),
            "action_plan": [
                "立即调查严重告警",
                "加强客户尽职调查",
                "实施增强监控",
                "更新风险评估",
                "建立持续监控机制"
            ],
            "compliance_requirements": [
                "反洗钱法规要求",
                "客户尽职调查要求",
                "可疑交易报告要求",
                "记录保存要求"
            ]
        }
    
    def _generate_aml_recommendations(self, detection_results: Dict[str, Any]) -> List[str]:
        """生成反洗钱建议"""
        recommendations = []
        
        alerts = detection_results.get("alerts", [])
        risk_assessment = detection_results.get("risk_assessment", {})
        
        # 基于风险级别生成建议
        risk_level = risk_assessment.get("overall_risk_level", "low")
        
        if risk_level == "critical":
            recommendations.extend([
                "立即冻结相关账户",
                "启动紧急调查程序",
                "通知执法部门",
                "实施最高级别监控"
            ])
        elif risk_level == "high":
            recommendations.extend([
                "加强客户尽职调查",
                "实施增强监控",
                "考虑限制账户活动",
                "进行深度风险评估"
            ])
        elif risk_level == "medium":
            recommendations.extend([
                "增加监控频率",
                "更新客户风险评级",
                "加强交易监控",
                "定期审查客户信息"
            ])
        else:
            recommendations.extend([
                "保持常规监控",
                "定期更新风险评估",
                "持续改进检测规则"
            ])
        
        # 基于告警类型生成建议
        alert_types = set(alert.alert_type.value for alert in alerts)
        
        if "suspicious_transaction" in alert_types:
            recommendations.append("加强交易监控和分析")
        
        if "structuring" in alert_types:
            recommendations.append("实施结构化活动检测")
        
        if "pep_exposure" in alert_types:
            recommendations.append("加强政治敏感人物筛查")
        
        if "sanctions_match" in alert_types:
            recommendations.append("更新制裁名单筛查")
        
        return list(set(recommendations))  # 去重
