# 服务地址信息

## 主要服务地址

### 后端服务 (Backend API)
- **地址**: http://localhost:8888
- **状态**: ✅ 运行中
- **API文档**: http://localhost:8888/api/docs
- **健康检查**: http://localhost:8888/health
- **根路径**: http://localhost:8888/

### 前端服务 (Frontend)
- **开发环境**: http://localhost:5173
- **状态**: ✅ 运行中
- **配置**: 通过Vite代理连接到后端 `http://localhost:8888`

### LLM服务
- **地址**: http://localhost:8001/v1
- **状态**: ✅ 运行中
- **模型**: vllm (DeepSeek-R1-0528-Qwen3-8B)
- **API Key**: 123456 (默认)

### 向量库服务 (ChromaDB)
- **地址**: http://localhost:8005
- **状态**: ✅ 运行中

### Embedding服务
- **地址**: http://localhost:8010
- **状态**: ✅ 运行中

### Reranking服务
- **地址**: http://localhost:8012
- **状态**: ✅ 运行中

## 访问方式

### 1. 前端访问（推荐）
直接在浏览器中打开：
```
http://localhost:5173
```

前端会自动通过代理连接到后端API。

### 2. 后端API直接访问
```
http://localhost:8888/api/v1/...
```

### 3. API文档访问
```
http://localhost:8888/api/docs
```

## 新功能API端点

### 规则管理
- `POST /api/v1/rules` - 创建规则
- `GET /api/v1/rules` - 获取规则列表
- `GET /api/v1/rules/{rule_id}` - 获取单个规则
- `PUT /api/v1/rules/{rule_id}` - 更新规则
- `DELETE /api/v1/rules/{rule_id}` - 删除规则
- `POST /api/v1/rules/{rule_id}/toggle` - 切换规则状态
- `POST /api/v1/rules/import` - 批量导入规则
- `GET /api/v1/rules/export` - 批量导出规则
- `POST /api/v1/rules/{rule_id}/test` - 测试规则

### 法律应用服务
- `POST /api/v1/legal/entities` - 提取法律实体
- `POST /api/v1/legal/obligations` - 识别法律义务
- `POST /api/v1/legal/relations` - 识别实体关系
- `POST /api/v1/legal/assess` - 合规评估

### 知识图谱
- `POST /api/v1/knowledge-graph/build` - 构建知识图谱
- `GET /api/v1/knowledge-graph/query` - 查询知识图谱
- `GET /api/v1/knowledge-graph/entities/{entity_id}/relations` - 获取实体关系

### 规则生成
- `POST /api/v1/rule-generation/generate` - 生成规则草稿
- `POST /api/v1/rule-generation/convert` - 转换规则表达式
- `POST /api/v1/rule-generation/validate` - 验证表达式
- `POST /api/v1/rule-generation/test` - 测试规则

### 可信数据空间
- `POST /api/v1/trusted-space/policies/generate` - 生成策略文件
- `GET /api/v1/trusted-space/policies/export` - 导出策略文件
- `POST /api/v1/trusted-space/policies/validate` - 验证策略文件

## 前端配置

前端配置在 `frontend/src/config/config.ts`:
- **后端地址**: `http://localhost:8888` (默认)
- **LLM地址**: `http://localhost:8001`
- **Embedding地址**: `http://localhost:8010`
- **Reranking地址**: `http://localhost:8012`

## 启动服务

### 后端服务
```bash
cd /home/qwkj/drass/services/main-app
source venv/bin/activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8888 --reload
```

### 前端服务
```bash
cd /home/qwkj/drass/frontend
npm run dev
```

前端会自动在 `http://localhost:5173` 启动。

## 检查服务状态

```bash
# 检查后端
curl http://localhost:8888/health

# 检查前端
curl http://localhost:5173

# 检查LLM
curl http://localhost:8001/v1/models -H "Authorization: Bearer 123456"
```

## 注意事项

1. **认证**: 大部分API需要认证token，可通过 `/api/v1/auth/login` 获取
2. **CORS**: 后端已配置CORS，允许来自 `localhost:5173` 的请求
3. **代理**: 前端开发服务器已配置代理，API请求会自动转发到后端

