# 快速开始指南

## 数据合规分析助手 - 本地LLM使用指南

### ✅ 系统已成功集成本地LLM

---

## 快速验证

### 1. 检查服务状态
```bash
# 检查vLLM服务
ps aux | grep vllm

# 检查后端服务
ps aux | grep uvicorn

# 检查前端服务
ps aux | grep vite
```

### 2. 运行测试
```bash
cd /home/qwkj/drass
python3 test_llm_simple.py
```

如果看到 "✅ 所有测试通过！"，说明系统正常工作。

---

## 使用方式

### 方式1: 通过前端界面（推荐）

1. **打开浏览器**
   ```
   http://localhost:5173/chat
   ```

2. **登录系统**
   - 使用已注册的账号登录

3. **开始对话**
   - 在输入框输入问题
   - 点击发送或按Enter
   - 等待系统生成回答（可能需要15-30秒）

4. **使用知识库**
   - 默认启用知识库
   - 系统会基于知识库内容回答合规相关问题

### 方式2: 通过API调用

```bash
# 1. 登录获取token
TOKEN=$(curl -s -X POST http://localhost:8888/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=YOUR_EMAIL&password=YOUR_PASSWORD" | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# 2. 发送问题（不使用知识库）
curl -X POST http://localhost:8888/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "use_knowledge_base": false
  }'

# 3. 发送问题（使用知识库）
curl -X POST http://localhost:8888/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "messages": [{"role": "user", "content": "什么是电子保单业务规范？"}],
    "use_knowledge_base": true
  }'
```

---

## 常见问题

### Q1: 为什么响应这么慢？
**A**: DeepSeek-R1模型推理较慢是正常的，通常需要15-30秒。这是模型特性，不是系统问题。

### Q2: 如何加快响应速度？
**A**: 
- 简化问题
- 减少max_tokens参数
- 不使用知识库（如果不需要）

### Q3: 出现token超限错误怎么办？
**A**: 
- 系统已自动限制知识库内容为10000字符
- 如果仍超限，可以进一步减少知识库文件数量

### Q4: 如何查看日志？
**A**: 
```bash
# 后端日志
tail -f /home/qwkj/drass/logs/drass-api-*.log

# vLLM服务日志
# 查看运行vLLM的终端窗口
```

### Q5: 如何重启服务？
**A**: 
```bash
# 重启后端
cd /home/qwkj/drass/services/main-app
pkill -f "uvicorn.*8888"
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8888 --workers 1 --loop asyncio --log-level info

# 重启前端
cd /home/qwkj/drass/frontend
pkill -f "vite"
npm run dev
```

---

## 系统配置

### 当前配置
- **vLLM服务**: http://localhost:8001
- **后端服务**: http://localhost:8888
- **前端服务**: http://localhost:5173
- **模型**: DeepSeek-R1-0528-Qwen3-8B
- **知识库限制**: 10000字符
- **最大输出**: 1500 tokens

### 修改配置
配置文件位置: `services/main-app/app/core/config.py`

---

## 测试工具

### 1. 简化测试
```bash
python3 test_llm_simple.py
```

### 2. 完整测试
```bash
./test_llm_integration.sh
```

### 3. 连接检查
```bash
python3 check_vllm_connection.py
```

---

## 技术支持

如果遇到问题：
1. 查看日志文件
2. 运行测试脚本诊断
3. 检查服务是否运行
4. 查看 `LLM_INTEGRATION_SUCCESS.md` 获取详细信息

---

**最后更新**: 2025-11-08  
**状态**: ✅ 系统可用

