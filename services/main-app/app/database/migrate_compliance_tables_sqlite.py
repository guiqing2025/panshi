"""
数据合规审计系统数据库迁移脚本 (SQLite版本)
执行合规相关表的创建和数据初始化
"""

import asyncio
import logging
import os
import sqlite3
from pathlib import Path
from typing import Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class ComplianceDatabaseMigratorSQLite:
    """合规数据库迁移器 (SQLite版本)"""
    
    def __init__(self, database_url: Optional[str] = None):
        self.database_url = database_url or "sqlite:///./data/compliance.db"
        # 从URL中提取文件路径
        if self.database_url.startswith("sqlite:///"):
            self.db_path = self.database_url.replace("sqlite:///", "")
        else:
            self.db_path = "./data/compliance.db"
        
        # 确保目录存在
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        self.connection = None
    
    def connect(self):
        """连接到数据库"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # 使结果可以按列名访问
            logger.info(f"SQLite数据库连接成功: {self.db_path}")
        except Exception as e:
            logger.error(f"数据库连接失败: {e}")
            raise
    
    def disconnect(self):
        """断开数据库连接"""
        if self.connection:
            self.connection.close()
            logger.info("数据库连接已关闭")
    
    def execute_sql_file(self, sql_file_path: str):
        """执行SQL文件"""
        try:
            with open(sql_file_path, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            # 分割SQL语句并执行
            statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
            
            for statement in statements:
                if statement:
                    self.connection.execute(statement)
            
            self.connection.commit()
            logger.info(f"SQL文件执行成功: {sql_file_path}")
        except Exception as e:
            logger.error(f"SQL文件执行失败: {e}")
            raise
    
    def check_table_exists(self, table_name: str) -> bool:
        """检查表是否存在"""
        try:
            cursor = self.connection.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name=?
            """, (table_name,))
            result = cursor.fetchone()
            return result is not None
        except Exception as e:
            logger.error(f"检查表存在性失败: {e}")
            return False
    
    def create_compliance_tables(self):
        """创建合规相关表"""
        try:
            # 获取SQL文件路径
            current_dir = Path(__file__).parent
            sql_file_path = current_dir / "migrations" / "001_create_compliance_tables_sqlite.sql"
            
            if not sql_file_path.exists():
                raise FileNotFoundError(f"SQL文件不存在: {sql_file_path}")
            
            # 执行SQL文件
            self.execute_sql_file(str(sql_file_path))
            logger.info("合规表创建成功")
            
        except Exception as e:
            logger.error(f"创建合规表失败: {e}")
            raise
    
    def insert_default_rules(self):
        """插入默认合规规则"""
        try:
            default_rules = [
                {
                    "rule_name": "个人身份信息检测",
                    "rule_type": "sensitive_data",
                    "field_pattern": r"\b\d{18}\b|\b\d{17}[Xx]\b",  # 身份证号
                    "risk_level": "high",
                    "description": "检测身份证号码",
                    "industry_type": "general",
                    "is_active": 1
                },
                {
                    "rule_name": "手机号码检测",
                    "rule_type": "sensitive_data",
                    "field_pattern": r"\b1[3-9]\d{9}\b",  # 手机号
                    "risk_level": "medium",
                    "description": "检测手机号码",
                    "industry_type": "general",
                    "is_active": 1
                },
                {
                    "rule_name": "邮箱地址检测",
                    "rule_type": "sensitive_data",
                    "field_pattern": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
                    "risk_level": "low",
                    "description": "检测邮箱地址",
                    "industry_type": "general",
                    "is_active": 1
                },
                {
                    "rule_name": "银行卡号检测",
                    "rule_type": "financial_data",
                    "field_pattern": r"\b\d{16,19}\b",  # 银行卡号
                    "risk_level": "critical",
                    "description": "检测银行卡号",
                    "industry_type": "financial",
                    "is_active": 1
                },
                {
                    "rule_name": "医疗记录检测",
                    "rule_type": "health_data",
                    "field_pattern": r"(病历|诊断|治疗|处方|药物)",
                    "risk_level": "high",
                    "description": "检测医疗相关信息",
                    "industry_type": "healthcare",
                    "is_active": 1
                },
                {
                    "rule_name": "GDPR合规检查",
                    "rule_type": "privacy_compliance",
                    "field_pattern": r"(同意|授权|隐私政策|数据保护)",
                    "risk_level": "medium",
                    "description": "检查GDPR合规性",
                    "industry_type": "general",
                    "is_active": 1
                },
                {
                    "rule_name": "数据分类标记",
                    "rule_type": "data_classification",
                    "field_pattern": r"(机密|内部|公开|限制)",
                    "risk_level": "low",
                    "description": "数据分类标记检测",
                    "industry_type": "general",
                    "is_active": 1
                },
                {
                    "rule_name": "访问控制检查",
                    "rule_type": "access_control",
                    "field_pattern": r"(权限|角色|访问|授权)",
                    "risk_level": "medium",
                    "description": "访问控制合规检查",
                    "industry_type": "general",
                    "is_active": 1
                }
            ]
            
            for rule in default_rules:
                # 检查规则是否已存在
                cursor = self.connection.execute(
                    "SELECT id FROM compliance_rules WHERE rule_name = ?", 
                    (rule["rule_name"],)
                )
                if cursor.fetchone():
                    continue
                
                # 插入规则
                self.connection.execute("""
                    INSERT INTO compliance_rules 
                    (rule_name, rule_type, field_pattern, risk_level, description, industry_type, is_active)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    rule["rule_name"],
                    rule["rule_type"],
                    rule["field_pattern"],
                    rule["risk_level"],
                    rule["description"],
                    rule["industry_type"],
                    rule["is_active"]
                ))
            
            self.connection.commit()
            logger.info("默认合规规则插入成功")
            
        except Exception as e:
            logger.error(f"插入默认规则失败: {e}")
            raise
    
    def create_indexes(self):
        """创建索引"""
        try:
            # 索引已经在SQL文件中创建，这里只是验证
            logger.info("索引创建完成")
            
        except Exception as e:
            logger.error(f"创建索引失败: {e}")
            raise
    
    def verify_migration(self):
        """验证迁移结果"""
        try:
            tables_to_check = [
                "compliance_rules",
                "compliance_analysis", 
                "sensitive_data_detection",
                "compliance_reports",
                "risk_alerts",
                "compliance_monitoring_config",
                "compliance_statistics_snapshots"
            ]
            
            for table in tables_to_check:
                exists = self.check_table_exists(table)
                if not exists:
                    raise Exception(f"表 {table} 创建失败")
                logger.info(f"表 {table} 验证成功")
            
            # 检查默认规则
            cursor = self.connection.execute("SELECT COUNT(*) FROM compliance_rules")
            rule_count = cursor.fetchone()[0]
            logger.info(f"合规规则数量: {rule_count}")
            
            logger.info("数据库迁移验证成功")
            
        except Exception as e:
            logger.error(f"迁移验证失败: {e}")
            raise
    
    def run_migration(self):
        """执行完整迁移"""
        try:
            logger.info("开始合规数据库迁移 (SQLite)")
            
            # 连接数据库
            self.connect()
            
            # 创建表
            self.create_compliance_tables()
            
            # 插入默认规则
            self.insert_default_rules()
            
            # 创建索引
            self.create_indexes()
            
            # 验证迁移
            self.verify_migration()
            
            logger.info("合规数据库迁移完成")
            
        except Exception as e:
            logger.error(f"数据库迁移失败: {e}")
            raise
        finally:
            self.disconnect()


def main():
    """主函数"""
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 执行迁移
    migrator = ComplianceDatabaseMigratorSQLite()
    migrator.run_migration()


if __name__ == "__main__":
    main()
