# 磐石数据合规管理系统状态指南

## 🎯 系统当前状态

### ✅ 正常运行的服务
- **后端API服务**: 端口8888，完全正常
- **用户认证系统**: 登录、注册、token验证完全正常
- **文档管理功能**: 上传、下载、列表功能完全正常
- **ChromaDB向量存储**: 端口8005，正常运行
- **前端开发服务器**: 端口5173，正常运行

### ⚠️ 需要GPU配置的服务
- **VLLM主服务**: 端口8001，需要GPU配置优化
- **嵌入服务**: 端口8010，需要GPU配置优化

## 🚀 快速开始

### 1. 启动系统
```bash
# 启动后端服务
cd /home/qwkj/drass/services/main-app
source ../../venv/bin/activate
export LLM_PROVIDER=mock
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8888

# 启动前端服务（新终端）
cd /home/qwkj/drass/frontend
npm run dev
```

### 2. 访问系统
- **主界面**: http://localhost:5173
- **API文档**: http://localhost:8888/docs
- **健康检查**: http://localhost:8888/health

### 3. 测试用户
- **邮箱**: test@example.com
- **密码**: testpassword123

## 📋 功能使用指南

### 用户认证
1. 访问 http://localhost:5173
2. 点击登录按钮
3. 使用测试用户凭据登录
4. 系统会自动保存认证token

### 文档管理
1. 登录后访问"知识库"页面
2. 点击"上传文档"按钮
3. 选择支持的文档格式（PDF、DOC、DOCX、TXT、MD等）
4. 文档会自动处理和存储

### 数据合规分析
1. 访问"数据合规分析助手"页面
2. 输入合规相关问题
3. 系统会基于上传的文档提供专业分析

### 审计日志
1. 访问"审计日志"页面
2. 查看系统操作记录
3. 支持搜索、过滤和导出功能

## 🔧 技术架构

### 前端技术栈
- React 18 + TypeScript
- Material-UI组件库
- Vite构建工具
- Axios HTTP客户端

### 后端技术栈
- FastAPI框架
- Python 3.11
- SQLAlchemy ORM
- JWT认证
- ChromaDB向量存储

### 认证机制
- JWT Token认证
- 自动token刷新
- 前后端认证状态同步
- 受保护路由

## 🐛 已知问题

### VLLM服务问题
- **问题**: GPU设备类型推断失败
- **影响**: 无法使用本地AI模型
- **解决方案**: 需要配置GPU环境变量或使用CPU模式
- **临时方案**: 系统使用mock模式，核心功能正常

### 嵌入服务问题
- **问题**: 与VLLM相同的设备类型推断问题
- **影响**: 无法使用本地嵌入模型
- **解决方案**: 需要配置GPU环境变量
- **临时方案**: 系统使用备用嵌入服务

## 📊 系统测试

运行系统状态测试：
```bash
cd /home/qwkj/drass
python3 test_system_status.py
```

## 🔄 服务重启

### 重启后端服务
```bash
cd /home/qwkj/drass
pkill -f "uvicorn.*8888"
cd services/main-app
source ../../venv/bin/activate
export LLM_PROVIDER=mock
nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8888 --workers 1 --loop asyncio --log-level info > ../../logs/backend.log 2>&1 &
```

### 重启ChromaDB
```bash
cd /home/qwkj/drass
pkill -f "chroma"
nohup chroma run --host 0.0.0.0 --port 8005 --path ./data/chromadb > logs/chromadb.log 2>&1 &
```

## 📝 日志查看

- **后端日志**: `logs/backend.log`
- **ChromaDB日志**: `logs/chromadb.log`
- **VLLM日志**: `logs/vllm-*.log`

## 🆘 故障排除

### 认证问题
1. 检查localStorage中的`auth_token`
2. 清除浏览器缓存和localStorage
3. 重新登录

### 文档上传问题
1. 检查文件格式是否支持
2. 检查文件大小是否超限
3. 检查用户是否已登录

### API连接问题
1. 检查后端服务是否运行
2. 检查端口8888是否被占用
3. 查看后端日志文件

## 📞 技术支持

如遇到问题，请：
1. 查看相关日志文件
2. 运行系统状态测试
3. 检查服务运行状态
4. 参考本文档的故障排除部分
