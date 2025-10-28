#!/usr/bin/env python3
"""
DRASS数据迁移脚本
用于数据库迁移、数据导入导出、备份恢复等操作
"""

import os
import sys
import json
import logging
import argparse
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import asyncio
import asyncpg
import psycopg2
from psycopg2.extras import RealDictCursor
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import yaml

# 添加项目路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'services', 'main-app'))

from app.models.database import Base
from app.models.compliance import ComplianceAnalysis, ComplianceRule, SensitiveDataDetection
from app.models.user import User
from app.models.organization import Organization

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('migration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DatabaseMigrator:
    """数据库迁移器"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        """创建数据库表"""
        logger.info("创建数据库表...")
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("数据库表创建成功")
        except Exception as e:
            logger.error(f"创建数据库表失败: {str(e)}")
            raise
    
    def drop_tables(self):
        """删除数据库表"""
        logger.info("删除数据库表...")
        try:
            Base.metadata.drop_all(bind=self.engine)
            logger.info("数据库表删除成功")
        except Exception as e:
            logger.error(f"删除数据库表失败: {str(e)}")
            raise
    
    def reset_database(self):
        """重置数据库"""
        logger.info("重置数据库...")
        self.drop_tables()
        self.create_tables()
        logger.info("数据库重置完成")
    
    def backup_database(self, backup_file: str):
        """备份数据库"""
        logger.info(f"备份数据库到 {backup_file}...")
        try:
            # 使用pg_dump备份
            import subprocess
            result = subprocess.run([
                'pg_dump',
                self.database_url,
                '-f', backup_file,
                '--verbose'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("数据库备份成功")
            else:
                logger.error(f"数据库备份失败: {result.stderr}")
                raise Exception(f"备份失败: {result.stderr}")
        except Exception as e:
            logger.error(f"备份数据库失败: {str(e)}")
            raise
    
    def restore_database(self, backup_file: str):
        """恢复数据库"""
        logger.info(f"从 {backup_file} 恢复数据库...")
        try:
            # 使用psql恢复
            import subprocess
            result = subprocess.run([
                'psql',
                self.database_url,
                '-f', backup_file,
                '--verbose'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("数据库恢复成功")
            else:
                logger.error(f"数据库恢复失败: {result.stderr}")
                raise Exception(f"恢复失败: {result.stderr}")
        except Exception as e:
            logger.error(f"恢复数据库失败: {str(e)}")
            raise

class DataMigrator:
    """数据迁移器"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def export_data(self, output_file: str, tables: List[str] = None):
        """导出数据"""
        logger.info(f"导出数据到 {output_file}...")
        
        if tables is None:
            tables = ['users', 'organizations', 'compliance_analyses', 'compliance_rules', 'sensitive_data_detections']
        
        try:
            with self.engine.connect() as conn:
                data = {}
                for table in tables:
                    logger.info(f"导出表 {table}...")
                    result = conn.execute(text(f"SELECT * FROM {table}"))
                    rows = result.fetchall()
                    data[table] = [dict(row._mapping) for row in rows]
                    logger.info(f"表 {table} 导出完成，共 {len(rows)} 条记录")
                
                # 保存到JSON文件
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2, default=str)
                
                logger.info(f"数据导出成功: {output_file}")
        except Exception as e:
            logger.error(f"导出数据失败: {str(e)}")
            raise
    
    def import_data(self, input_file: str):
        """导入数据"""
        logger.info(f"从 {input_file} 导入数据...")
        
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            with self.engine.connect() as conn:
                for table_name, records in data.items():
                    logger.info(f"导入表 {table_name}，共 {len(records)} 条记录...")
                    
                    if not records:
                        continue
                    
                    # 获取表结构
                    result = conn.execute(text(f"SELECT * FROM {table_name} LIMIT 0"))
                    columns = list(result.keys())
                    
                    # 批量插入数据
                    for record in records:
                        # 过滤掉不存在的列
                        filtered_record = {k: v for k, v in record.items() if k in columns}
                        
                        # 构建INSERT语句
                        columns_str = ', '.join(filtered_record.keys())
                        values_str = ', '.join([f"'{v}'" if isinstance(v, str) else str(v) for v in filtered_record.values()])
                        
                        insert_sql = f"INSERT INTO {table_name} ({columns_str}) VALUES ({values_str})"
                        
                        try:
                            conn.execute(text(insert_sql))
                        except Exception as e:
                            logger.warning(f"插入记录失败: {e}")
                            continue
                    
                    conn.commit()
                    logger.info(f"表 {table_name} 导入完成")
            
            logger.info("数据导入成功")
        except Exception as e:
            logger.error(f"导入数据失败: {str(e)}")
            raise
    
    def migrate_from_csv(self, csv_file: str, table_name: str):
        """从CSV文件迁移数据"""
        logger.info(f"从CSV文件 {csv_file} 迁移数据到表 {table_name}...")
        
        try:
            # 读取CSV文件
            df = pd.read_csv(csv_file)
            logger.info(f"CSV文件包含 {len(df)} 行数据")
            
            # 连接到数据库
            with self.engine.connect() as conn:
                # 将DataFrame写入数据库
                df.to_sql(table_name, conn, if_exists='append', index=False, method='multi')
                conn.commit()
                
                logger.info(f"CSV数据迁移到表 {table_name} 成功")
        except Exception as e:
            logger.error(f"CSV数据迁移失败: {str(e)}")
            raise
    
    def migrate_to_csv(self, table_name: str, csv_file: str):
        """将数据库表迁移到CSV文件"""
        logger.info(f"将表 {table_name} 迁移到CSV文件 {csv_file}...")
        
        try:
            # 查询数据
            with self.engine.connect() as conn:
                df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
                
                # 保存到CSV
                df.to_csv(csv_file, index=False, encoding='utf-8')
                
                logger.info(f"表 {table_name} 迁移到CSV文件成功，共 {len(df)} 行数据")
        except Exception as e:
            logger.error(f"数据库表迁移到CSV失败: {str(e)}")
            raise

