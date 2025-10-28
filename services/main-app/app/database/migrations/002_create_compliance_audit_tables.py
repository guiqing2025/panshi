"""
创建合规审计相关数据库表的迁移脚本
基于corereq.md中定义的数据库表结构
"""

import logging
from sqlalchemy import text
from app.database.migration_manager import MigrationManager

logger = logging.getLogger(__name__)

class CreateComplianceAuditTablesMigration:
    """创建合规审计表迁移"""
    
    def __init__(self):
        self.migration_id = "002_create_compliance_audit_tables"
        self.description = "创建合规审计相关数据库表"
        self.version = "002"
    
    def up(self, connection):
        """执行迁移"""
        logger.info("开始创建合规审计表...")
        
        # 1. 创建合规规则表
        compliance_rules_sql = """
        CREATE TABLE IF NOT EXISTS compliance_rules (
            rule_id INTEGER PRIMARY KEY AUTOINCREMENT,
            rule_name VARCHAR(100) NOT NULL,
            rule_type VARCHAR(50) NOT NULL,
            field_pattern VARCHAR(200),
            risk_level VARCHAR(20) NOT NULL,
            description TEXT,
            industry_type VARCHAR(50),
            standard VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT TRUE
        );
        """
        
        # 2. 创建上传数据表
        uploaded_data_sql = """
        CREATE TABLE IF NOT EXISTS uploaded_data (
            data_id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name VARCHAR(200) NOT NULL,
            file_path VARCHAR(500),
            file_size INTEGER,
            file_type VARCHAR(50),
            upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status VARCHAR(20) DEFAULT 'PENDING',
            user_id VARCHAR(100),
            total_rows INTEGER DEFAULT 0,
            processed_rows INTEGER DEFAULT 0,
            error_message TEXT
        );
        """
        
        # 3. 创建数据行表
        data_rows_sql = """
        CREATE TABLE IF NOT EXISTS data_rows (
            row_id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_id INTEGER NOT NULL,
            row_number INTEGER NOT NULL,
            field_name VARCHAR(100) NOT NULL,
            field_value TEXT,
            field_type VARCHAR(50),
            is_sensitive BOOLEAN DEFAULT FALSE,
            sensitivity_level VARCHAR(20),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (data_id) REFERENCES uploaded_data(data_id) ON DELETE CASCADE
        );
        """
        
        # 4. 创建检测结果表
        compliance_checks_sql = """
        CREATE TABLE IF NOT EXISTS compliance_checks (
            check_id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_id INTEGER NOT NULL,
            row_id INTEGER NOT NULL,
            rule_id INTEGER NOT NULL,
            field_name VARCHAR(100) NOT NULL,
            field_value TEXT,
            is_compliant BOOLEAN NOT NULL,
            violation_reason TEXT,
            risk_score INTEGER DEFAULT 0,
            check_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            check_method VARCHAR(50),
            confidence_score DECIMAL(5,2),
            remediation_suggestion TEXT,
            FOREIGN KEY (data_id) REFERENCES uploaded_data(data_id) ON DELETE CASCADE,
            FOREIGN KEY (row_id) REFERENCES data_rows(row_id) ON DELETE CASCADE,
            FOREIGN KEY (rule_id) REFERENCES compliance_rules(rule_id) ON DELETE CASCADE
        );
        """
        
        # 5. 创建审计报告表
        audit_reports_sql = """
        CREATE TABLE IF NOT EXISTS audit_reports (
            report_id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_id INTEGER NOT NULL,
            total_rows INTEGER DEFAULT 0,
            total_violations INTEGER DEFAULT 0,
            high_risk_count INTEGER DEFAULT 0,
            medium_risk_count INTEGER DEFAULT 0,
            low_risk_count INTEGER DEFAULT 0,
            overall_risk_score DECIMAL(5,2),
            compliance_score DECIMAL(5,2),
            report_generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            report_content JSON,
            summary TEXT,
            recommendations TEXT,
            user_id VARCHAR(100),
            FOREIGN KEY (data_id) REFERENCES uploaded_data(data_id) ON DELETE CASCADE
        );
        """
        
        # 6. 创建合规分析会话表
        compliance_analysis_sessions_sql = """
        CREATE TABLE IF NOT EXISTS compliance_analysis_sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id VARCHAR(100) NOT NULL,
            session_name VARCHAR(200),
            analysis_type VARCHAR(50),
            industry_type VARCHAR(50),
            standards_checked JSON,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            status VARCHAR(20) DEFAULT 'ACTIVE',
            total_documents INTEGER DEFAULT 0,
            processed_documents INTEGER DEFAULT 0
        );
        """
        
        # 7. 创建合规分析结果表
        compliance_analysis_results_sql = """
        CREATE TABLE IF NOT EXISTS compliance_analysis_results (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            document_id VARCHAR(100),
            document_name VARCHAR(200),
            analysis_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            overall_risk_level VARCHAR(20),
            risk_score INTEGER,
            compliance_score INTEGER,
            violations_count INTEGER DEFAULT 0,
            sensitive_data_count INTEGER DEFAULT 0,
            analysis_result JSON,
            recommendations TEXT,
            status VARCHAR(20) DEFAULT 'COMPLETED',
            FOREIGN KEY (session_id) REFERENCES compliance_analysis_sessions(session_id) ON DELETE CASCADE
        );
        """
        
        # 执行SQL语句
        try:
            connection.execute(text(compliance_rules_sql))
            logger.info("✅ 创建compliance_rules表成功")
            
            connection.execute(text(uploaded_data_sql))
            logger.info("✅ 创建uploaded_data表成功")
            
            connection.execute(text(data_rows_sql))
            logger.info("✅ 创建data_rows表成功")
            
            connection.execute(text(compliance_checks_sql))
            logger.info("✅ 创建compliance_checks表成功")
            
            connection.execute(text(audit_reports_sql))
            logger.info("✅ 创建audit_reports表成功")
            
            connection.execute(text(compliance_analysis_sessions_sql))
            logger.info("✅ 创建compliance_analysis_sessions表成功")
            
            connection.execute(text(compliance_analysis_results_sql))
            logger.info("✅ 创建compliance_analysis_results表成功")
            
            # 创建索引
            self._create_indexes(connection)
            
            logger.info("✅ 所有合规审计表创建完成")
            
        except Exception as e:
            logger.error(f"❌ 创建合规审计表失败: {e}")
            raise
    
    def down(self, connection):
        """回滚迁移"""
        logger.info("开始删除合规审计表...")
        
        tables_to_drop = [
            "compliance_analysis_results",
            "compliance_analysis_sessions", 
            "audit_reports",
            "compliance_checks",
            "data_rows",
            "uploaded_data",
            "compliance_rules"
        ]
        
        try:
            for table in tables_to_drop:
                connection.execute(text(f"DROP TABLE IF EXISTS {table};"))
                logger.info(f"✅ 删除{table}表成功")
            
            logger.info("✅ 所有合规审计表删除完成")
            
        except Exception as e:
            logger.error(f"❌ 删除合规审计表失败: {e}")
            raise
    
    def _create_indexes(self, connection):
        """创建索引"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_compliance_rules_type ON compliance_rules(rule_type);",
            "CREATE INDEX IF NOT EXISTS idx_compliance_rules_industry ON compliance_rules(industry_type);",
            "CREATE INDEX IF NOT EXISTS idx_compliance_rules_standard ON compliance_rules(standard);",
            "CREATE INDEX IF NOT EXISTS idx_uploaded_data_user ON uploaded_data(user_id);",
            "CREATE INDEX IF NOT EXISTS idx_uploaded_data_status ON uploaded_data(status);",
            "CREATE INDEX IF NOT EXISTS idx_data_rows_data_id ON data_rows(data_id);",
            "CREATE INDEX IF NOT EXISTS idx_data_rows_sensitive ON data_rows(is_sensitive);",
            "CREATE INDEX IF NOT EXISTS idx_compliance_checks_data_id ON compliance_checks(data_id);",
            "CREATE INDEX IF NOT EXISTS idx_compliance_checks_rule_id ON compliance_checks(rule_id);",
            "CREATE INDEX IF NOT EXISTS idx_compliance_checks_compliant ON compliance_checks(is_compliant);",
            "CREATE INDEX IF NOT EXISTS idx_audit_reports_data_id ON audit_reports(data_id);",
            "CREATE INDEX IF NOT EXISTS idx_analysis_sessions_user ON compliance_analysis_sessions(user_id);",
            "CREATE INDEX IF NOT EXISTS idx_analysis_results_session ON compliance_analysis_results(session_id);"
        ]
        
        for index_sql in indexes:
            try:
                connection.execute(text(index_sql))
            except Exception as e:
                logger.warning(f"创建索引失败: {e}")


def run_migration():
    """运行迁移"""
    migration = CreateComplianceAuditTablesMigration()
    manager = MigrationManager()
    
    try:
        manager.run_migration(migration)
        logger.info("✅ 合规审计表迁移完成")
    except Exception as e:
        logger.error(f"❌ 合规审计表迁移失败: {e}")
        raise


if __name__ == "__main__":
    run_migration()
