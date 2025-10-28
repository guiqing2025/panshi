"""
数据解析服务
支持Excel表格的行级数据解析和字段识别
基于corereq.md中的数据解析需求实现
"""

import os
import logging
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.compliance_audit import UploadedData, DataRow, DataUploadRequest
from app.database.session import get_db

logger = logging.getLogger(__name__)


class DataParsingService:
    """数据解析服务"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self.supported_formats = ['.xlsx', '.xls', '.csv', '.txt', '.json']
    
    def parse_uploaded_file(self, upload_request: DataUploadRequest) -> Tuple[UploadedData, List[DataRow]]:
        """解析上传的文件"""
        try:
            logger.info(f"开始解析文件: {upload_request.file_name}")
            
            # 创建上传记录
            uploaded_data = UploadedData(
                file_name=upload_request.file_name,
                file_path=upload_request.file_path,
                file_size=upload_request.file_size,
                file_type=upload_request.file_type,
                user_id=upload_request.user_id,
                status='PROCESSING'
            )
            
            self.db.add(uploaded_data)
            self.db.commit()
            self.db.refresh(uploaded_data)
            
            # 根据文件类型解析数据
            data_rows = []
            file_extension = os.path.splitext(upload_request.file_name)[1].lower()
            
            if file_extension in ['.xlsx', '.xls']:
                data_rows = self._parse_excel_file(upload_request.file_path, uploaded_data.data_id)
            elif file_extension == '.csv':
                data_rows = self._parse_csv_file(upload_request.file_path, uploaded_data.data_id)
            elif file_extension == '.txt':
                data_rows = self._parse_text_file(upload_request.file_path, uploaded_data.data_id)
            elif file_extension == '.json':
                data_rows = self._parse_json_file(upload_request.file_path, uploaded_data.data_id)
            else:
                raise ValueError(f"不支持的文件格式: {file_extension}")
            
            # 保存数据行
            if data_rows:
                self.db.add_all(data_rows)
                
                # 更新上传记录
                uploaded_data.total_rows = len(set(row.row_number for row in data_rows))
                uploaded_data.processed_rows = len(data_rows)
                uploaded_data.status = 'COMPLETED'
                
                self.db.commit()
                
                logger.info(f"✅ 文件解析完成: {upload_request.file_name}, 解析了{len(data_rows)}个数据项")
            else:
                uploaded_data.status = 'FAILED'
                uploaded_data.error_message = "未解析到任何数据"
                self.db.commit()
                
                logger.warning(f"⚠️ 文件解析无数据: {upload_request.file_name}")
            
            return uploaded_data, data_rows
            
        except Exception as e:
            # 更新状态为失败
            if 'uploaded_data' in locals():
                uploaded_data.status = 'FAILED'
                uploaded_data.error_message = str(e)
                self.db.commit()
            
            logger.error(f"❌ 文件解析失败: {e}")
            raise
    
    def _parse_excel_file(self, file_path: str, data_id: int) -> List[DataRow]:
        """解析Excel文件"""
        try:
            # 读取Excel文件
            df = pd.read_excel(file_path, sheet_name=None)  # 读取所有工作表
            
            data_rows = []
            row_number = 1
            
            for sheet_name, sheet_df in df.items():
                logger.info(f"解析工作表: {sheet_name}, 行数: {len(sheet_df)}")
                
                # 处理每个工作表
                for index, row in sheet_df.iterrows():
                    for column_name, cell_value in row.items():
                        if pd.notna(cell_value):  # 跳过空值
                            data_row = DataRow(
                                data_id=data_id,
                                row_number=row_number,
                                field_name=str(column_name),
                                field_value=str(cell_value),
                                field_type=self._detect_field_type(cell_value),
                                is_sensitive=self._detect_sensitive_data(str(cell_value)),
                                sensitivity_level=self._get_sensitivity_level(str(cell_value))
                            )
                            data_rows.append(data_row)
                    
                    row_number += 1
            
            logger.info(f"✅ Excel文件解析完成: 共{len(data_rows)}个数据项")
            return data_rows
            
        except Exception as e:
            logger.error(f"❌ Excel文件解析失败: {e}")
            raise
    
    def _parse_csv_file(self, file_path: str, data_id: int) -> List[DataRow]:
        """解析CSV文件"""
        try:
            # 读取CSV文件
            df = pd.read_csv(file_path, encoding='utf-8')
            
            data_rows = []
            
            for index, row in df.iterrows():
                for column_name, cell_value in row.items():
                    if pd.notna(cell_value):  # 跳过空值
                        data_row = DataRow(
                            data_id=data_id,
                            row_number=index + 1,
                            field_name=str(column_name),
                            field_value=str(cell_value),
                            field_type=self._detect_field_type(cell_value),
                            is_sensitive=self._detect_sensitive_data(str(cell_value)),
                            sensitivity_level=self._get_sensitivity_level(str(cell_value))
                        )
                        data_rows.append(data_row)
            
            logger.info(f"✅ CSV文件解析完成: 共{len(data_rows)}个数据项")
            return data_rows
            
        except Exception as e:
            logger.error(f"❌ CSV文件解析失败: {e}")
            raise
    
    def _parse_text_file(self, file_path: str, data_id: int) -> List[DataRow]:
        """解析文本文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # 按行分割文本
            lines = content.split('\n')
            data_rows = []
            
            for line_number, line in enumerate(lines, 1):
                if line.strip():  # 跳过空行
                    data_row = DataRow(
                        data_id=data_id,
                        row_number=line_number,
                        field_name="content",
                        field_value=line.strip(),
                        field_type="text",
                        is_sensitive=self._detect_sensitive_data(line.strip()),
                        sensitivity_level=self._get_sensitivity_level(line.strip())
                    )
                    data_rows.append(data_row)
            
            logger.info(f"✅ 文本文件解析完成: 共{len(data_rows)}个数据项")
            return data_rows
            
        except Exception as e:
            logger.error(f"❌ 文本文件解析失败: {e}")
            raise
    
    def _parse_json_file(self, file_path: str, data_id: int) -> List[DataRow]:
        """解析JSON文件"""
        try:
            import json
            
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            data_rows = []
            
            # 递归解析JSON数据
            def parse_json_recursive(obj, path="", row_number=1):
                if isinstance(obj, dict):
                    for key, value in obj.items():
                        current_path = f"{path}.{key}" if path else key
                        if isinstance(value, (dict, list)):
                            parse_json_recursive(value, current_path, row_number)
                        else:
                            data_row = DataRow(
                                data_id=data_id,
                                row_number=row_number,
                                field_name=current_path,
                                field_value=str(value),
                                field_type=self._detect_field_type(value),
                                is_sensitive=self._detect_sensitive_data(str(value)),
                                sensitivity_level=self._get_sensitivity_level(str(value))
                            )
                            data_rows.append(data_row)
                elif isinstance(obj, list):
                    for i, item in enumerate(obj):
                        parse_json_recursive(item, f"{path}[{i}]", row_number)
            
            parse_json_recursive(data)
            
            logger.info(f"✅ JSON文件解析完成: 共{len(data_rows)}个数据项")
            return data_rows
            
        except Exception as e:
            logger.error(f"❌ JSON文件解析失败: {e}")
            raise
    
    def _detect_field_type(self, value: Any) -> str:
        """检测字段类型"""
        if isinstance(value, (int, float)):
            return "numeric"
        elif isinstance(value, str):
            if value.isdigit():
                return "numeric"
            elif '@' in value and '.' in value:
                return "email"
            elif len(value) == 11 and value.isdigit() and value.startswith('1'):
                return "phone"
            elif len(value) == 18 and (value.isdigit() or value.endswith('X')):
                return "id_card"
            else:
                return "text"
        else:
            return "unknown"
    
    def _detect_sensitive_data(self, value: str) -> bool:
        """检测敏感数据"""
        sensitive_patterns = [
            r'\d{17}[\dXx]',  # 身份证号
            r'1[3-9]\d{9}',   # 手机号
            r'\d{16,19}',      # 银行卡号
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',  # 邮箱
            r'(密码|password|secret|密钥)',  # 密码相关
            r'(银行|银行卡|信用卡)',  # 银行相关
            r'(病历|诊断|病情|医疗)',  # 医疗信息
        ]
        
        for pattern in sensitive_patterns:
            if re.search(pattern, value, re.IGNORECASE):
                return True
        
        return False
    
    def _get_sensitivity_level(self, value: str) -> str:
        """获取敏感级别"""
        if self._detect_sensitive_data(value):
            # 根据敏感程度分级
            if re.search(r'\d{17}[\dXx]', value):  # 身份证号
                return "HIGH"
            elif re.search(r'\d{16,19}', value):  # 银行卡号
                return "HIGH"
            elif re.search(r'1[3-9]\d{9}', value):  # 手机号
                return "MEDIUM"
            elif re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', value):  # 邮箱
                return "MEDIUM"
            else:
                return "LOW"
        
        return "NONE"
    
    def get_data_summary(self, data_id: int) -> Dict[str, Any]:
        """获取数据摘要"""
        try:
            # 获取上传数据信息
            uploaded_data = self.db.query(UploadedData).filter(
                UploadedData.data_id == data_id
            ).first()
            
            if not uploaded_data:
                raise ValueError(f"数据不存在: data_id={data_id}")
            
            # 获取数据行统计
            data_rows = self.db.query(DataRow).filter(
                DataRow.data_id == data_id
            ).all()
            
            # 统计信息
            total_rows = len(set(row.row_number for row in data_rows))
            total_fields = len(data_rows)
            sensitive_count = len([row for row in data_rows if row.is_sensitive])
            
            # 字段类型统计
            field_types = {}
            for row in data_rows:
                field_type = row.field_type
                field_types[field_type] = field_types.get(field_type, 0) + 1
            
            # 敏感级别统计
            sensitivity_levels = {}
            for row in data_rows:
                if row.sensitivity_level and row.sensitivity_level != "NONE":
                    level = row.sensitivity_level
                    sensitivity_levels[level] = sensitivity_levels.get(level, 0) + 1
            
            summary = {
                "data_id": data_id,
                "file_name": uploaded_data.file_name,
                "file_type": uploaded_data.file_type,
                "upload_time": uploaded_data.upload_time.isoformat(),
                "status": uploaded_data.status,
                "total_rows": total_rows,
                "total_fields": total_fields,
                "sensitive_count": sensitive_count,
                "field_types": field_types,
                "sensitivity_levels": sensitivity_levels,
                "parsing_success": uploaded_data.status == 'COMPLETED'
            }
            
            logger.info(f"✅ 获取数据摘要成功: data_id={data_id}")
            return summary
            
        except Exception as e:
            logger.error(f"❌ 获取数据摘要失败: {e}")
            raise
    
    def get_data_preview(self, data_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """获取数据预览"""
        try:
            data_rows = self.db.query(DataRow).filter(
                DataRow.data_id == data_id
            ).limit(limit).all()
            
            preview = []
            for row in data_rows:
                preview.append({
                    "row_number": row.row_number,
                    "field_name": row.field_name,
                    "field_value": row.field_value,
                    "field_type": row.field_type,
                    "is_sensitive": row.is_sensitive,
                    "sensitivity_level": row.sensitivity_level
                })
            
            logger.info(f"✅ 获取数据预览成功: data_id={data_id}, 预览{len(preview)}条")
            return preview
            
        except Exception as e:
            logger.error(f"❌ 获取数据预览失败: {e}")
            raise


# 工厂函数
def get_data_parsing_service(db_session: Session = None) -> DataParsingService:
    """获取数据解析服务实例"""
    if db_session is None:
        db_session = next(get_db())
    
    return DataParsingService(db_session)
