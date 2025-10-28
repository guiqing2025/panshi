"""
Database migration: Insert default compliance rules
Migration ID: 003
Description: Insert default compliance rules for different industries
"""

from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import logging

logger = logging.getLogger(__name__)


def upgrade(engine):
    """Upgrade database schema"""
    logger.info("Starting migration 003: Insert default compliance rules")
    
    with engine.connect() as conn:
        # Default compliance rules
        default_rules = [
            {
                "rule_name": "GDPR_PII_Processing",
                "rule_type": "Privacy",
                "field_pattern": ".*个人信息.*",
                "risk_level": "high",
                "description": "处理个人信息需遵循GDPR原则",
                "industry_type": "general",
                "is_active": True
            },
            {
                "rule_name": "HIPAA_PHI_Access",
                "rule_type": "Healthcare",
                "field_pattern": ".*患者数据.*",
                "risk_level": "critical",
                "description": "访问患者健康信息需严格授权",
                "industry_type": "healthcare",
                "is_active": True
            },
            {
                "rule_name": "PCI_DSS_Card_Data",
                "rule_type": "Financial",
                "field_pattern": ".*信用卡号.*",
                "risk_level": "critical",
                "description": "存储支付卡数据需符合PCI DSS标准",
                "industry_type": "financial",
                "is_active": True
            },
            {
                "rule_name": "CNA_Data_Security",
                "rule_type": "Security",
                "field_pattern": ".*网络安全法.*",
                "risk_level": "high",
                "description": "网络数据安全需符合中国网络安全法",
                "industry_type": "general",
                "is_active": True
            },
            {
                "rule_name": "GDPR_Data_Breach",
                "rule_type": "Privacy",
                "field_pattern": ".*数据泄露.*",
                "risk_level": "high",
                "description": "数据泄露需及时通知并处理",
                "industry_type": "general",
                "is_active": True
            },
            {
                "rule_name": "CCPA_Consumer_Rights",
                "rule_type": "Privacy",
                "field_pattern": ".*消费者权利.*",
                "risk_level": "medium",
                "description": "保障加州消费者数据权利",
                "industry_type": "general",
                "is_active": True
            },
            {
                "rule_name": "SOX_Financial_Reporting",
                "rule_type": "Financial",
                "field_pattern": ".*财务报告.*",
                "risk_level": "high",
                "description": "财务报告需符合萨班斯-奥克斯利法案",
                "industry_type": "financial",
                "is_active": True
            },
            {
                "rule_name": "ISO27001_Info_Security",
                "rule_type": "Security",
                "field_pattern": ".*信息安全管理.*",
                "risk_level": "medium",
                "description": "实施信息安全管理体系",
                "industry_type": "general",
                "is_active": True
            },
            {
                "rule_name": "FERPA_Student_Privacy",
                "rule_type": "Privacy",
                "field_pattern": ".*学生记录.*",
                "risk_level": "high",
                "description": "保护学生教育记录隐私",
                "industry_type": "education",
                "is_active": True
            },
            {
                "rule_name": "Government_Data_Classification",
                "rule_type": "Security",
                "field_pattern": ".*政府机密.*",
                "risk_level": "critical",
                "description": "政府数据分类和保密要求",
                "industry_type": "government",
                "is_active": True
            }
        ]
        
        # Insert default rules
        for rule in default_rules:
            # Check if rule already exists
            result = conn.execute(text("""
                SELECT COUNT(*) FROM compliance_rules WHERE rule_name = :rule_name
            """), {"rule_name": rule["rule_name"]})
            
            if result.fetchone()[0] == 0:
                conn.execute(text("""
                    INSERT INTO compliance_rules (
                        id, rule_name, rule_type, field_pattern, risk_level, 
                        description, industry_type, is_active, created_at, updated_at
                    ) VALUES (
                        lower(hex(randomblob(16))), :rule_name, :rule_type, :field_pattern, :risk_level,
                        :description, :industry_type, :is_active, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
                    )
                """), rule)
                logger.info(f"Inserted rule: {rule['rule_name']}")
            else:
                logger.info(f"Rule already exists: {rule['rule_name']}")
        
        conn.commit()
        logger.info("Migration 003 completed successfully")


def downgrade(engine):
    """Downgrade database schema"""
    logger.info("Starting rollback of migration 003: Remove default compliance rules")
    
    with engine.connect() as conn:
        # Remove default rules
        default_rule_names = [
            "GDPR_PII_Processing",
            "HIPAA_PHI_Access", 
            "PCI_DSS_Card_Data",
            "CNA_Data_Security",
            "GDPR_Data_Breach",
            "CCPA_Consumer_Rights",
            "SOX_Financial_Reporting",
            "ISO27001_Info_Security",
            "FERPA_Student_Privacy",
            "Government_Data_Classification"
        ]
        
        for rule_name in default_rule_names:
            conn.execute(text("""
                DELETE FROM compliance_rules WHERE rule_name = :rule_name
            """), {"rule_name": rule_name})
            logger.info(f"Removed rule: {rule_name}")
        
        conn.commit()
        logger.info("Migration 003 rollback completed")


def get_migration_info():
    """Get migration information"""
    return {
        "id": "003",
        "name": "insert_default_compliance_rules",
        "description": "Insert default compliance rules for different industries",
        "created_at": datetime.utcnow().isoformat(),
        "dependencies": ["002"]
    }
