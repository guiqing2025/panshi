-- 数据合规审计系统数据库表创建脚本 (SQLite版本)
-- 创建时间: 2025-01-23
-- 描述: 创建合规分析、风险评估、敏感信息检测等相关数据表

-- 创建合规规则表
CREATE TABLE IF NOT EXISTS compliance_rules (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    rule_name TEXT NOT NULL,
    rule_type TEXT NOT NULL,
    field_pattern TEXT,
    risk_level TEXT NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    description TEXT,
    industry_type TEXT CHECK (industry_type IN ('healthcare', 'financial', 'general', 'education', 'government')),
    is_active INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 创建合规分析结果表
CREATE TABLE IF NOT EXISTS compliance_analysis (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    document_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    analysis_type TEXT NOT NULL CHECK (analysis_type IN ('comprehensive', 'sensitive_data', 'risk_assessment', 'industry_specific')),
    industry_type TEXT CHECK (industry_type IN ('healthcare', 'financial', 'general', 'education', 'government')),
    risk_score INTEGER NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
    risk_level TEXT NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    compliance_status TEXT NOT NULL CHECK (compliance_status IN ('compliant', 'non_compliant', 'partial_compliant', 'pending')),
    violations TEXT, -- JSON string
    recommendations TEXT, -- JSON string
    sensitive_data TEXT, -- JSON string
    analysis_summary TEXT,
    custom_rules TEXT, -- JSON string
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 创建敏感信息检测表
CREATE TABLE IF NOT EXISTS sensitive_data_detection (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    analysis_id TEXT NOT NULL,
    data_type TEXT NOT NULL CHECK (data_type IN ('personal_id', 'phone_number', 'email', 'bank_account', 'credit_card', 'social_security', 'passport', 'driver_license', 'medical_record', 'financial_data')),
    field_name TEXT,
    field_value TEXT,
    confidence_score REAL NOT NULL CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    risk_level TEXT NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    context TEXT,
    start_position INTEGER,
    end_position INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES compliance_analysis(id) ON DELETE CASCADE
);

-- 创建合规报告表
CREATE TABLE IF NOT EXISTS compliance_reports (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    analysis_id TEXT NOT NULL,
    report_type TEXT NOT NULL,
    report_data TEXT, -- JSON string
    file_path TEXT,
    file_size INTEGER,
    mime_type TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES compliance_analysis(id) ON DELETE CASCADE
);

-- 创建风险告警表
CREATE TABLE IF NOT EXISTS risk_alerts (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL,
    alert_type TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    source TEXT,
    is_resolved INTEGER DEFAULT 0,
    resolution_notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 创建合规监控配置表
CREATE TABLE IF NOT EXISTS compliance_monitoring_config (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL,
    monitoring_enabled INTEGER DEFAULT 0,
    scan_frequency INTEGER DEFAULT 3600, -- 扫描频率（秒）
    alert_threshold INTEGER DEFAULT 70, -- 告警阈值
    industry_type TEXT,
    custom_rules TEXT, -- JSON string
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 创建合规统计快照表
CREATE TABLE IF NOT EXISTS compliance_statistics_snapshots (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id TEXT NOT NULL,
    snapshot_date DATE NOT NULL,
    total_analyses INTEGER DEFAULT 0,
    compliant_analyses INTEGER DEFAULT 0,
    non_compliant_analyses INTEGER DEFAULT 0,
    high_risk_analyses INTEGER DEFAULT 0,
    average_risk_score REAL DEFAULT 0.0,
    risk_distribution TEXT, -- JSON string
    industry_distribution TEXT, -- JSON string
    violation_types TEXT, -- JSON string
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_compliance_rules_industry_type ON compliance_rules(industry_type);
CREATE INDEX IF NOT EXISTS idx_compliance_rules_is_active ON compliance_rules(is_active);
CREATE INDEX IF NOT EXISTS idx_compliance_rules_rule_type ON compliance_rules(rule_type);

CREATE INDEX IF NOT EXISTS idx_compliance_analysis_user_id ON compliance_analysis(user_id);
CREATE INDEX IF NOT EXISTS idx_compliance_analysis_document_id ON compliance_analysis(document_id);
CREATE INDEX IF NOT EXISTS idx_compliance_analysis_risk_level ON compliance_analysis(risk_level);
CREATE INDEX IF NOT EXISTS idx_compliance_analysis_compliance_status ON compliance_analysis(compliance_status);
CREATE INDEX IF NOT EXISTS idx_compliance_analysis_created_at ON compliance_analysis(created_at);

CREATE INDEX IF NOT EXISTS idx_sensitive_data_detection_analysis_id ON sensitive_data_detection(analysis_id);
CREATE INDEX IF NOT EXISTS idx_sensitive_data_detection_data_type ON sensitive_data_detection(data_type);

CREATE INDEX IF NOT EXISTS idx_compliance_reports_analysis_id ON compliance_reports(analysis_id);
CREATE INDEX IF NOT EXISTS idx_compliance_reports_report_type ON compliance_reports(report_type);

CREATE INDEX IF NOT EXISTS idx_risk_alerts_user_id ON risk_alerts(user_id);
CREATE INDEX IF NOT EXISTS idx_risk_alerts_severity ON risk_alerts(severity);
CREATE INDEX IF NOT EXISTS idx_risk_alerts_is_resolved ON risk_alerts(is_resolved);

CREATE INDEX IF NOT EXISTS idx_compliance_monitoring_config_user_id ON compliance_monitoring_config(user_id);
CREATE INDEX IF NOT EXISTS idx_compliance_statistics_snapshots_user_id ON compliance_statistics_snapshots(user_id);
CREATE INDEX IF NOT EXISTS idx_compliance_statistics_snapshots_snapshot_date ON compliance_statistics_snapshots(snapshot_date);
