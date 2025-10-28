"""
合规审计API接口
基于corereq.md中定义的完整审计流程实现
"""

import logging
from typing import List, Optional, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.auth import get_current_active_user
from app.services.compliance_rule_engine import get_compliance_rule_engine
from app.services.data_parsing_service import get_data_parsing_service
from app.services.violation_mapping_service import get_violation_mapping_service
from app.services.industry_specific_rules_service import get_industry_specific_rules_service
from app.models.compliance_audit import (
    ComplianceRuleCreate, ComplianceCheckRequest, AuditReportRequest,
    DataUploadRequest
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/compliance-audit", tags=["compliance-audit"])


@router.get("/health")
async def health_check():
    """合规审计服务健康检查"""
    try:
        return {
            "status": "healthy",
            "service": "compliance_audit",
            "features": [
                "数据上传和解析",
                "合规规则检测",
                "违规位置映射",
                "审计报告生成",
                "行业特定规则"
            ]
        }
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload-data")
async def upload_data(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """上传数据文件进行合规审计"""
    try:
        logger.info(f"开始上传数据文件: {file.filename}")
        
        # 保存文件
        import os
        import uuid
        
        # 创建上传目录
        upload_dir = f"./data/uploads/{user_id}"
        os.makedirs(upload_dir, exist_ok=True)
        
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1]
        file_path = os.path.join(upload_dir, f"{file_id}{file_extension}")
        
        # 保存文件
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # 创建上传请求
        upload_request = DataUploadRequest(
            file_name=file.filename,
            file_path=file_path,
            file_size=len(content),
            file_type=file.content_type,
            user_id=user_id
        )
        
        # 解析数据
        parsing_service = get_data_parsing_service(db)
        uploaded_data, data_rows = parsing_service.parse_uploaded_file(upload_request)
        
        return {
            "data_id": uploaded_data.data_id,
            "file_name": uploaded_data.file_name,
            "file_type": uploaded_data.file_type,
            "file_size": uploaded_data.file_size,
            "total_rows": uploaded_data.total_rows,
            "processed_rows": uploaded_data.processed_rows,
            "status": uploaded_data.status,
            "upload_time": uploaded_data.upload_time.isoformat()
        }
        
    except Exception as e:
        logger.error(f"数据上传失败: {e}")
        raise HTTPException(status_code=500, detail=f"数据上传失败: {str(e)}")


@router.post("/check-compliance")
async def check_compliance(
    data_id: int,
    rule_ids: Optional[List[int]] = None,
    check_all_rules: bool = True,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """执行合规检查"""
    try:
        logger.info(f"开始合规检查: data_id={data_id}")
        
        # 创建检查请求
        check_request = ComplianceCheckRequest(
            data_id=data_id,
            rule_ids=rule_ids,
            check_all_rules=check_all_rules
        )
        
        # 执行合规检查
        rule_engine = get_compliance_rule_engine(db)
        compliance_checks = rule_engine.check_data_compliance(check_request)
        
        # 获取违规摘要
        violation_summary = rule_engine.get_violation_summary(data_id)
        
        return {
            "data_id": data_id,
            "total_checks": len(compliance_checks),
            "violation_summary": violation_summary,
            "check_time": compliance_checks[0].check_time.isoformat() if compliance_checks else None
        }
        
    except Exception as e:
        logger.error(f"合规检查失败: {e}")
        raise HTTPException(status_code=500, detail=f"合规检查失败: {str(e)}")


@router.get("/violation-mapping/{data_id}")
async def get_violation_mapping(
    data_id: int,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取违规位置映射"""
    try:
        logger.info(f"获取违规位置映射: data_id={data_id}")
        
        # 获取违规映射
        mapping_service = get_violation_mapping_service(db)
        violation_mapping = mapping_service.map_violations_to_locations(data_id)
        
        return violation_mapping
        
    except Exception as e:
        logger.error(f"获取违规位置映射失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取违规位置映射失败: {str(e)}")


@router.get("/violation-details/{data_id}/{row_number}/{field_name}")
async def get_violation_details_by_location(
    data_id: int,
    row_number: int,
    field_name: str,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """根据位置获取违规详情"""
    try:
        logger.info(f"获取位置违规详情: data_id={data_id}, row={row_number}, field={field_name}")
        
        # 获取违规详情
        mapping_service = get_violation_mapping_service(db)
        violation_details = mapping_service.get_violation_by_location(
            data_id, row_number, field_name
        )
        
        return {
            "location": {"row_number": row_number, "field_name": field_name},
            "violation_details": violation_details
        }
        
    except Exception as e:
        logger.error(f"获取位置违规详情失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取位置违规详情失败: {str(e)}")


@router.post("/generate-audit-report")
async def generate_audit_report(
    data_id: int,
    include_recommendations: bool = True,
    report_format: str = "json",
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """生成审计报告"""
    try:
        logger.info(f"生成审计报告: data_id={data_id}")
        
        # 生成违规报告
        mapping_service = get_violation_mapping_service(db)
        audit_report = mapping_service.generate_violation_report(data_id)
        
        return audit_report
        
    except Exception as e:
        logger.error(f"生成审计报告失败: {e}")
        raise HTTPException(status_code=500, detail=f"生成审计报告失败: {str(e)}")


@router.get("/industry-rules/{industry}")
async def get_industry_rules(
    industry: str,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取行业特定规则"""
    try:
        logger.info(f"获取行业规则: {industry}")
        
        # 获取行业规则
        industry_service = get_industry_specific_rules_service(db)
        rules = industry_service.get_industry_rules(industry)
        standards = industry_service.get_industry_standards(industry)
        requirements = industry_service.get_industry_compliance_requirements(industry)
        
        return {
            "industry": industry,
            "rules": [
                {
                    "rule_id": rule.rule_id,
                    "rule_name": rule.rule_name,
                    "rule_type": rule.rule_type,
                    "risk_level": rule.risk_level,
                    "description": rule.description,
                    "standard": rule.standard
                }
                for rule in rules
            ],
            "standards": standards,
            "requirements": requirements
        }
        
    except Exception as e:
        logger.error(f"获取行业规则失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取行业规则失败: {str(e)}")


@router.post("/industry-compliance-score")
async def calculate_industry_compliance_score(
    industry: str,
    violations: List[Dict[str, Any]],
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """计算行业合规评分"""
    try:
        logger.info(f"计算行业合规评分: {industry}")
        
        # 计算行业合规评分
        industry_service = get_industry_specific_rules_service(db)
        compliance_score = industry_service.get_industry_compliance_score(industry, violations)
        
        return compliance_score
        
    except Exception as e:
        logger.error(f"计算行业合规评分失败: {e}")
        raise HTTPException(status_code=500, detail=f"计算行业合规评分失败: {str(e)}")


@router.get("/data-summary/{data_id}")
async def get_data_summary(
    data_id: int,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取数据摘要"""
    try:
        logger.info(f"获取数据摘要: data_id={data_id}")
        
        # 获取数据摘要
        parsing_service = get_data_parsing_service(db)
        data_summary = parsing_service.get_data_summary(data_id)
        
        return data_summary
        
    except Exception as e:
        logger.error(f"获取数据摘要失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取数据摘要失败: {str(e)}")


@router.get("/data-preview/{data_id}")
async def get_data_preview(
    data_id: int,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取数据预览"""
    try:
        logger.info(f"获取数据预览: data_id={data_id}")
        
        # 获取数据预览
        parsing_service = get_data_parsing_service(db)
        data_preview = parsing_service.get_data_preview(data_id, limit)
        
        return {
            "data_id": data_id,
            "preview": data_preview,
            "total_previewed": len(data_preview)
        }
        
    except Exception as e:
        logger.error(f"获取数据预览失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取数据预览失败: {str(e)}")


@router.post("/create-rule")
async def create_compliance_rule(
    rule_data: ComplianceRuleCreate,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """创建合规规则"""
    try:
        logger.info(f"创建合规规则: {rule_data.rule_name}")
        
        # 创建规则
        rule_engine = get_compliance_rule_engine(db)
        rule = rule_engine.create_rule(rule_data)
        
        return {
            "rule_id": rule.rule_id,
            "rule_name": rule.rule_name,
            "rule_type": rule.rule_type,
            "risk_level": rule.risk_level,
            "description": rule.description,
            "created_at": rule.created_at.isoformat()
        }
        
    except Exception as e:
        logger.error(f"创建合规规则失败: {e}")
        raise HTTPException(status_code=500, detail=f"创建合规规则失败: {str(e)}")


@router.get("/rules")
async def get_compliance_rules(
    rule_type: Optional[str] = None,
    industry_type: Optional[str] = None,
    standard: Optional[str] = None,
    is_active: bool = True,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """获取合规规则列表"""
    try:
        logger.info(f"获取合规规则列表")
        
        # 获取规则列表
        rule_engine = get_compliance_rule_engine(db)
        rules = rule_engine.get_rules(rule_type, industry_type, standard, is_active)
        
        return {
            "rules": [
                {
                    "rule_id": rule.rule_id,
                    "rule_name": rule.rule_name,
                    "rule_type": rule.rule_type,
                    "field_pattern": rule.field_pattern,
                    "risk_level": rule.risk_level,
                    "description": rule.description,
                    "industry_type": rule.industry_type,
                    "standard": rule.standard,
                    "is_active": rule.is_active,
                    "created_at": rule.created_at.isoformat()
                }
                for rule in rules
            ],
            "total_count": len(rules)
        }
        
    except Exception as e:
        logger.error(f"获取合规规则列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取合规规则列表失败: {str(e)}")
