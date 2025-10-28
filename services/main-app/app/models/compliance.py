"""
数据合规审计系统数据模型
定义合规分析、风险评估、敏感信息检测等相关数据模型
"""

from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from enum import Enum
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, validator
from sqlalchemy import Column, String, Integer, DateTime, Text, JSON, Boolean, ForeignKey, DECIMAL
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class RiskLevel(str, Enum):
    """风险等级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ComplianceStatus(str, Enum):
    """合规状态枚举"""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PARTIAL_COMPLIANT = "partial_compliant"
    PENDING = "pending"


class AnalysisType(str, Enum):
    """分析类型枚举"""
    COMPREHENSIVE = "comprehensive"
    SENSITIVE_DATA = "sensitive_data"
    RISK_ASSESSMENT = "risk_assessment"
    INDUSTRY_SPECIFIC = "industry_specific"


class IndustryType(str, Enum):
    """行业类型枚举"""
    HEALTHCARE = "healthcare"
    FINANCIAL = "financial"
    GENERAL = "general"
    EDUCATION = "education"
    GOVERNMENT = "government"


class SensitiveDataType(str, Enum):
    """敏感数据类型枚举"""
    PERSONAL_ID = "personal_id"
    PHONE_NUMBER = "phone_number"
    EMAIL = "email"
    BANK_ACCOUNT = "bank_account"
    CREDIT_CARD = "credit_card"
    SOCIAL_SECURITY = "social_security"
    PASSPORT = "passport"
    DRIVER_LICENSE = "driver_license"
    MEDICAL_RECORD = "medical_record"
    FINANCIAL_DATA = "financial_data"


# Pydantic 模型定义

class ComplianceRuleBase(BaseModel):
    """合规规则基础模型"""
    rule_name: str = Field(..., description="规则名称", max_length=100)
    rule_type: str = Field(..., description="规则类型", max_length=50)
    field_pattern: Optional[str] = Field(None, description="字段匹配模式")
    risk_level: RiskLevel = Field(..., description="风险等级")
    description: Optional[str] = Field(None, description="规则描述")
    industry_type: Optional[IndustryType] = Field(None, description="行业类型")
    is_active: bool = Field(True, description="是否激活")


class ComplianceRuleCreate(ComplianceRuleBase):
    """创建合规规则模型"""
    pass


class ComplianceRuleUpdate(BaseModel):
    """更新合规规则模型"""
    rule_name: Optional[str] = None
    rule_type: Optional[str] = None
    field_pattern: Optional[str] = None
    risk_level: Optional[RiskLevel] = None
    description: Optional[str] = None
    industry_type: Optional[IndustryType] = None
    is_active: Optional[bool] = None


class ComplianceRule(ComplianceRuleBase):
    """合规规则模型"""
    id: UUID = Field(default_factory=uuid4, description="规则ID")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")

    class Config:
        from_attributes = True


class SensitiveDataDetectionBase(BaseModel):
    """敏感信息检测基础模型"""
    data_type: SensitiveDataType = Field(..., description="敏感数据类型")
    field_name: Optional[str] = Field(None, description="字段名称", max_length=100)
    field_value: Optional[str] = Field(None, description="字段值")
    confidence_score: float = Field(..., description="置信度分数", ge=0.0, le=1.0)
    risk_level: RiskLevel = Field(..., description="风险等级")
    context: Optional[str] = Field(None, description="上下文信息")


class SensitiveDataDetectionCreate(SensitiveDataDetectionBase):
    """创建敏感信息检测模型"""
    analysis_id: UUID = Field(..., description="分析ID")


class SensitiveDataDetection(SensitiveDataDetectionBase):
    """敏感信息检测模型"""
    id: UUID = Field(default_factory=uuid4, description="检测ID")
    analysis_id: UUID = Field(..., description="分析ID")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")

    class Config:
        from_attributes = True


class ComplianceAnalysisBase(BaseModel):
    """合规分析基础模型"""
    document_id: UUID = Field(..., description="文档ID")
    user_id: UUID = Field(..., description="用户ID")
    analysis_type: AnalysisType = Field(..., description="分析类型")
    industry_type: Optional[IndustryType] = Field(None, description="行业类型")
    custom_rules: Optional[List[Dict[str, Any]]] = Field(None, description="自定义规则")


class ComplianceAnalysisCreate(ComplianceAnalysisBase):
    """创建合规分析模型"""
    pass


class ComplianceAnalysisUpdate(BaseModel):
    """更新合规分析模型"""
    analysis_type: Optional[AnalysisType] = None
    industry_type: Optional[IndustryType] = None
    custom_rules: Optional[List[Dict[str, Any]]] = None


class ComplianceAnalysis(ComplianceAnalysisBase):
    """合规分析模型"""
    id: UUID = Field(default_factory=uuid4, description="分析ID")
    risk_score: int = Field(..., description="风险评分", ge=0, le=100)
    risk_level: RiskLevel = Field(..., description="风险等级")
    compliance_status: ComplianceStatus = Field(..., description="合规状态")
    violations: Optional[List[Dict[str, Any]]] = Field(None, description="违规项")
    recommendations: Optional[List[Dict[str, Any]]] = Field(None, description="修复建议")
    sensitive_data: Optional[List[Dict[str, Any]]] = Field(None, description="敏感数据")
    analysis_summary: Optional[str] = Field(None, description="分析摘要")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")

    class Config:
        from_attributes = True


class ComplianceReportBase(BaseModel):
    """合规报告基础模型"""
    analysis_id: UUID = Field(..., description="分析ID")
    report_type: str = Field(..., description="报告类型", max_length=50)
    report_data: Optional[Dict[str, Any]] = Field(None, description="报告数据")
    file_path: Optional[str] = Field(None, description="文件路径", max_length=500)


class ComplianceReportCreate(ComplianceReportBase):
    """创建合规报告模型"""
    pass


class ComplianceReport(ComplianceReportBase):
    """合规报告模型"""
    id: UUID = Field(default_factory=uuid4, description="报告ID")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")

    class Config:
        from_attributes = True


class RiskAlertBase(BaseModel):
    """风险告警基础模型"""
    user_id: UUID = Field(..., description="用户ID")
    alert_type: str = Field(..., description="告警类型", max_length=50)
    severity: RiskLevel = Field(..., description="严重程度")
    title: str = Field(..., description="告警标题", max_length=200)
    description: str = Field(..., description="告警描述")
    source: Optional[str] = Field(None, description="告警来源", max_length=100)
    is_resolved: bool = Field(False, description="是否已解决")


class RiskAlertCreate(RiskAlertBase):
    """创建风险告警模型"""
    pass


class RiskAlertUpdate(BaseModel):
    """更新风险告警模型"""
    is_resolved: Optional[bool] = None
    resolution_notes: Optional[str] = None


class RiskAlert(RiskAlertBase):
    """风险告警模型"""
    id: UUID = Field(default_factory=uuid4, description="告警ID")
    resolution_notes: Optional[str] = Field(None, description="解决说明")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")

    class Config:
        from_attributes = True


class ComplianceStatistics(BaseModel):
    """合规统计模型"""
    total_analyses: int = Field(..., description="总分析数")
    compliant_analyses: int = Field(..., description="合规分析数")
    non_compliant_analyses: int = Field(..., description="不合规分析数")
    high_risk_analyses: int = Field(..., description="高风险分析数")
    average_risk_score: float = Field(..., description="平均风险评分")
    risk_distribution: Dict[str, int] = Field(..., description="风险分布")
    industry_distribution: Dict[str, int] = Field(..., description="行业分布")
    violation_types: Dict[str, int] = Field(..., description="违规类型分布")


# SQLAlchemy 模型定义

class ComplianceRuleDB(Base):
    """合规规则数据库模型"""
    __tablename__ = "compliance_rules"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid4)
    rule_name = Column(String(100), nullable=False)
    rule_type = Column(String(50), nullable=False)
    field_pattern = Column(Text)
    risk_level = Column(String(20), nullable=False)
    description = Column(Text)
    industry_type = Column(String(50))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ComplianceAnalysisDB(Base):
    """合规分析数据库模型"""
    __tablename__ = "compliance_analysis"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid4)
    document_id = Column(PostgresUUID(as_uuid=True), nullable=False)
    user_id = Column(PostgresUUID(as_uuid=True), nullable=False)
    analysis_type = Column(String(50), nullable=False)
    industry_type = Column(String(50))
    risk_score = Column(Integer, nullable=False)
    risk_level = Column(String(20), nullable=False)
    compliance_status = Column(String(20), nullable=False)
    violations = Column(JSON)
    recommendations = Column(JSON)
    sensitive_data = Column(JSON)
    analysis_summary = Column(Text)
    custom_rules = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SensitiveDataDetectionDB(Base):
    """敏感信息检测数据库模型"""
    __tablename__ = "sensitive_data_detection"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid4)
    analysis_id = Column(PostgresUUID(as_uuid=True), nullable=False)
    data_type = Column(String(50), nullable=False)
    field_name = Column(String(100))
    field_value = Column(Text)
    confidence_score = Column(DECIMAL(3, 2), nullable=False)
    risk_level = Column(String(20), nullable=False)
    context = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class ComplianceReportDB(Base):
    """合规报告数据库模型"""
    __tablename__ = "compliance_reports"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid4)
    analysis_id = Column(PostgresUUID(as_uuid=True), nullable=False)
    report_type = Column(String(50), nullable=False)
    report_data = Column(JSON)
    file_path = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)


class RiskAlertDB(Base):
    """风险告警数据库模型"""
    __tablename__ = "risk_alerts"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(PostgresUUID(as_uuid=True), nullable=False)
    alert_type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    source = Column(String(100))
    is_resolved = Column(Boolean, default=False)
    resolution_notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# 请求和响应模型

class ComplianceAnalysisRequest(BaseModel):
    """合规分析请求模型"""
    document_id: Optional[UUID] = Field(None, description="文档ID")
    document_content: Optional[str] = Field(None, description="文档内容")
    analysis_type: AnalysisType = Field(AnalysisType.COMPREHENSIVE, description="分析类型")
    industry_type: Optional[IndustryType] = Field(None, description="行业类型")
    custom_rules: Optional[List[Dict[str, Any]]] = Field(None, description="自定义规则")


class ComplianceAnalysisResponse(BaseModel):
    """合规分析响应模型"""
    analysis_id: UUID = Field(..., description="分析ID")
    risk_score: int = Field(..., description="风险评分")
    risk_level: RiskLevel = Field(..., description="风险等级")
    compliance_status: ComplianceStatus = Field(..., description="合规状态")
    violations: List[Dict[str, Any]] = Field(..., description="违规项")
    recommendations: List[Dict[str, Any]] = Field(..., description="修复建议")
    sensitive_data: List[Dict[str, Any]] = Field(..., description="敏感数据")
    analysis_summary: str = Field(..., description="分析摘要")
    created_at: datetime = Field(..., description="创建时间")


class ComplianceReportRequest(BaseModel):
    """合规报告请求模型"""
    analysis_id: UUID = Field(..., description="分析ID")
    report_type: str = Field(..., description="报告类型")
    format: str = Field("pdf", description="导出格式")


class ComplianceReportResponse(BaseModel):
    """合规报告响应模型"""
    report_id: UUID = Field(..., description="报告ID")
    file_path: Optional[str] = Field(None, description="文件路径")
    download_url: Optional[str] = Field(None, description="下载链接")
    created_at: datetime = Field(..., description="创建时间")


class RiskAlertRequest(BaseModel):
    """风险告警请求模型"""
    user_id: UUID = Field(..., description="用户ID")
    alert_type: str = Field(..., description="告警类型")
    severity: RiskLevel = Field(..., description="严重程度")
    title: str = Field(..., description="告警标题")
    description: str = Field(..., description="告警描述")
    source: Optional[str] = Field(None, description="告警来源")


class RiskAlertResponse(BaseModel):
    """风险告警响应模型"""
    alert_id: UUID = Field(..., description="告警ID")
    is_resolved: bool = Field(..., description="是否已解决")
    created_at: datetime = Field(..., description="创建时间")


# 验证器函数

def validate_risk_score(risk_score: int) -> int:
    """验证风险评分"""
    if not 0 <= risk_score <= 100:
        raise ValueError("风险评分必须在0-100之间")
    return risk_score


def validate_confidence_score(confidence_score: float) -> float:
    """验证置信度分数"""
    if not 0.0 <= confidence_score <= 1.0:
        raise ValueError("置信度分数必须在0.0-1.0之间")
    return confidence_score


# 模型转换函数

def compliance_rule_db_to_pydantic(db_rule: ComplianceRuleDB) -> ComplianceRule:
    """将数据库模型转换为Pydantic模型"""
    return ComplianceRule(
        id=db_rule.id,
        rule_name=db_rule.rule_name,
        rule_type=db_rule.rule_type,
        field_pattern=db_rule.field_pattern,
        risk_level=RiskLevel(db_rule.risk_level),
        description=db_rule.description,
        industry_type=IndustryType(db_rule.industry_type) if db_rule.industry_type else None,
        is_active=db_rule.is_active,
        created_at=db_rule.created_at,
        updated_at=db_rule.updated_at
    )


def compliance_analysis_db_to_pydantic(db_analysis: ComplianceAnalysisDB) -> ComplianceAnalysis:
    """将数据库模型转换为Pydantic模型"""
    return ComplianceAnalysis(
        id=db_analysis.id,
        document_id=db_analysis.document_id,
        user_id=db_analysis.user_id,
        analysis_type=AnalysisType(db_analysis.analysis_type),
        industry_type=IndustryType(db_analysis.industry_type) if db_analysis.industry_type else None,
        risk_score=db_analysis.risk_score,
        risk_level=RiskLevel(db_analysis.risk_level),
        compliance_status=ComplianceStatus(db_analysis.compliance_status),
        violations=db_analysis.violations,
        recommendations=db_analysis.recommendations,
        sensitive_data=db_analysis.sensitive_data,
        analysis_summary=db_analysis.analysis_summary,
        custom_rules=db_analysis.custom_rules,
        created_at=db_analysis.created_at,
        updated_at=db_analysis.updated_at
    )
