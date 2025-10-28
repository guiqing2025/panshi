客户希望通过交互式流程来验证数据处理过程的合规性。

1. 客户核心诉求：数据合规性可视化验证
客户希望在一个演示环境中，直观地展示数据从上传到经合规规则处理并产生审计日志的全流程。
客户的核心需求是评估用户上传的实际数据（如Excel表格、文档）是否存在潜在风险，例如个人信息（手机号、身份证号等），并能清晰地了解具体的违规项及修复建议。

2. 关键技术功能点明确
智能化分析报告： 系统需要能够接收并识别用户的上传文档，并生成一份关于其合规状况的分析报告。
动态合规监控： 系统需要具备对文档进行实时监控和检测的能力，当数据经过处理后，能即时反馈其是否符合各项合规规则所定义的“标准”。
针对不同行业的定制化版本： 计划为医疗和金融等特定行业制作专用的演示版本，以便应对之后的客户宣讲会议。需根据各行业特性设定不同的规则。

我现在需要把客户给出的数据文档进行一个审计，我需要这个系统有一个审计功能如下：

举个交通违章停车的例子：
假设我现在在开车到一条马路上，但是我现在想停车，但是我不清楚这条路是不是可以停车，我要知道的两个点才知道能不能停车，第一：这条陆路是否可以停车？第二：如果这条马路可以停车，那么我想知道这条马路那个时间段可以停车？对吧，所以首先要制定规则，明确哪里可以停车，哪里不可以停车，什么时间段可以停车和什么时间段不可以停车，并将这些规则告知所有交通参与者。那到下一个问题，怎么查这辆车是否违章停车了，怎么捕捉？查停车时需要捕捉证据，要么你用人工每一条马路区盯着（虽然这是一种方法，但是显然是做不到的，人力太大，效力低下），要么就是监控（电子眼）在每一条马路安装监控，你捕捉停车的信息（这个是可行的），有了停车的信息是不是要和之前制定的规则进行对比，然后才有了结论？什么结论？结论需要有两个点：第一/你违反了那一条规定。第二/你在那一条马路违反了规定。结论出在这条马路是不可以停车的，这条马路在这个时间段是不可以停车的。

现在把这个例子里面讲的变成我想实现这个审计的功能。

## 数据合规审计的数据库操作模拟例子

基于交通违章停车的例子，我来设计一个数据合规审计的模拟场景：

### 场景设定：企业员工信息数据合规检查

假设一家公司需要上传员工信息表格进行合规性检查，系统需要验证数据是否符合《个人信息保护法》等相关法规。

### 第一步：制定合规规则（类似交通规则制定）

```sql
-- 创建合规规则表
CREATE TABLE compliance_rules (
    rule_id INT PRIMARY KEY,
    rule_name VARCHAR(100),
    rule_type VARCHAR(50), -- 'PII', 'SENSITIVE', 'RETENTION'等
    field_pattern VARCHAR(200), -- 匹配字段的正则表达式
    risk_level VARCHAR(20), -- 'HIGH', 'MEDIUM', 'LOW'
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 插入具体的合规规则
INSERT INTO compliance_rules VALUES 
(1, '手机号格式检查', 'PII', '^1[3-9]\d{9}$', 'HIGH', '手机号必须符合中国大陆格式'),
(2, '身份证号格式检查', 'PII', '^\d{17}[\dXx]$', 'HIGH', '身份证号必须符合18位格式'),
(3, '敏感信息检测', 'SENSITIVE', '(银行账号|信用卡|密码)', 'HIGH', '禁止包含银行账号等敏感信息'),
(4, '数据保留期限', 'RETENTION', NULL, 'MEDIUM', '员工数据保留期限不超过3年');
```

### 第二步：数据上传和检测（类似监控捕捉违章）

```sql
-- 创建上传数据表
CREATE TABLE uploaded_data (
    data_id INT PRIMARY KEY,
    file_name VARCHAR(200),
    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'PENDING' -- 'PENDING', 'PROCESSING', 'COMPLETED'
);

-- 创建数据行表（存储具体的上传数据）
CREATE TABLE data_rows (
    row_id INT PRIMARY KEY,
    data_id INT,
    row_number INT,
    field_name VARCHAR(100),
    field_value TEXT,
    FOREIGN KEY (data_id) REFERENCES uploaded_data(data_id)
);

-- 模拟上传员工信息数据
INSERT INTO uploaded_data (data_id, file_name) VALUES (1, '员工信息表_20241201.xlsx');

-- 模拟数据行（从Excel解析后的数据）
INSERT INTO data_rows VALUES 
(1, 1, 1, '姓名', '张三'),
(2, 1, 1, '手机号', '13812345678'),
(3, 1, 1, '身份证号', '110101199001011234'),
(4, 1, 1, '银行账号', '6222021234567890123'),
(5, 1, 2, '姓名', '李四'),
(6, 1, 2, '手机号', '13987654321'),
(7, 1, 2, '身份证号', '110101199002021234');
```

### 第三步：合规性检测和审计（类似违章判定）

