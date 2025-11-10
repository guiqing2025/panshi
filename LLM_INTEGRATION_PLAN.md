# 数据合规分析助手 - 本地LLM集成方案

## 目标
确保数据合规分析助手能够通过LLM服务调用本地DeepSeek R1 0528模型来回答用户问题。

## 当前架构

### 1. 服务组件
- **vLLM服务**: 运行在 `localhost:8001`
  - 模型: DeepSeek-R1-0528-Qwen3-8B
  - API Key: 123456
  - 最大上下文: 12288 tokens

- **后端服务**: 运行在 `localhost:8888`
  - FastAPI应用
  - 使用 `unified_llm_service` 管理LLM调用
  - 使用 `LocalMLXProvider` 连接vLLM

### 2. 调用流程
```
前端 (ChatInterface) 
  -> POST /api/v1/chat
    -> chat_service.process_chat()
      -> unified_llm_service.generate()
        -> LocalMLXProvider.generate()
          -> vLLM API (http://localhost:8001/v1/chat/completions)
```

## 已完成的配置

### ✅ 1. vLLM服务配置
- 服务地址: `http://localhost:8001/v1`
- 模型名称: `vllm`
- API Key: `123456`
- 超时设置: 10分钟（600秒）

### ✅ 2. 后端LLM服务配置
- `LLM_BASE_URL`: `http://localhost:8001/v1`
- `LLM_MODEL`: `vllm`
- `LLM_API_KEY`: `123456`
- Provider优先级: `local_mlx` 为最高优先级

### ✅ 3. Token限制优化
- 知识库内容限制: 10000字符
- 最大输出tokens: 1500
- 系统提示词已精简

## 需要确保的事项

### 1. 后端服务初始化
确保 `unified_llm_service` 在应用启动时正确初始化：
- 位置: `app/main.py` 的 `lifespan` 函数
- 已在后台任务中初始化

### 2. 两种调用模式

#### 模式A: 不使用知识库
```python
# chat_service.py line 150-203
if not use_knowledge_base:
    # 直接调用LLM，不包含知识库内容
    response = await unified_llm_service.generate(
        messages=formatted_messages,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens
    )
```

#### 模式B: 使用知识库
```python
# chat_service.py line 205-320
if use_knowledge_base:
    # 读取知识库内容（限制10000字符）
    knowledge_content = knowledge_reader_service.read_knowledge_base_documents(
        user_id=user_id,
        base_id=knowledge_base_id or "default",
        max_chars=10000
    )
    # 构建包含知识库的系统提示词
    # 调用LLM生成回答
    response = await unified_llm_service.generate(...)
```

## 测试方案

### 测试1: 检查vLLM服务
```bash
curl -H "Authorization: Bearer 123456" http://localhost:8001/v1/models
```

### 测试2: 直接测试vLLM API
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 123456" \
  -d '{
    "model": "vllm",
    "messages": [{"role": "user", "content": "你好"}],
    "max_tokens": 100
  }'
```

### 测试3: 测试后端健康检查
```bash
curl http://localhost:8888/health
```

### 测试4: 测试后端聊天API（不使用知识库）
```bash
# 1. 登录获取token
TOKEN=$(curl -s -X POST http://localhost:8888/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=test123" | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# 2. 发送聊天请求（不使用知识库）
curl -X POST http://localhost:8888/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "use_knowledge_base": false
  }'
```

### 测试5: 测试后端聊天API（使用知识库）
```bash
curl -X POST http://localhost:8888/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "use_knowledge_base": true
  }'
```

## 故障排查

### 问题1: Token超限错误
**症状**: `This model's maximum context length is 12288 tokens`
**解决**: 
- 已限制知识库内容为10000字符
- 已限制max_tokens为1500
- 如果仍超限，进一步减少到5000字符

### 问题2: 连接失败
**症状**: `Cannot connect to vLLM server`
**解决**:
1. 检查vLLM服务是否运行: `ps aux | grep vllm`
2. 检查端口: `lsof -i :8001`
3. 检查防火墙设置

### 问题3: LLM服务未初始化
**症状**: `LLM service not initialized`
**解决**:
1. 检查后端日志
2. 确保 `unified_llm_service.initialize()` 被调用
3. 检查 `LocalMLXProvider` 初始化是否成功

### 问题4: 响应超时
**症状**: 请求长时间无响应
**解决**:
- DeepSeek-R1推理较慢是正常的
- 已设置10分钟超时
- 可以简化问题或减少max_tokens

## 优化建议

### 1. 添加重试机制
- 已实现：`unified_llm_service` 有3次重试
- 已实现：自动fallback到其他provider（如果有）

### 2. 添加缓存
- 已实现：`unified_llm_service` 支持缓存
- 可以启用Redis缓存提高性能

### 3. 监控和日志
- 已添加详细日志
- 建议添加性能监控

### 4. 知识库优化
- 当前：读取前N个文件（按大小排序）
- 未来：可以实现基于问题的文档检索

## 验证清单

- [x] vLLM服务运行正常
- [x] 后端服务运行正常
- [x] LLM服务配置正确
- [x] Token限制已优化
- [x] 错误处理已完善
- [x] 日志记录已添加
- [ ] 测试不使用知识库的调用
- [ ] 测试使用知识库的调用
- [ ] 验证前端可以正常交互

## 下一步

1. 重启后端服务以应用所有修改
2. 运行测试脚本验证连接
3. 在前端测试聊天功能
4. 监控日志确保正常工作

