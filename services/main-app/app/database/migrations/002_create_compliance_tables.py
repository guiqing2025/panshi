"""
Database migration: Create compliance tables
Migration ID: 002
Description: Create compliance analysis, rules, and monitoring tables
"""

from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import logging

logger = logging.getLogger(__name__)


def upgrade(engine):
    """Upgrade database schema"""
    logger.info("Starting migration 002: Create compliance tables")
    
    with engine.connect() as conn:
        # Create compliance_rules table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS compliance_rules (
                id TEXT PRIMARY KEY,
                rule_name VARCHAR(100) NOT NULL,
                rule_type VARCHAR(50) NOT NULL,
                field_pattern TEXT,
                risk_level VARCHAR(20) NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
                description TEXT,
                industry_type VARCHAR(50) CHECK (industry_type IN ('healthcare', 'financial', 'general', 'education', 'government')),
                is_active BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Create compliance_analysis table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS compliance_analysis (
                id TEXT PRIMARY KEY,
                document_id VARCHAR(100) NOT NULL,
                user_id VARCHAR(100) NOT NULL,
                analysis_type VARCHAR(50) NOT NULL CHECK (analysis_type IN ('comprehensive', 'sensitive_data', 'risk_assessment', 'industry_specific')),
                industry_type VARCHAR(50) CHECK (industry_type IN ('healthcare', 'financial', 'general', 'education', 'government')),
                risk_score INTEGER NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
                risk_level VARCHAR(20) NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
                compliance_status VARCHAR(20) NOT NULL CHECK (compliance_status IN ('compliant', 'non_compliant', 'partial_compliant', 'pending')),
                violations TEXT,
                recommendations TEXT,
                sensitive_data TEXT,
                analysis_summary TEXT,
                custom_rules TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Create sensitive_data_detection table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS sensitive_data_detection (
                id TEXT PRIMARY KEY,
                analysis_id TEXT NOT NULL,
                data_type VARCHAR(50) NOT NULL CHECK (data_type IN ('personal_id', 'phone_number', 'email', 'bank_account', 'credit_card', 'social_security', 'passport', 'driver_license', 'medical_record', 'financial_data')),
                field_name VARCHAR(100),
                field_value TEXT,
                confidence_score DECIMAL(3,2) NOT NULL CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
                risk_level VARCHAR(20) NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
                context TEXT,
                start_position INTEGER,
                end_position INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES compliance_analysis(id) ON DELETE CASCADE
            )
        """))
        
        # Create compliance_reports table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS compliance_reports (
                id TEXT PRIMARY KEY,
                analysis_id TEXT NOT NULL,
                report_type VARCHAR(50) NOT NULL,
                report_data TEXT,
                file_path VARCHAR(500),
                file_size BIGINT,
                mime_type VARCHAR(100),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (analysis_id) REFERENCES compliance_analysis(id) ON DELETE CASCADE
            )
        """))
        
        # Create risk_alerts table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS risk_alerts (
                id TEXT PRIMARY KEY,
                user_id VARCHAR(100) NOT NULL,
                alert_type VARCHAR(50) NOT NULL,
                severity VARCHAR(20) NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
                title VARCHAR(200) NOT NULL,
                description TEXT NOT NULL,
                source VARCHAR(100),
                is_resolved BOOLEAN DEFAULT 0,
                resolution_notes TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Create compliance_monitoring_config table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS compliance_monitoring_config (
                id TEXT PRIMARY KEY,
                user_id VARCHAR(100) NOT NULL,
                monitoring_enabled BOOLEAN DEFAULT 0,
                scan_frequency INTEGER DEFAULT 3600,
                alert_threshold INTEGER DEFAULT 70,
                industry_type VARCHAR(50),
                custom_rules TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Create compliance_statistics_snapshots table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS compliance_statistics_snapshots (
                id TEXT PRIMARY KEY,
                user_id VARCHAR(100) NOT NULL,
                snapshot_date DATE NOT NULL,
                total_analyses INTEGER DEFAULT 0,
                compliant_analyses INTEGER DEFAULT 0,
                non_compliant_analyses INTEGER DEFAULT 0,
                high_risk_analyses INTEGER DEFAULT 0,
                average_risk_score DECIMAL(5,2) DEFAULT 0.0,
                risk_distribution TEXT,
                industry_distribution TEXT,
                violation_types TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Create indexes for compliance_rules
        rule_indexes = [
            "CREATE INDEX IF NOT EXISTS idx_compliance_rules_industry_type ON compliance_rules(industry_type)",
            "CREATE INDEX IF NOT EXISTS idx_compliance_rules_is_active ON compliance_rules(is_active)",
            "CREATE INDEX IF NOT EXISTS idx_compliance_rules_rule_type ON compliance_rules(rule_type)"
        ]
        
        for index_sql in rule_indexes:
            conn.execute(text(index_sql))
        
        # Create indexes for compliance_analysis
        analysis_indexes = [
            "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_user_id ON compliance_analysis(user_id)",
            "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_document_id ON compliance_analysis(document_id)",
            "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_risk_level ON compliance_analysis(risk_level)",
            "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_compliance_status ON compliance_analysis(compliance_status)",
            "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_created_at ON compliance_analysis(created_at)"
        ]
        
        for index_sql in analysis_indexes:
            conn.execute(text(index_sql))
        
        # Create indexes for sensitive_data_detection
        detection_indexes = [
            "CREATE INDEX IF NOT EXISTS idx_sensitive_data_detection_analysis_id ON sensitive_data_detection(analysis_id)",
            "CREATE INDEX IF NOT EXISTS idx_sensitive_data_detection_data_type ON sensitive_data_detection(data_type)"
        ]
        
        for index_sql in detection_indexes:
            conn.execute(text(index_sql))
        
        conn.commit()
        logger.info("Migration 002 completed successfully")


def downgrade(engine):
    """Downgrade database schema"""
    logger.info("Starting rollback of migration 002: Drop compliance tables")
    
    with engine.connect() as conn:
        # Drop tables in reverse order to handle foreign key constraints
        conn.execute(text("DROP TABLE IF EXISTS compliance_statistics_snapshots"))
        conn.execute(text("DROP TABLE IF EXISTS compliance_monitoring_config"))
        conn.execute(text("DROP TABLE IF EXISTS risk_alerts"))
        conn.execute(text("DROP TABLE IF EXISTS compliance_reports"))
        conn.execute(text("DROP TABLE IF EXISTS sensitive_data_detection"))
        conn.execute(text("DROP TABLE IF EXISTS compliance_analysis"))
        conn.execute(text("DROP TABLE IF EXISTS compliance_rules"))
        conn.commit()
        logger.info("Migration 002 rollback completed")


def get_migration_info():
    """Get migration information"""
    return {
        "id": "002",
        "name": "create_compliance_tables",
        "description": "Create compliance analysis, rules, and monitoring tables",
        "created_at": datetime.utcnow().isoformat(),
        "dependencies": ["001"]
    }