```sql
-- 创建检测结果表
CREATE TABLE compliance_checks (
    check_id INT PRIMARY KEY,
    data_id INT,
    row_id INT,
    rule_id INT,
    field_name VARCHAR(100),
    field_value TEXT,
    is_compliant BOOLEAN,
    violation_reason TEXT,
    risk_score INT,
    check_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (data_id) REFERENCES uploaded_data(data_id),
    FOREIGN KEY (rule_id) REFERENCES compliance_rules(rule_id)
);

-- 执行合规性检测（模拟系统自动检测过程）
-- 检测手机号格式
INSERT INTO compliance_checks (check_id, data_id, row_id, rule_id, field_name, field_value, is_compliant, violation_reason, risk_score)
SELECT 
    1, 1, 2, 1, '手机号', '13812345678', 
    CASE WHEN '13812345678' REGEXP '^1[3-9]\d{9}$' THEN TRUE ELSE FALSE END,
    CASE WHEN '13812345678' REGEXP '^1[3-9]\d{9}$' THEN NULL ELSE '手机号格式不符合要求' END,
    CASE WHEN '13812345678' REGEXP '^1[3-9]\d{9}$' THEN 0 ELSE 80 END;

-- 检测身份证号格式
INSERT INTO compliance_checks (check_id, data_id, row_id, rule_id, field_name, field_value, is_compliant, violation_reason, risk_score)
SELECT 
    2, 1, 3, 2, '身份证号', '110101199001011234',
    CASE WHEN '110101199001011234' REGEXP '^\d{17}[\dXx]$' THEN TRUE ELSE FALSE END,
    CASE WHEN '110101199001011234' REGEXP '^\d{17}[\dXx]$' THEN NULL ELSE '身份证号格式不符合要求' END,
    CASE WHEN '110101199001011234' REGEXP '^\d{17}[\dXx]$' THEN 0 ELSE 90 END;

-- 检测敏感信息
INSERT INTO compliance_checks (check_id, data_id, row_id, rule_id, field_name, field_value, is_compliant, violation_reason, risk_score)
SELECT 
    3, 1, 4, 3, '银行账号', '6222021234567890123',
    CASE WHEN '6222021234567890123' REGEXP '(银行账号|信用卡|密码)' THEN FALSE ELSE TRUE END,
    CASE WHEN '6222021234567890123' REGEXP '(银行账号|信用卡|密码)' THEN '包含敏感银行信息' ELSE NULL END,
    CASE WHEN '6222021234567890123' REGEXP '(银行账号|信用卡|密码)' THEN 95 ELSE 0 END;
```

### 第四步：生成审计报告（类似违章处罚决定书）

```sql
-- 创建审计报告表
CREATE TABLE audit_reports (
    report_id INT PRIMARY KEY,
    data_id INT,
    total_rows INT,
    total_violations INT,
    high_risk_count INT,
    medium_risk_count INT,
    low_risk_count INT,
    overall_risk_score DECIMAL(5,2),
    report_generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (data_id) REFERENCES uploaded_data(data_id)
);

-- 生成审计报告
INSERT INTO audit_reports (report_id, data_id, total_rows, total_violations, high_risk_count, medium_risk_count, low_risk_count, overall_risk_score)
SELECT 
    1, 1, 
    COUNT(DISTINCT dr.row_number),
    COUNT(CASE WHEN cc.is_compliant = FALSE THEN 1 END),
    COUNT(CASE WHEN cc.is_compliant = FALSE AND cr.risk_level = 'HIGH' THEN 1 END),
    COUNT(CASE WHEN cc.is_compliant = FALSE AND cr.risk_level = 'MEDIUM' THEN 1 END),
    COUNT(CASE WHEN cc.is_compliant = FALSE AND cr.risk_level = 'LOW' THEN 1 END),
    AVG(cc.risk_score)
FROM data_rows dr
LEFT JOIN compliance_checks cc ON dr.row_id = cc.row_id
LEFT JOIN compliance_rules cr ON cc.rule_id = cr.rule_id
WHERE dr.data_id = 1;

-- 查询详细的违规报告
SELECT 
    dr.row_number as '数据行号',
    cc.field_name as '违规字段',
    cc.field_value as '违规内容',
    cr.rule_name as '违反规则',
    cc.violation_reason as '违规原因',
    cr.risk_level as '风险等级',
    cc.risk_score as '风险评分'
FROM compliance_checks cc
JOIN compliance_rules cr ON cc.rule_id = cr.rule_id
JOIN data_rows dr ON cc.row_id = dr.row_id
WHERE cc.is_compliant = FALSE
ORDER BY cc.risk_score DESC;
```

### 审计结论（类似违章处罚结论）

基于上述数据库操作，系统会生成类似以下结论：

1. **违规项目识别**：
   - 第1行数据：银行账号字段包含敏感信息，违反敏感信息保护规则
   - 风险等级：高风险（95分）

2. **具体违规位置**：
   - 文件：员工信息表_20241201.xlsx
   - 行号：第1行
   - 字段：银行账号
   - 内容：6222021234567890123

3. **修复建议**：
   - 移除银行账号等敏感信息
   - 如需保留，应进行脱敏处理
   - 建议使用加密存储

这个例子展示了如何通过数据库操作实现数据合规审计的完整流程，从规则制定到数据检测再到审计报告生成，完全对应交通违章的例子。