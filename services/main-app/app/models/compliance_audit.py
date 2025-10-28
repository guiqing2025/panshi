"""
数据合规审计数据库模型
基于corereq.md中定义的数据库表结构实现
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, DECIMAL, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Optional, List, Dict, Any

Base = declarative_base()


class ComplianceRule(Base):
    """合规规则表"""
    __tablename__ = "compliance_rules"
    
    rule_id = Column(Integer, primary_key=True, index=True)
    rule_name = Column(String(100), nullable=False, comment="规则名称")
    rule_type = Column(String(50), nullable=False, comment="规则类型：PII, SENSITIVE, RETENTION等")
    field_pattern = Column(String(200), comment="匹配字段的正则表达式")
    risk_level = Column(String(20), nullable=False, comment="风险等级：HIGH, MEDIUM, LOW")
    description = Column(Text, comment="规则描述")
    industry_type = Column(String(50), comment="适用行业类型")
    standard = Column(String(50), comment="适用标准：GDPR, PIPL, HIPAA等")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    # 关联关系
    compliance_checks = relationship("ComplianceCheck", back_populates="rule")


class UploadedData(Base):
    """上传数据表"""
    __tablename__ = "uploaded_data"
    
    data_id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String(200), nullable=False, comment="文件名")
    file_path = Column(String(500), comment="文件路径")
    file_size = Column(Integer, comment="文件大小（字节）")
    file_type = Column(String(50), comment="文件类型")
    upload_time = Column(DateTime, default=datetime.utcnow, comment="上传时间")
    status = Column(String(20), default='PENDING', comment="处理状态：PENDING, PROCESSING, COMPLETED, FAILED")
    user_id = Column(String(100), comment="上传用户ID")
    total_rows = Column(Integer, default=0, comment="总行数")
    processed_rows = Column(Integer, default=0, comment="已处理行数")
    error_message = Column(Text, comment="错误信息")
    
    # 关联关系
    data_rows = relationship("DataRow", back_populates="uploaded_data", cascade="all, delete-orphan")
    compliance_checks = relationship("ComplianceCheck", back_populates="uploaded_data")
    audit_reports = relationship("AuditReport", back_populates="uploaded_data")


class DataRow(Base):
    """数据行表（存储具体的上传数据）"""
    __tablename__ = "data_rows"
    
    row_id = Column(Integer, primary_key=True, index=True)
    data_id = Column(Integer, ForeignKey("uploaded_data.data_id"), nullable=False)
    row_number = Column(Integer, nullable=False, comment="行号")
    field_name = Column(String(100), nullable=False, comment="字段名")
    field_value = Column(Text, comment="字段值")
    field_type = Column(String(50), comment="字段类型")
    is_sensitive = Column(Boolean, default=False, comment="是否敏感信息")
    sensitivity_level = Column(String(20), comment="敏感级别")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    
    # 关联关系
    uploaded_data = relationship("UploadedData", back_populates="data_rows")
    compliance_checks = relationship("ComplianceCheck", back_populates="data_row")


class ComplianceCheck(Base):
    """检测结果表"""
    __tablename__ = "compliance_checks"
    
    check_id = Column(Integer, primary_key=True, index=True)
    data_id = Column(Integer, ForeignKey("uploaded_data.data_id"), nullable=False)
    row_id = Column(Integer, ForeignKey("data_rows.row_id"), nullable=False)
    rule_id = Column(Integer, ForeignKey("compliance_rules.rule_id"), nullable=False)
    field_name = Column(String(100), nullable=False, comment="检测字段名")
    field_value = Column(Text, comment="检测字段值")
    is_compliant = Column(Boolean, nullable=False, comment="是否合规")
    violation_reason = Column(Text, comment="违规原因")
    risk_score = Column(Integer, default=0, comment="风险评分")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检测时间")
    check_method = Column(String(50), comment="检测方法")
    confidence_score = Column(DECIMAL(5, 2), comment="置信度评分")
    remediation_suggestion = Column(Text, comment="修复建议")
    
    # 关联关系
    uploaded_data = relationship("UploadedData", back_populates="compliance_checks")
    data_row = relationship("DataRow", back_populates="compliance_checks")
    rule = relationship("ComplianceRule", back_populates="compliance_checks")


class AuditReport(Base):
    """审计报告表"""
    __tablename__ = "audit_reports"
    
    report_id = Column(Integer, primary_key=True, index=True)
    data_id = Column(Integer, ForeignKey("uploaded_data.data_id"), nullable=False)
    total_rows = Column(Integer, default=0, comment="总行数")
    total_violations = Column(Integer, default=0, comment="总违规数")
    high_risk_count = Column(Integer, default=0, comment="高风险数量")
    medium_risk_count = Column(Integer, default=0, comment="中风险数量")
    low_risk_count = Column(Integer, default=0, comment="低风险数量")
    overall_risk_score = Column(DECIMAL(5, 2), comment="总体风险评分")
    compliance_score = Column(DECIMAL(5, 2), comment="合规评分")
    report_generated_at = Column(DateTime, default=datetime.utcnow, comment="报告生成时间")
    report_content = Column(JSON, comment="报告内容（JSON格式）")
    summary = Column(Text, comment="报告摘要")
    recommendations = Column(Text, comment="改进建议")
    user_id = Column(String(100), comment="生成用户ID")
    
    # 关联关系
    uploaded_data = relationship("UploadedData", back_populates="audit_reports")


class ComplianceAnalysisSession(Base):
    """合规分析会话表"""
    __tablename__ = "compliance_analysis_sessions"
    
    session_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(100), nullable=False, comment="用户ID")
    session_name = Column(String(200), comment="会话名称")
    analysis_type = Column(String(50), comment="分析类型")
    industry_type = Column(String(50), comment="行业类型")
    standards_checked = Column(JSON, comment="检查的标准列表")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    completed_at = Column(DateTime, comment="完成时间")
    status = Column(String(20), default='ACTIVE', comment="会话状态")
    total_documents = Column(Integer, default=0, comment="总文档数")
    processed_documents = Column(Integer, default=0, comment="已处理文档数")
    
    # 关联关系
    analysis_results = relationship("ComplianceAnalysisResult", back_populates="session")


class ComplianceAnalysisResult(Base):
    """合规分析结果表"""
    __tablename__ = "compliance_analysis_results"
    
    result_id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("compliance_analysis_sessions.session_id"), nullable=False)
    document_id = Column(String(100), comment="文档ID")
    document_name = Column(String(200), comment="文档名称")
    analysis_timestamp = Column(DateTime, default=datetime.utcnow, comment="分析时间")
    overall_risk_level = Column(String(20), comment="总体风险等级")
    risk_score = Column(Integer, comment="风险评分")
    compliance_score = Column(Integer, comment="合规评分")
    violations_count = Column(Integer, default=0, comment="违规数量")
    sensitive_data_count = Column(Integer, default=0, comment="敏感数据数量")
    analysis_result = Column(JSON, comment="分析结果（JSON格式）")
    recommendations = Column(Text, comment="改进建议")
    status = Column(String(20), default='COMPLETED', comment="分析状态")
    
    # 关联关系
    session = relationship("ComplianceAnalysisSession", back_populates="analysis_results")


# 数据模型类定义
class ComplianceRuleCreate:
    """创建合规规则请求模型"""
    def __init__(self, rule_name: str, rule_type: str, field_pattern: str, 
                 risk_level: str, description: str, industry_type: str = None, 
                 standard: str = None):
        self.rule_name = rule_name
        self.rule_type = rule_type
        self.field_pattern = field_pattern
        self.risk_level = risk_level
        self.description = description
        self.industry_type = industry_type
        self.standard = standard


class ComplianceRuleUpdate:
    """更新合规规则请求模型"""
    def __init__(self, rule_name: str = None, rule_type: str = None, 
                 field_pattern: str = None, risk_level: str = None, 
                 description: str = None, is_active: bool = None):
        self.rule_name = rule_name
        self.rule_type = rule_type
        self.field_pattern = field_pattern
        self.risk_level = risk_level
        self.description = description
        self.is_active = is_active


class DataUploadRequest:
    """数据上传请求模型"""
    def __init__(self, file_name: str, file_path: str, file_size: int, 
                 file_type: str, user_id: str):
        self.file_name = file_name
        self.file_path = file_path
        self.file_size = file_size
        self.file_type = file_type
        self.user_id = user_id


class ComplianceCheckRequest:
    """合规检查请求模型"""
    def __init__(self, data_id: int, rule_ids: List[int] = None, 
                 check_all_rules: bool = True):
        self.data_id = data_id
        self.rule_ids = rule_ids
        self.check_all_rules = check_all_rules


class AuditReportRequest:
    """审计报告请求模型"""
    def __init__(self, data_id: int, include_recommendations: bool = True,
                 report_format: str = "json"):
        self.data_id = data_id
        self.include_recommendations = include_recommendations
        self.report_format = report_format


class ComplianceAnalysisSessionRequest:
    """合规分析会话请求模型"""
    def __init__(self, user_id: str, session_name: str, analysis_type: str,
                 industry_type: str = None, standards_checked: List[str] = None):
        self.user_id = user_id
        self.session_name = session_name
        self.analysis_type = analysis_type
        self.industry_type = industry_type
        self.standards_checked = standards_checked or []
