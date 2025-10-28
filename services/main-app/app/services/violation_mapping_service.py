"""
违规映射服务
确保能精确定位违规数据的位置（文件、行号、字段）
基于corereq.md中的违规定位需求实现
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.compliance_audit import (
    UploadedData, DataRow, ComplianceCheck, AuditReport,
    ComplianceRule
)
from app.database.session import get_db

logger = logging.getLogger(__name__)


class ViolationMappingService:
    """违规映射服务"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def map_violations_to_locations(self, data_id: int) -> Dict[str, Any]:
        """将违规映射到具体位置"""
        try:
            logger.info(f"开始违规位置映射: data_id={data_id}")
            
            # 获取上传数据信息
            uploaded_data = self.db.query(UploadedData).filter(
                UploadedData.data_id == data_id
            ).first()
            
            if not uploaded_data:
                raise ValueError(f"数据不存在: data_id={data_id}")
            
            # 获取违规检查结果
            violations = self.db.query(ComplianceCheck).filter(
                ComplianceCheck.data_id == data_id,
                ComplianceCheck.is_compliant == False
            ).all()
            
            if not violations:
                return {
                    "data_id": data_id,
                    "file_name": uploaded_data.file_name,
                    "total_violations": 0,
                    "violation_locations": [],
                    "summary": "未发现违规项"
                }
            
            # 构建违规位置映射
            violation_locations = []
            
            for violation in violations:
                # 获取数据行信息
                data_row = self.db.query(DataRow).filter(
                    DataRow.row_id == violation.row_id
                ).first()
                
                # 获取规则信息
                rule = self.db.query(ComplianceRule).filter(
                    ComplianceRule.rule_id == violation.rule_id
                ).first()
                
                if data_row and rule:
                    violation_location = {
                        "violation_id": violation.check_id,
                        "file_name": uploaded_data.file_name,
                        "row_number": data_row.row_number,
                        "field_name": violation.field_name,
                        "field_value": violation.field_value,
                        "violation_type": rule.rule_name,
                        "rule_type": rule.rule_type,
                        "risk_level": rule.risk_level,
                        "severity": self._get_severity_level(violation.risk_score),
                        "violation_reason": violation.violation_reason,
                        "legal_basis": rule.standard,
                        "remediation": violation.remediation_suggestion,
                        "check_time": violation.check_time.isoformat(),
                        "confidence": float(violation.confidence_score) if violation.confidence_score else 0.0
                    }
                    
                    violation_locations.append(violation_location)
            
            # 按风险等级排序
            violation_locations.sort(key=lambda x: x['risk_score'], reverse=True)
            
            # 生成摘要
            summary = self._generate_violation_summary(violations, uploaded_data)
            
            result = {
                "data_id": data_id,
                "file_name": uploaded_data.file_name,
                "total_violations": len(violation_locations),
                "violation_locations": violation_locations,
                "summary": summary,
                "risk_distribution": self._get_risk_distribution(violation_locations),
                "compliance_score": self._calculate_compliance_score(violation_locations)
            }
            
            logger.info(f"✅ 违规位置映射完成: data_id={data_id}, 发现{len(violation_locations)}个违规项")
            return result
            
        except Exception as e:
            logger.error(f"❌ 违规位置映射失败: {e}")
            raise
    
    def get_violation_by_location(self, data_id: int, row_number: int, 
                                 field_name: str) -> List[Dict[str, Any]]:
        """根据位置获取违规信息"""
        try:
            # 查找指定位置的违规
            violations = self.db.query(ComplianceCheck).join(DataRow).filter(
                ComplianceCheck.data_id == data_id,
                DataRow.row_number == row_number,
                DataRow.field_name == field_name,
                ComplianceCheck.is_compliant == False
            ).all()
            
            violation_details = []
            
            for violation in violations:
                rule = self.db.query(ComplianceRule).filter(
                    ComplianceRule.rule_id == violation.rule_id
                ).first()
                
                if rule:
                    violation_detail = {
                        "violation_id": violation.check_id,
                        "location": {
                            "row_number": row_number,
                            "field_name": field_name,
                            "field_value": violation.field_value
                        },
                        "rule_info": {
                            "rule_name": rule.rule_name,
                            "rule_type": rule.rule_type,
                            "risk_level": rule.risk_level,
                            "standard": rule.standard,
                            "description": rule.description
                        },
                        "violation_info": {
                            "reason": violation.violation_reason,
                            "risk_score": violation.risk_score,
                            "severity": self._get_severity_level(violation.risk_score),
                            "remediation": violation.remediation_suggestion,
                            "confidence": float(violation.confidence_score) if violation.confidence_score else 0.0
                        },
                        "timing": {
                            "check_time": violation.check_time.isoformat(),
                            "check_method": violation.check_method
                        }
                    }
                    
                    violation_details.append(violation_detail)
            
            logger.info(f"✅ 获取位置违规信息成功: 位置({row_number}, {field_name}), 发现{len(violation_details)}个违规")
            return violation_details
            
        except Exception as e:
            logger.error(f"❌ 获取位置违规信息失败: {e}")
            raise
    
    def get_violations_by_rule(self, data_id: int, rule_id: int) -> List[Dict[str, Any]]:
        """根据规则获取违规信息"""
        try:
            violations = self.db.query(ComplianceCheck).filter(
                ComplianceCheck.data_id == data_id,
                ComplianceCheck.rule_id == rule_id,
                ComplianceCheck.is_compliant == False
            ).all()
            
            rule = self.db.query(ComplianceRule).filter(
                ComplianceRule.rule_id == rule_id
            ).first()
            
            if not rule:
                raise ValueError(f"规则不存在: rule_id={rule_id}")
            
            violation_details = []
            
            for violation in violations:
                data_row = self.db.query(DataRow).filter(
                    DataRow.row_id == violation.row_id
                ).first()
                
                if data_row:
                    violation_detail = {
                        "violation_id": violation.check_id,
                        "rule_name": rule.rule_name,
                        "location": {
                            "row_number": data_row.row_number,
                            "field_name": violation.field_name,
                            "field_value": violation.field_value
                        },
                        "violation_info": {
                            "reason": violation.violation_reason,
                            "risk_score": violation.risk_score,
                            "severity": self._get_severity_level(violation.risk_score),
                            "remediation": violation.remediation_suggestion
                        }
                    }
                    
                    violation_details.append(violation_detail)
            
            logger.info(f"✅ 获取规则违规信息成功: rule_id={rule_id}, 发现{len(violation_details)}个违规")
            return violation_details
            
        except Exception as e:
            logger.error(f"❌ 获取规则违规信息失败: {e}")
            raise
    
    def generate_violation_report(self, data_id: int) -> Dict[str, Any]:
        """生成违规报告"""
        try:
            # 获取违规映射
            violation_mapping = self.map_violations_to_locations(data_id)
            
            # 获取上传数据信息
            uploaded_data = self.db.query(UploadedData).filter(
                UploadedData.data_id == data_id
            ).first()
            
            # 生成详细报告
            report = {
                "report_id": f"violation_report_{data_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "data_info": {
                    "data_id": data_id,
                    "file_name": uploaded_data.file_name,
                    "file_type": uploaded_data.file_type,
                    "upload_time": uploaded_data.upload_time.isoformat(),
                    "total_rows": uploaded_data.total_rows
                },
                "violation_summary": {
                    "total_violations": violation_mapping["total_violations"],
                    "compliance_score": violation_mapping["compliance_score"],
                    "risk_distribution": violation_mapping["risk_distribution"]
                },
                "detailed_violations": violation_mapping["violation_locations"],
                "recommendations": self._generate_recommendations(violation_mapping["violation_locations"]),
                "generated_at": datetime.now().isoformat()
            }
            
            # 保存报告到数据库
            audit_report = AuditReport(
                data_id=data_id,
                total_rows=uploaded_data.total_rows,
                total_violations=violation_mapping["total_violations"],
                high_risk_count=violation_mapping["risk_distribution"]["high"],
                medium_risk_count=violation_mapping["risk_distribution"]["medium"],
                low_risk_count=violation_mapping["risk_distribution"]["low"],
                overall_risk_score=violation_mapping["compliance_score"],
                compliance_score=100 - violation_mapping["compliance_score"],
                report_content=report,
                summary=violation_mapping["summary"],
                recommendations=self._generate_recommendations(violation_mapping["violation_locations"]),
                user_id=uploaded_data.user_id
            )
            
            self.db.add(audit_report)
            self.db.commit()
            
            logger.info(f"✅ 违规报告生成成功: data_id={data_id}")
            return report
            
        except Exception as e:
            logger.error(f"❌ 违规报告生成失败: {e}")
            raise
    
    def _get_severity_level(self, risk_score: int) -> str:
        """获取严重程度级别"""
        if risk_score >= 90:
            return "CRITICAL"
        elif risk_score >= 70:
            return "HIGH"
        elif risk_score >= 50:
            return "MEDIUM"
        elif risk_score >= 30:
            return "LOW"
        else:
            return "MINOR"
    
    def _get_risk_distribution(self, violations: List[Dict[str, Any]]) -> Dict[str, int]:
        """获取风险分布"""
        distribution = {"high": 0, "medium": 0, "low": 0}
        
        for violation in violations:
            risk_level = violation.get("risk_level", "LOW")
            if risk_level == "HIGH":
                distribution["high"] += 1
            elif risk_level == "MEDIUM":
                distribution["medium"] += 1
            else:
                distribution["low"] += 1
        
        return distribution
    
    def _calculate_compliance_score(self, violations: List[Dict[str, Any]]) -> float:
        """计算合规评分"""
        if not violations:
            return 100.0
        
        # 基于违规数量和严重程度计算评分
        total_penalty = 0
        for violation in violations:
            risk_score = violation.get("risk_score", 0)
            total_penalty += risk_score
        
        # 计算平均扣分
        avg_penalty = total_penalty / len(violations)
        
        # 计算最终评分（100分制）
        compliance_score = max(0, 100 - avg_penalty)
        
        return round(compliance_score, 2)
    
    def _generate_violation_summary(self, violations: List[ComplianceCheck], 
                                   uploaded_data: UploadedData) -> str:
        """生成违规摘要"""
        if not violations:
            return "数据完全合规，未发现任何违规项"
        
        high_risk_count = len([v for v in violations if v.risk_score >= 80])
        medium_risk_count = len([v for v in violations if 50 <= v.risk_score < 80])
        low_risk_count = len([v for v in violations if v.risk_score < 50])
        
        summary = f"文件 {uploaded_data.file_name} 共发现 {len(violations)} 个违规项："
        summary += f"高风险 {high_risk_count} 个，中风险 {medium_risk_count} 个，低风险 {low_risk_count} 个。"
        
        if high_risk_count > 0:
            summary += " 建议立即处理高风险违规项。"
        
        return summary
    
    def _generate_recommendations(self, violations: List[Dict[str, Any]]) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        if not violations:
            return ["数据完全合规，继续保持"]
        
        # 按规则类型分组
        rule_types = {}
        for violation in violations:
            rule_type = violation.get("rule_type", "UNKNOWN")
            if rule_type not in rule_types:
                rule_types[rule_type] = []
            rule_types[rule_type].append(violation)
        
        # 生成针对性的建议
        for rule_type, type_violations in rule_types.items():
            if rule_type == "PII":
                recommendations.append("个人信息处理需要明确同意机制，建议添加同意收集流程")
            elif rule_type == "SENSITIVE":
                recommendations.append("敏感信息需要加密存储，建议实施数据加密措施")
            elif rule_type == "RETENTION":
                recommendations.append("数据保留期限需要明确，建议制定数据保留政策")
        
        # 通用建议
        if len(violations) > 5:
            recommendations.append("违规项较多，建议进行全面合规审查")
        
        high_risk_violations = [v for v in violations if v.get("risk_score", 0) >= 80]
        if high_risk_violations:
            recommendations.append("存在高风险违规项，建议优先处理")
        
        return recommendations


# 工厂函数
def get_violation_mapping_service(db_session: Session = None) -> ViolationMappingService:
    """获取违规映射服务实例"""
    if db_session is None:
        db_session = next(get_db())
    
    return ViolationMappingService(db_session)
