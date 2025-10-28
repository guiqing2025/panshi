"""
数据合规审计系统数据库迁移脚本
执行合规相关表的创建和数据初始化
"""

import asyncio
import logging
import os
from pathlib import Path
from typing import Optional
import asyncpg
from datetime import datetime

logger = logging.getLogger(__name__)


class ComplianceDatabaseMigrator:
    """合规数据库迁移器"""
    
    def __init__(self, database_url: Optional[str] = None):
        self.database_url = database_url or os.getenv(
            "DATABASE_URL", 
            "postgresql://user:password@localhost:5432/drass"
        )
        self.connection = None
    
    async def connect(self):
        """连接到数据库"""
        try:
            self.connection = await asyncpg.connect(self.database_url)
            logger.info("数据库连接成功")
        except Exception as e:
            logger.error(f"数据库连接失败: {e}")
            raise
    
    async def disconnect(self):
        """断开数据库连接"""
        if self.connection:
            await self.connection.close()
            logger.info("数据库连接已关闭")
    
    async def execute_sql_file(self, sql_file_path: str):
        """执行SQL文件"""
        try:
            with open(sql_file_path, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            await self.connection.execute(sql_content)
            logger.info(f"SQL文件执行成功: {sql_file_path}")
        except Exception as e:
            logger.error(f"SQL文件执行失败: {e}")
            raise
    
    async def check_table_exists(self, table_name: str) -> bool:
        """检查表是否存在"""
        try:
            query = """
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = $1
            );
            """
            result = await self.connection.fetchval(query, table_name)
            return result
        except Exception as e:
            logger.error(f"检查表存在性失败: {e}")
            return False
    
    async def create_compliance_tables(self):
        """创建合规相关表"""
        try:
            # 获取SQL文件路径
            current_dir = Path(__file__).parent
            sql_file_path = current_dir / "migrations" / "001_create_compliance_tables.sql"
            
            if not sql_file_path.exists():
                raise FileNotFoundError(f"SQL文件不存在: {sql_file_path}")
            
            # 执行SQL文件
            await self.execute_sql_file(str(sql_file_path))
            logger.info("合规表创建成功")
            
        except Exception as e:
            logger.error(f"创建合规表失败: {e}")
            raise
    
    async def insert_default_rules(self):
        """插入默认合规规则"""
        try:
            # 检查是否已有默认规则
            existing_rules = await self.connection.fetchval(
                "SELECT COUNT(*) FROM compliance_rules WHERE rule_name LIKE '%身份证号%'"
            )
            
            if existing_rules > 0:
                logger.info("默认规则已存在，跳过插入")
                return
            
            # 插入默认规则
            default_rules = [
                {
                    "rule_name": "身份证号格式检查",
                    "rule_type": "PII",
                    "field_pattern": r"^\d{17}[\dXx]$",
                    "risk_level": "high",
                    "description": "身份证号必须符合18位格式",
                    "industry_type": "general",
                    "is_active": True
                },
                {
                    "rule_name": "手机号格式检查",
                    "rule_type": "PII",
                    "field_pattern": r"^1[3-9]\d{9}$",
                    "risk_level": "medium",
                    "description": "手机号必须符合中国大陆格式",
                    "industry_type": "general",
                    "is_active": True
                },
                {
                    "rule_name": "邮箱格式检查",
                    "rule_type": "PII",
                    "field_pattern": r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$",
                    "risk_level": "low",
                    "description": "邮箱地址格式检查",
                    "industry_type": "general",
                    "is_active": True
                },
                {
                    "rule_name": "银行账号检测",
                    "rule_type": "SENSITIVE",
                    "field_pattern": r"\b\d{16,19}\b",
                    "risk_level": "high",
                    "description": "银行账号检测规则",
                    "industry_type": "general",
                    "is_active": True
                },
                {
                    "rule_name": "信用卡号检测",
                    "rule_type": "SENSITIVE",
                    "field_pattern": r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b",
                    "risk_level": "high",
                    "description": "信用卡号检测规则",
                    "industry_type": "general",
                    "is_active": True
                },
                {
                    "rule_name": "患者信息检测",
                    "rule_type": "PHI",
                    "field_pattern": r"(患者|病历|诊断|治疗|药物)",
                    "risk_level": "high",
                    "description": "患者隐私信息检测",
                    "industry_type": "healthcare",
                    "is_active": True
                },
                {
                    "rule_name": "支付卡数据检测",
                    "rule_type": "PCI",
                    "field_pattern": r"(信用卡|借记卡|支付|交易)",
                    "risk_level": "high",
                    "description": "支付卡数据检测",
                    "industry_type": "financial",
                    "is_active": True
                },
                {
                    "rule_name": "客户身份信息检测",
                    "rule_type": "KYC",
                    "field_pattern": r"(客户|身份|认证|验证)",
                    "risk_level": "medium",
                    "description": "客户身份信息检测",
                    "industry_type": "financial",
                    "is_active": True
                }
            ]
            
            for rule in default_rules:
                await self.connection.execute("""
                    INSERT INTO compliance_rules (
                        rule_name, rule_type, field_pattern, risk_level, 
                        description, industry_type, is_active
                    ) VALUES ($1, $2, $3, $4, $5, $6, $7)
                    ON CONFLICT DO NOTHING
                """, 
                rule["rule_name"], rule["rule_type"], rule["field_pattern"],
                rule["risk_level"], rule["description"], rule["industry_type"], rule["is_active"]
                )
            
            logger.info(f"成功插入{len(default_rules)}条默认规则")
            
        except Exception as e:
            logger.error(f"插入默认规则失败: {e}")
            raise
    
    async def create_indexes(self):
        """创建索引"""
        try:
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_compliance_rules_industry_type ON compliance_rules(industry_type)",
                "CREATE INDEX IF NOT EXISTS idx_compliance_rules_is_active ON compliance_rules(is_active)",
                "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_user_id ON compliance_analysis(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_risk_level ON compliance_analysis(risk_level)",
                "CREATE INDEX IF NOT EXISTS idx_sensitive_data_detection_analysis_id ON sensitive_data_detection(analysis_id)",
                "CREATE INDEX IF NOT EXISTS idx_risk_alerts_user_id ON risk_alerts(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_risk_alerts_is_resolved ON risk_alerts(is_resolved)"
            ]
            
            for index_sql in indexes:
                await self.connection.execute(index_sql)
            
            logger.info("索引创建成功")
            
        except Exception as e:
            logger.error(f"创建索引失败: {e}")
            raise
    
    async def verify_migration(self):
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
                exists = await self.check_table_exists(table)
                if not exists:
                    raise Exception(f"表 {table} 创建失败")
                logger.info(f"表 {table} 验证成功")
            
            # 检查默认规则
            rule_count = await self.connection.fetchval("SELECT COUNT(*) FROM compliance_rules")
            logger.info(f"合规规则数量: {rule_count}")
            
            logger.info("数据库迁移验证成功")
            
        except Exception as e:
            logger.error(f"迁移验证失败: {e}")
            raise
    
    async def run_migration(self):
        """执行完整迁移"""
        try:
            logger.info("开始合规数据库迁移")
            
            # 连接数据库
            await self.connect()
            
            # 创建表
            await self.create_compliance_tables()
            
            # 插入默认规则
            await self.insert_default_rules()
            
            # 创建索引
            await self.create_indexes()
            
            # 验证迁移
            await self.verify_migration()
            
            logger.info("合规数据库迁移完成")
            
        except Exception as e:
            logger.error(f"数据库迁移失败: {e}")
            raise
        finally:
            await self.disconnect()


async def main():
    """主函数"""
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 创建迁移器
    migrator = ComplianceDatabaseMigrator()
    
    try:
        # 执行迁移
        await migrator.run_migration()
        print("✅ 合规数据库迁移成功完成")
        
    except Exception as e:
        print(f"❌ 合规数据库迁移失败: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
