-- 数据合规审计系统数据库表创建脚本
-- 创建时间: 2025-01-23
-- 描述: 创建合规分析、风险评估、敏感信息检测等相关数据表

-- 创建合规规则表
CREATE TABLE IF NOT EXISTS compliance_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rule_name VARCHAR(100) NOT NULL,
    rule_type VARCHAR(50) NOT NULL,
    field_pattern TEXT,
    risk_level VARCHAR(20) NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    description TEXT,
    industry_type VARCHAR(50) CHECK (industry_type IN ('healthcare', 'financial', 'general', 'education', 'government')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建合规分析结果表
CREATE TABLE IF NOT EXISTS compliance_analysis (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL,
    user_id UUID NOT NULL,
    analysis_type VARCHAR(50) NOT NULL CHECK (analysis_type IN ('comprehensive', 'sensitive_data', 'risk_assessment', 'industry_specific')),
    industry_type VARCHAR(50) CHECK (industry_type IN ('healthcare', 'financial', 'general', 'education', 'government')),
    risk_score INTEGER NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
    risk_level VARCHAR(20) NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    compliance_status VARCHAR(20) NOT NULL CHECK (compliance_status IN ('compliant', 'non_compliant', 'partial_compliant', 'pending')),
    violations JSONB,
    recommendations JSONB,
    sensitive_data JSONB,
    analysis_summary TEXT,
    custom_rules JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建敏感信息检测表
CREATE TABLE IF NOT EXISTS sensitive_data_detection (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id UUID NOT NULL REFERENCES compliance_analysis(id) ON DELETE CASCADE,
    data_type VARCHAR(50) NOT NULL CHECK (data_type IN ('personal_id', 'phone_number', 'email', 'bank_account', 'credit_card', 'social_security', 'passport', 'driver_license', 'medical_record', 'financial_data')),
    field_name VARCHAR(100),
    field_value TEXT,
    confidence_score DECIMAL(3,2) NOT NULL CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    risk_level VARCHAR(20) NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    context TEXT,
    start_position INTEGER,
    end_position INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建合规报告表
CREATE TABLE IF NOT EXISTS compliance_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id UUID NOT NULL REFERENCES compliance_analysis(id) ON DELETE CASCADE,
    report_type VARCHAR(50) NOT NULL,
    report_data JSONB,
    file_path VARCHAR(500),
    file_size BIGINT,
    mime_type VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建风险告警表
CREATE TABLE IF NOT EXISTS risk_alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    alert_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    source VARCHAR(100),
    is_resolved BOOLEAN DEFAULT FALSE,
    resolution_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建合规监控配置表
CREATE TABLE IF NOT EXISTS compliance_monitoring_config (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    monitoring_enabled BOOLEAN DEFAULT FALSE,
    scan_frequency INTEGER DEFAULT 3600, -- 扫描频率（秒）
    alert_threshold INTEGER DEFAULT 70, -- 告警阈值
    industry_type VARCHAR(50),
    custom_rules JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建合规统计快照表
CREATE TABLE IF NOT EXISTS compliance_statistics_snapshots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    snapshot_date DATE NOT NULL,
    total_analyses INTEGER DEFAULT 0,
    compliant_analyses INTEGER DEFAULT 0,
    non_compliant_analyses INTEGER DEFAULT 0,
    high_risk_analyses INTEGER DEFAULT 0,
    average_risk_score DECIMAL(5,2) DEFAULT 0.0,
    risk_distribution JSONB,
    industry_distribution JSONB,
    violation_types JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
CREATE INDEX IF NOT EXISTS idx_sensitive_data_detection_risk_level ON sensitive_data_detection(risk_level);

CREATE INDEX IF NOT EXISTS idx_compliance_reports_analysis_id ON compliance_reports(analysis_id);
CREATE INDEX IF NOT EXISTS idx_compliance_reports_report_type ON compliance_reports(report_type);

CREATE INDEX IF NOT EXISTS idx_risk_alerts_user_id ON risk_alerts(user_id);
CREATE INDEX IF NOT EXISTS idx_risk_alerts_is_resolved ON risk_alerts(is_resolved);
CREATE INDEX IF NOT EXISTS idx_risk_alerts_severity ON risk_alerts(severity);
CREATE INDEX IF NOT EXISTS idx_risk_alerts_created_at ON risk_alerts(created_at);

CREATE INDEX IF NOT EXISTS idx_compliance_monitoring_config_user_id ON compliance_monitoring_config(user_id);
CREATE INDEX IF NOT EXISTS idx_compliance_monitoring_config_monitoring_enabled ON compliance_monitoring_config(monitoring_enabled);

CREATE INDEX IF NOT EXISTS idx_compliance_statistics_snapshots_user_id ON compliance_statistics_snapshots(user_id);
CREATE INDEX IF NOT EXISTS idx_compliance_statistics_snapshots_snapshot_date ON compliance_statistics_snapshots(snapshot_date);

-- 创建触发器函数用于自动更新updated_at字段
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为需要自动更新updated_at的表创建触发器
CREATE TRIGGER update_compliance_rules_updated_at 
    BEFORE UPDATE ON compliance_rules 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_compliance_analysis_updated_at 
    BEFORE UPDATE ON compliance_analysis 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_risk_alerts_updated_at 
    BEFORE UPDATE ON risk_alerts 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_compliance_monitoring_config_updated_at 
    BEFORE UPDATE ON compliance_monitoring_config 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 插入默认合规规则
INSERT INTO compliance_rules (rule_name, rule_type, field_pattern, risk_level, description, industry_type, is_active) VALUES
('身份证号格式检查', 'PII', '^\d{17}[\dXx]$', 'high', '身份证号必须符合18位格式', 'general', true),
('手机号格式检查', 'PII', '^1[3-9]\d{9}$', 'medium', '手机号必须符合中国大陆格式', 'general', true),
('邮箱格式检查', 'PII', '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$', 'low', '邮箱地址格式检查', 'general', true),
('银行账号检测', 'SENSITIVE', '\b\d{16,19}\b', 'high', '银行账号检测规则', 'general', true),
('信用卡号检测', 'SENSITIVE', '\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', 'high', '信用卡号检测规则', 'general', true),
('患者信息检测', 'PHI', '(患者|病历|诊断|治疗|药物)', 'high', '患者隐私信息检测', 'healthcare', true),
('支付卡数据检测', 'PCI', '(信用卡|借记卡|支付|交易)', 'high', '支付卡数据检测', 'financial', true),
('客户身份信息检测', 'KYC', '(客户|身份|认证|验证)', 'medium', '客户身份信息检测', 'financial', true);

-- 创建视图用于统计查询
CREATE OR REPLACE VIEW compliance_analysis_summary AS
SELECT 
    ca.id,
    ca.document_id,
    ca.user_id,
    ca.analysis_type,
    ca.industry_type,
    ca.risk_score,
    ca.risk_level,
    ca.compliance_status,
    ca.created_at,
    CASE 
        WHEN ca.violations IS NOT NULL THEN jsonb_array_length(ca.violations)
        ELSE 0
    END as violations_count,
    CASE 
        WHEN ca.sensitive_data IS NOT NULL THEN jsonb_array_length(ca.sensitive_data)
        ELSE 0
    END as sensitive_data_count
FROM compliance_analysis ca;

-- 创建视图用于风险告警统计
CREATE OR REPLACE VIEW risk_alerts_summary AS
SELECT 
    ra.user_id,
    ra.severity,
    COUNT(*) as alert_count,
    COUNT(CASE WHEN ra.is_resolved = false THEN 1 END) as unresolved_count,
    COUNT(CASE WHEN ra.is_resolved = true THEN 1 END) as resolved_count
FROM risk_alerts ra
GROUP BY ra.user_id, ra.severity;

-- 创建函数用于计算合规评分
CREATE OR REPLACE FUNCTION calculate_compliance_score(
    p_user_id UUID,
    p_start_date DATE DEFAULT CURRENT_DATE - INTERVAL '30 days',
    p_end_date DATE DEFAULT CURRENT_DATE
)
RETURNS DECIMAL(5,2) AS $$
DECLARE
    total_analyses INTEGER;
    compliant_analyses INTEGER;
    compliance_score DECIMAL(5,2);
BEGIN
    -- 获取总分析数
    SELECT COUNT(*) INTO total_analyses
    FROM compliance_analysis
    WHERE user_id = p_user_id
    AND created_at::date BETWEEN p_start_date AND p_end_date;
    
    -- 获取合规分析数
    SELECT COUNT(*) INTO compliant_analyses
    FROM compliance_analysis
    WHERE user_id = p_user_id
    AND compliance_status = 'compliant'
    AND created_at::date BETWEEN p_start_date AND p_end_date;
    
    -- 计算合规评分
    IF total_analyses > 0 THEN
        compliance_score := (compliant_analyses::DECIMAL / total_analyses::DECIMAL) * 100;
    ELSE
        compliance_score := 0;
    END IF;
    
    RETURN compliance_score;
END;
$$ LANGUAGE plpgsql;

-- 创建函数用于获取用户风险统计
CREATE OR REPLACE FUNCTION get_user_risk_statistics(p_user_id UUID)
RETURNS TABLE(
    risk_level VARCHAR(20),
    analysis_count BIGINT,
    percentage DECIMAL(5,2)
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        ca.risk_level,
        COUNT(*) as analysis_count,
        ROUND((COUNT(*)::DECIMAL / SUM(COUNT(*)) OVER()) * 100, 2) as percentage
    FROM compliance_analysis ca
    WHERE ca.user_id = p_user_id
    GROUP BY ca.risk_level
    ORDER BY 
        CASE ca.risk_level
            WHEN 'critical' THEN 1
            WHEN 'high' THEN 2
            WHEN 'medium' THEN 3
            WHEN 'low' THEN 4
        END;
END;
$$ LANGUAGE plpgsql;

-- 创建函数用于清理过期数据
CREATE OR REPLACE FUNCTION cleanup_old_compliance_data(
    p_days_to_keep INTEGER DEFAULT 90
)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER := 0;
BEGIN
    -- 删除过期的分析结果（保留最近N天的数据）
    DELETE FROM compliance_analysis
    WHERE created_at < CURRENT_TIMESTAMP - INTERVAL '1 day' * p_days_to_keep;
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    -- 删除过期的告警（保留最近N天的数据）
    DELETE FROM risk_alerts
    WHERE created_at < CURRENT_TIMESTAMP - INTERVAL '1 day' * p_days_to_keep
    AND is_resolved = true;
    
    -- 删除过期的统计快照（保留最近N天的数据）
    DELETE FROM compliance_statistics_snapshots
    WHERE snapshot_date < CURRENT_DATE - INTERVAL '1 day' * p_days_to_keep;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- 创建定期清理任务（需要配合cron或调度器使用）
-- 示例：每天凌晨2点执行清理任务
-- 0 2 * * * psql -d your_database -c "SELECT cleanup_old_compliance_data(90);"

-- 添加表注释
COMMENT ON TABLE compliance_rules IS '合规规则表，存储各种合规检查规则';
COMMENT ON TABLE compliance_analysis IS '合规分析结果表，存储文档合规性分析结果';
COMMENT ON TABLE sensitive_data_detection IS '敏感信息检测表，存储检测到的敏感信息详情';
COMMENT ON TABLE compliance_reports IS '合规报告表，存储生成的合规报告信息';
COMMENT ON TABLE risk_alerts IS '风险告警表，存储系统生成的风险告警';
COMMENT ON TABLE compliance_monitoring_config IS '合规监控配置表，存储用户的监控配置';
COMMENT ON TABLE compliance_statistics_snapshots IS '合规统计快照表，存储历史统计信息';

-- 添加列注释
COMMENT ON COLUMN compliance_rules.rule_name IS '规则名称';
COMMENT ON COLUMN compliance_rules.rule_type IS '规则类型（PII、SENSITIVE、PHI等）';
COMMENT ON COLUMN compliance_rules.field_pattern IS '字段匹配模式（正则表达式）';
COMMENT ON COLUMN compliance_rules.risk_level IS '风险等级（low、medium、high、critical）';
COMMENT ON COLUMN compliance_rules.industry_type IS '适用行业类型';

COMMENT ON COLUMN compliance_analysis.risk_score IS '风险评分（0-100）';
COMMENT ON COLUMN compliance_analysis.risk_level IS '风险等级';
COMMENT ON COLUMN compliance_analysis.compliance_status IS '合规状态';
COMMENT ON COLUMN compliance_analysis.violations IS '违规项详情（JSON格式）';
COMMENT ON COLUMN compliance_analysis.recommendations IS '修复建议（JSON格式）';
COMMENT ON COLUMN compliance_analysis.sensitive_data IS '敏感数据详情（JSON格式）';

COMMENT ON COLUMN sensitive_data_detection.data_type IS '敏感数据类型';
COMMENT ON COLUMN sensitive_data_detection.confidence_score IS '置信度分数（0.0-1.0）';
COMMENT ON COLUMN sensitive_data_detection.context IS '上下文信息';

COMMENT ON COLUMN risk_alerts.alert_type IS '告警类型';
COMMENT ON COLUMN risk_alerts.severity IS '严重程度';
COMMENT ON COLUMN risk_alerts.is_resolved IS '是否已解决';
