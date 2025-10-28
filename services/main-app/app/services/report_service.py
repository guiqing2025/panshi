"""
报告生成服务
提供PDF、Excel、Word格式的合规报告生成功能
"""

import logging
import os
import tempfile
from datetime import datetime
from typing import Dict, List, Any, Optional, BinaryIO
from uuid import UUID
import json
import io

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows

from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

from app.models.compliance import ComplianceAnalysis, ComplianceStatistics
from app.core.config import settings

logger = logging.getLogger(__name__)


class ReportService:
    """报告生成服务"""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
        self.supported_formats = ["pdf", "excel", "word"]
    
    async def generate_compliance_report(
        self,
        analysis_data: List[ComplianceAnalysis],
        statistics: ComplianceStatistics,
        format: str = "pdf",
        template: Optional[str] = None,
        custom_fields: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        生成合规报告
        
        Args:
            analysis_data: 合规分析数据列表
            statistics: 合规统计信息
            format: 报告格式 (pdf, excel, word)
            template: 报告模板
            custom_fields: 自定义字段
            
        Returns:
            Dict: 报告生成结果
        """
        try:
            logger.info(f"开始生成合规报告: format={format}, analysis_count={len(analysis_data)}")
            
            if format not in self.supported_formats:
                raise ValueError(f"不支持的报告格式: {format}")
            
            # 生成报告文件
            if format == "pdf":
                file_path, file_size = await self._generate_pdf_report(
                    analysis_data, statistics, template, custom_fields
                )
            elif format == "excel":
                file_path, file_size = await self._generate_excel_report(
                    analysis_data, statistics, template, custom_fields
                )
            elif format == "word":
                file_path, file_size = await self._generate_word_report(
                    analysis_data, statistics, template, custom_fields
                )
            
            # 生成下载URL
            report_id = str(UUID.uuid4())
            download_url = f"/api/v1/compliance/reports/{report_id}/download"
            
            result = {
                "report_id": report_id,
                "file_path": file_path,
                "file_size": file_size,
                "format": format,
                "download_url": download_url,
                "created_at": datetime.utcnow().isoformat(),
                "analysis_count": len(analysis_data),
                "status": "completed"
            }
            
            logger.info(f"合规报告生成完成: report_id={report_id}, file_size={file_size}")
            return result
            
        except Exception as e:
            logger.error(f"生成合规报告失败: {e}", exc_info=True)
            raise
    
    async def _generate_pdf_report(
        self,
        analysis_data: List[ComplianceAnalysis],
        statistics: ComplianceStatistics,
        template: Optional[str] = None,
        custom_fields: Optional[Dict[str, Any]] = None
    ) -> tuple[str, int]:
        """生成PDF报告"""
        try:
            # 创建临时文件
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            temp_file.close()
            
            # 创建PDF文档
            doc = SimpleDocTemplate(temp_file.name, pagesize=A4)
            styles = getSampleStyleSheet()
            
            # 定义样式
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=TA_CENTER,
                textColor=colors.darkblue
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=12,
                textColor=colors.darkblue
            )
            
            # 构建内容
            story = []
            
            # 标题
            story.append(Paragraph("数据合规分析报告", title_style))
            story.append(Spacer(1, 20))
            
            # 报告信息
            story.append(Paragraph("报告信息", heading_style))
            info_data = [
                ["生成时间", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")],
                ["分析数量", str(len(analysis_data))],
                ["报告格式", "PDF"]
            ]
            
            if custom_fields:
                for key, value in custom_fields.items():
                    info_data.append([key, str(value)])
            
            info_table = Table(info_data, colWidths=[2*inch, 4*inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (1, 0), (1, -1), colors.beige),
            ]))
            
            story.append(info_table)
            story.append(Spacer(1, 20))
            
            # 统计信息
            story.append(Paragraph("统计信息", heading_style))
            stats_data = [
                ["总分析数", str(statistics.total_analyses)],
                ["合规分析数", str(statistics.compliant_analyses)],
                ["不合规分析数", str(statistics.non_compliant_analyses)],
                ["高风险分析数", str(statistics.high_risk_analyses)],
                ["平均风险评分", f"{statistics.average_risk_score:.2f}"]
            ]
            
            stats_table = Table(stats_data, colWidths=[2*inch, 4*inch])
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (1, 0), (1, -1), colors.lightgrey),
            ]))
            
            story.append(stats_table)
            story.append(PageBreak())
            
            # 详细分析结果
            story.append(Paragraph("详细分析结果", heading_style))
            
            for i, analysis in enumerate(analysis_data[:10]):  # 限制显示前10个
                story.append(Paragraph(f"分析 {i+1}: {analysis.analysis_summary or '无摘要'}", styles['Normal']))
                story.append(Paragraph(f"风险评分: {analysis.risk_score}", styles['Normal']))
                story.append(Paragraph(f"风险等级: {analysis.risk_level.value}", styles['Normal']))
                story.append(Paragraph(f"合规状态: {analysis.compliance_status.value}", styles['Normal']))
                story.append(Spacer(1, 12))
            
            # 生成PDF
            doc.build(story)
            
            # 获取文件大小
            file_size = os.path.getsize(temp_file.name)
            
            return temp_file.name, file_size
            
        except Exception as e:
            logger.error(f"生成PDF报告失败: {e}", exc_info=True)
            raise
    
    async def _generate_excel_report(
        self,
        analysis_data: List[ComplianceAnalysis],
        statistics: ComplianceStatistics,
        template: Optional[str] = None,
        custom_fields: Optional[Dict[str, Any]] = None
    ) -> tuple[str, int]:
        """生成Excel报告"""
        try:
            # 创建临时文件
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
            temp_file.close()
            
            # 创建工作簿
            wb = Workbook()
            
            # 删除默认工作表
            wb.remove(wb.active)
            
            # 创建统计信息工作表
            stats_ws = wb.create_sheet("统计信息")
            stats_data = [
                ["指标", "值"],
                ["总分析数", statistics.total_analyses],
                ["合规分析数", statistics.compliant_analyses],
                ["不合规分析数", statistics.non_compliant_analyses],
                ["高风险分析数", statistics.high_risk_analyses],
                ["平均风险评分", statistics.average_risk_score]
            ]
            
            for row in stats_data:
                stats_ws.append(row)
            
            # 设置统计信息工作表样式
            for row in stats_ws.iter_rows(min_row=1, max_row=1):
                for cell in row:
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
            
            # 创建详细分析工作表
            analysis_ws = wb.create_sheet("详细分析")
            analysis_headers = [
                "分析ID", "风险评分", "风险等级", "合规状态", "违规数量", 
                "建议数量", "敏感数据数量", "分析摘要", "创建时间"
            ]
            analysis_ws.append(analysis_headers)
            
            # 设置表头样式
            for cell in analysis_ws[1]:
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
            
            # 添加分析数据
            for analysis in analysis_data:
                row = [
                    str(analysis.id),
                    analysis.risk_score,
                    analysis.risk_level.value,
                    analysis.compliance_status.value,
                    len(analysis.violations) if analysis.violations else 0,
                    len(analysis.recommendations) if analysis.recommendations else 0,
                    len(analysis.sensitive_data) if analysis.sensitive_data else 0,
                    analysis.analysis_summary or "",
                    analysis.created_at.strftime("%Y-%m-%d %H:%M:%S")
                ]
                analysis_ws.append(row)
            
            # 自动调整列宽
            for column in analysis_ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                analysis_ws.column_dimensions[column_letter].width = adjusted_width
            
            # 保存工作簿
            wb.save(temp_file.name)
            
            # 获取文件大小
            file_size = os.path.getsize(temp_file.name)
            
            return temp_file.name, file_size
            
        except Exception as e:
            logger.error(f"生成Excel报告失败: {e}", exc_info=True)
            raise
    
    async def _generate_word_report(
        self,
        analysis_data: List[ComplianceAnalysis],
        statistics: ComplianceStatistics,
        template: Optional[str] = None,
        custom_fields: Optional[Dict[str, Any]] = None
    ) -> tuple[str, int]:
        """生成Word报告"""
        try:
            # 创建临时文件
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
            temp_file.close()
            
            # 创建Word文档
            doc = Document()
            
            # 添加标题
            title = doc.add_heading('数据合规分析报告', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 添加报告信息
            doc.add_heading('报告信息', level=1)
            info_para = doc.add_paragraph()
            info_para.add_run(f"生成时间: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}\n")
            info_para.add_run(f"分析数量: {len(analysis_data)}\n")
            info_para.add_run(f"报告格式: Word\n")
            
            if custom_fields:
                for key, value in custom_fields.items():
                    info_para.add_run(f"{key}: {value}\n")
            
            # 添加统计信息
            doc.add_heading('统计信息', level=1)
            stats_para = doc.add_paragraph()
            stats_para.add_run(f"总分析数: {statistics.total_analyses}\n")
            stats_para.add_run(f"合规分析数: {statistics.compliant_analyses}\n")
            stats_para.add_run(f"不合规分析数: {statistics.non_compliant_analyses}\n")
            stats_para.add_run(f"高风险分析数: {statistics.high_risk_analyses}\n")
            stats_para.add_run(f"平均风险评分: {statistics.average_risk_score:.2f}\n")
            
            # 添加详细分析结果
            doc.add_heading('详细分析结果', level=1)
            
            for i, analysis in enumerate(analysis_data[:10]):  # 限制显示前10个
                doc.add_heading(f'分析 {i+1}', level=2)
                
                analysis_para = doc.add_paragraph()
                analysis_para.add_run(f"风险评分: {analysis.risk_score}\n")
                analysis_para.add_run(f"风险等级: {analysis.risk_level.value}\n")
                analysis_para.add_run(f"合规状态: {analysis.compliance_status.value}\n")
                
                if analysis.analysis_summary:
                    analysis_para.add_run(f"分析摘要: {analysis.analysis_summary}\n")
                
                if analysis.violations:
                    analysis_para.add_run(f"违规数量: {len(analysis.violations)}\n")
                
                if analysis.recommendations:
                    analysis_para.add_run(f"建议数量: {len(analysis.recommendations)}\n")
                
                if analysis.sensitive_data:
                    analysis_para.add_run(f"敏感数据数量: {len(analysis.sensitive_data)}\n")
                
                analysis_para.add_run(f"创建时间: {analysis.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            # 保存文档
            doc.save(temp_file.name)
            
            # 获取文件大小
            file_size = os.path.getsize(temp_file.name)
            
            return temp_file.name, file_size
            
        except Exception as e:
            logger.error(f"生成Word报告失败: {e}", exc_info=True)
            raise
    
    async def get_report_templates(self) -> List[Dict[str, Any]]:
        """获取可用的报告模板"""
        templates = [
            {
                "id": "standard",
                "name": "标准报告模板",
                "description": "包含基本统计信息和详细分析结果",
                "supported_formats": ["pdf", "excel", "word"]
            },
            {
                "id": "executive",
                "name": "高管报告模板",
                "description": "面向高管的简化报告，重点关注关键指标",
                "supported_formats": ["pdf", "word"]
            },
            {
                "id": "detailed",
                "name": "详细技术报告模板",
                "description": "包含完整技术细节的详细报告",
                "supported_formats": ["pdf", "excel"]
            }
        ]
        
        return templates
    
    async def cleanup_temp_files(self, max_age_hours: int = 24):
        """清理临时文件"""
        try:
            import time
            current_time = time.time()
            max_age_seconds = max_age_hours * 3600
            
            for filename in os.listdir(self.temp_dir):
                file_path = os.path.join(self.temp_dir, filename)
                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getmtime(file_path)
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        logger.info(f"清理临时文件: {file_path}")
            
        except Exception as e:
            logger.error(f"清理临时文件失败: {e}", exc_info=True)


# 创建全局实例
report_service = ReportService()
