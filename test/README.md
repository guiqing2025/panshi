# 测试说明

## 服务状态

服务正在启动中（加载AI模型需要一些时间），请等待30-60秒后开始测试。

## 最简单的测试方法

### 方法1: 使用Swagger UI（推荐）

1. **等待服务完全启动**（约30-60秒）
2. **打开浏览器访问**: http://localhost:8888/api/docs
3. **在Swagger UI中测试所有API端点**

这是最简单的方法，因为：
- 不需要写代码
- 可以查看所有API文档
- 可以直接测试API
- 可以查看请求/响应示例

### 方法2: 运行快速测试脚本

```bash
cd /home/qwkj/drass
python3 test/quick_test.py
```

### 方法3: 使用pytest

```bash
cd /home/qwkj/drass
pytest test/test_legal_compliance_system.py -v
```

## 重要提示：认证问题

大部分新API需要认证。如果遇到401错误，需要：

1. **获取认证token**:
   ```bash
   curl -X POST http://localhost:8888/api/v1/auth/login \
     -H "Content-Type: application/json" \
     -d '{"username": "admin", "password": "admin123"}'
   ```

2. **使用token访问API**:
   ```bash
   curl http://localhost:8888/api/v1/rules \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```

3. **或者在Swagger UI中点击"Authorize"按钮**，输入token

## 检查服务是否就绪

```bash
# 检查服务健康状态
curl http://localhost:8888/health

# 如果返回JSON，说明服务已就绪
```

## 测试新功能

### 1. 规则管理 (`/api/v1/rules`)
- 创建、查询、更新、删除规则
- 批量导入/导出
- 规则测试

### 2. 法律应用 (`/api/v1/legal`)
- 实体抽取
- 义务识别
- 关系识别
- 合规评估

### 3. 知识图谱 (`/api/v1/knowledge-graph`)
- 构建图谱
- 查询图谱
- 获取实体关系

### 4. 规则生成 (`/api/v1/rule-generation`)
- 生成规则草稿
- 转换表达式
- 验证表达式

### 5. 可信数据空间 (`/api/v1/trusted-space`)
- 生成策略文件
- 导出策略
- 验证策略

## 查看详细测试指南

查看 `/home/qwkj/drass/TEST_GUIDE.md` 获取完整的测试说明。