class SeedDataMigrator:
    """种子数据迁移器"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def seed_initial_data(self):
        """插入初始数据"""
        logger.info("插入初始数据...")
        
        try:
            db = self.SessionLocal()
            
            # 创建默认组织
            default_org = Organization(
                name="默认组织",
                industry_type="technology",
                size="medium",
                compliance_level="medium"
            )
            db.add(default_org)
            db.commit()
            db.refresh(default_org)
            
            # 创建默认用户
            default_user = User(
                username="admin",
                email="admin@drass.com",
                full_name="系统管理员",
                role="admin",
                organization_id=default_org.id,
                is_active=True
            )
            db.add(default_user)
            
            # 创建默认合规规则
            default_rules = [
                ComplianceRule(
                    name="GDPR数据处理原则",
                    rule_type="gdpr",
                    description="确保数据处理符合GDPR原则",
                    severity="high",
                    is_active=True
                ),
                ComplianceRule(
                    name="个保法个人信息保护",
                    rule_type="pipl",
                    description="确保个人信息处理符合个保法要求",
                    severity="high",
                    is_active=True
                ),
                ComplianceRule(
                    name="网络安全法等级保护",
                    rule_type="cybersecurity",
                    description="实施网络安全等级保护制度",
                    severity="critical",
                    is_active=True
                )
            ]
            
            for rule in default_rules:
                db.add(rule)
            
            db.commit()
            logger.info("初始数据插入成功")
            
        except Exception as e:
            logger.error(f"插入初始数据失败: {str(e)}")
            db.rollback()
            raise
        finally:
            db.close()
    
    def seed_test_data(self):
        """插入测试数据"""
        logger.info("插入测试数据...")
        
        try:
            db = self.SessionLocal()
            
            # 创建测试组织
            test_org = Organization(
                name="测试组织",
                industry_type="healthcare",
                size="large",
                compliance_level="high"
            )
            db.add(test_org)
            db.commit()
            db.refresh(test_org)
            
            # 创建测试用户
            test_user = User(
                username="testuser",
                email="test@drass.com",
                full_name="测试用户",
                role="user",
                organization_id=test_org.id,
                is_active=True
            )
            db.add(test_user)
            
            # 创建测试合规分析
            test_analysis = ComplianceAnalysis(
                document_id="test_doc_001",
                document_type="policy",
                compliance_score=85.5,
                risk_level="medium",
                status="completed",
                user_id=test_user.id,
                organization_id=test_org.id
            )
            db.add(test_analysis)
            
            db.commit()
            logger.info("测试数据插入成功")
            
        except Exception as e:
            logger.error(f"插入测试数据失败: {str(e)}")
            db.rollback()
            raise
        finally:
            db.close()

def main():
    parser = argparse.ArgumentParser(description='DRASS数据迁移工具')
    parser.add_argument('action', choices=[
        'create-tables', 'drop-tables', 'reset-database',
        'backup', 'restore', 'export', 'import',
        'csv-to-db', 'db-to-csv', 'seed-initial', 'seed-test'
    ], help='执行的操作')
    parser.add_argument('--database-url', default=os.getenv('DATABASE_URL', 'postgresql://drass_user:drass_password@localhost:5432/drass_db'),
                        help='数据库连接URL')
    parser.add_argument('--file', help='文件路径')
    parser.add_argument('--table', help='表名')
    parser.add_argument('--tables', nargs='+', help='表名列表')
    
    args = parser.parse_args()
    
    # 创建迁移器实例
    db_migrator = DatabaseMigrator(args.database_url)
    data_migrator = DataMigrator(args.database_url)
    seed_migrator = SeedDataMigrator(args.database_url)
    
    try:
        if args.action == 'create-tables':
            db_migrator.create_tables()
        elif args.action == 'drop-tables':
            db_migrator.drop_tables()
        elif args.action == 'reset-database':
            db_migrator.reset_database()
        elif args.action == 'backup':
            if not args.file:
                args.file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"
            db_migrator.backup_database(args.file)
        elif args.action == 'restore':
            if not args.file:
                raise ValueError("恢复操作需要指定文件路径")
            db_migrator.restore_database(args.file)
        elif args.action == 'export':
            if not args.file:
                args.file = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            data_migrator.export_data(args.file, args.tables)
        elif args.action == 'import':
            if not args.file:
                raise ValueError("导入操作需要指定文件路径")
            data_migrator.import_data(args.file)
        elif args.action == 'csv-to-db':
            if not args.file or not args.table:
                raise ValueError("CSV迁移需要指定文件路径和表名")
            data_migrator.migrate_from_csv(args.file, args.table)
        elif args.action == 'db-to-csv':
            if not args.file or not args.table:
                raise ValueError("数据库迁移需要指定文件路径和表名")
            data_migrator.migrate_to_csv(args.table, args.file)
        elif args.action == 'seed-initial':
            seed_migrator.seed_initial_data()
        elif args.action == 'seed-test':
            seed_migrator.seed_test_data()
        
        logger.info(f"操作 {args.action} 执行成功")
        
    except Exception as e:
        logger.error(f"操作 {args.action} 执行失败: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
