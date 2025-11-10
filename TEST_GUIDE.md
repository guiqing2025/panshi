# 测试指南

## 快速开始

### 1. 确保服务运行

服务运行在端口 **8888**：

```bash
# 检查服务状态
curl http://localhost:8888/health

# 或访问API文档
# 浏览器打开: http://localhost:8888/api/docs
```

### 2. 运行快速测试

```bash
# 方式1: 使用Python快速测试脚本
cd /home/qwkj/drass
python3 test/quick_test.py

# 方式2: 使用pytest运行完整测试
pytest test/test_legal_compliance_system.py -v

# 方式3: 使用测试脚本
bash test/run_tests.sh
```

## 测试内容

### 1. 规则管理API测试

```bash
# 创建规则
curl -X POST http://localhost:8888/api/v1/rules \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "rule_name": "测试规则-身份证号",
    "rule_type": "PII",
    "field_pattern": "^\\d{17}[\\dXx]$",
    "risk_level": "high",
    "description": "身份证号格式检查",
    "industry_type": "general",
    "is_active": true
  }'

# 获取规则列表
curl http://localhost:8888/api/v1/rules \
  -H "Authorization: Bearer YOUR_TOKEN"

# 测试规则
curl -X POST http://localhost:8888/api/v1/rules/{rule_id}/test \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"test_content": "110101199001011234"}'
```

### 2. 法律应用API测试

```bash
# 提取法律实体
curl -X POST http://localhost:8888/api/v1/legal/entities \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "text": "根据《个人信息保护法》第13条规定，处理个人信息应当取得个人同意。"
  }'

# 识别法律义务
curl -X POST http://localhost:8888/api/v1/legal/obligations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "text": "数据处理者应当告知数据主体数据处理的目的、方式等信息。"
  }'
```

### 3. 知识图谱API测试

```bash
# 构建知识图谱
curl -X POST http://localhost:8888/api/v1/knowledge-graph/build \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "document_id": "your-document-id",
    "document_text": "根据《个人信息保护法》处理个人信息应当取得个人同意。"
  }'

# 查询知识图谱
curl "http://localhost:8888/api/v1/knowledge-graph/query?query=个人信息保护法&limit=10" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 4. 规则生成API测试

```bash
# 生成规则草稿
curl -X POST http://localhost:8888/api/v1/rule-generation/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "knowledge_graph": {
      "entities": [
        {"type": "法规", "name": "个人信息保护法"},
        {"type": "义务项", "name": "取得个人同意"}
      ],
      "relations": [
        {"source": "个人信息保护法", "target": "取得个人同意", "relation_type": "约束"}
      ]
    },
    "context": {
      "text": "处理个人信息应当取得个人同意",
      "description": "生成关于个人同意的合规规则"
    }
  }'
```

### 5. 可信数据空间API测试

```bash
# 生成策略文件
curl -X POST http://localhost:8888/api/v1/trusted-space/policies/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "rule_ids": [],
    "format": "json"
  }'

# 导出策略文件
curl "http://localhost:8888/api/v1/trusted-space/policies/export?format=json" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 使用API文档测试

最简单的方式是使用Swagger UI：

1. **打开浏览器访问**: http://localhost:8888/api/docs
2. **点击"Authorize"按钮**，输入token（如果需要）
3. **选择要测试的API端点**
4. **点击"Try it out"**
5. **填写请求参数**
6. **点击"Execute"执行**

## 认证说明

大部分API需要认证。有两种方式：

### 方式1: 使用JWT Token

```bash
# 先登录获取token
curl -X POST http://localhost:8888/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "your_username",
    "password": "your_password"
  }'

# 使用返回的token访问API
curl http://localhost:8888/api/v1/rules \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 方式2: 临时禁用认证（仅用于测试）

可以临时修改API文件，移除 `Depends(get_current_active_user)` 依赖。

## 常见问题

### 1. 404 Not Found

- 检查服务是否完全启动（等待30-60秒）
- 检查路由路径是否正确
- 检查API文档中的实际路径

### 2. 401 Unauthorized

- 检查是否提供了正确的认证token
- 检查token是否过期

### 3. 500 Internal Server Error

- 查看服务日志: `tail -f /tmp/uvicorn_8888.log`
- 检查数据库连接
- 检查LLM服务是否可用

## 测试检查清单

- [ ] 服务健康检查通过
- [ ] 规则管理API（创建、查询、更新、删除）
- [ ] 法律应用API（实体抽取、义务识别）
- [ ] 知识图谱API（构建、查询）
- [ ] 规则生成API（生成、转换、验证）
- [ ] 可信数据空间API（策略生成、导出）
- [ ] 集成测试（完整工作流）

## 性能测试

```bash
# 运行压力测试
pytest test/test_performance_stress.py -v

# 运行系统集成测试
pytest test/test_system_integration.py -v
```

## 查看日志

```bash
# 查看服务日志
tail -f /tmp/uvicorn_8888.log

# 查看应用日志
tail -f services/main-app/data/*.log
```

