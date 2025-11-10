# 外部LLM配置指南

## 概述

数据合规分析助手支持使用外部LLM来生成更丰富、更专业的回答内容。系统支持多种LLM提供商，包括OpenAI、OpenRouter等。

## 支持的LLM提供商

### 1. OpenAI官方API

支持所有OpenAI模型，包括：
- GPT-4 / GPT-4 Turbo
- GPT-3.5 Turbo
- 其他OpenAI模型

**配置示例：**
```bash
export LLM_PROVIDER=openai
export LLM_BASE_URL=https://api.openai.com/v1
export LLM_API_KEY=sk-your-openai-api-key
export LLM_MODEL=gpt-4
```

### 2. OpenRouter（推荐）

OpenRouter提供统一的接口访问多个LLM模型，包括：
- Anthropic Claude 3 (Opus, Sonnet, Haiku)
- Meta Llama 3
- Mistral AI
- Google Gemini
- 等等

**配置示例：**
```bash
export LLM_PROVIDER=openrouter
export LLM_API_KEY=sk-or-your-openrouter-key
export LLM_MODEL=anthropic/claude-3-opus
```

**获取OpenRouter API Key：**
1. 访问 https://openrouter.ai
2. 注册账号
3. 在Dashboard中创建API Key

### 3. 自定义OpenAI兼容API

任何提供OpenAI兼容接口的服务都可以使用。

**配置示例：**
```bash
export LLM_PROVIDER=openai
export LLM_BASE_URL=https://api.example.com/v1
export LLM_API_KEY=your-api-key
export LLM_MODEL=your-model-name
```

## 配置方法

### 方法1：环境变量（推荐）

在启动后端服务前设置环境变量：

```bash
# 设置环境变量
export LLM_PROVIDER=openai
export LLM_BASE_URL=https://api.openai.com/v1
export LLM_API_KEY=sk-your-api-key
export LLM_MODEL=gpt-4
export LLM_MAX_TOKENS=8192
export LLM_TEMPERATURE=0.8

# 启动后端
./start-backend-with-logs.sh
```

### 方法2：.env文件

在项目根目录创建或修改 `.env` 文件：

```env
# LLM配置
LLM_PROVIDER=openai
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-your-api-key
LLM_MODEL=gpt-4
LLM_MAX_TOKENS=8192
LLM_TEMPERATURE=0.8
LLM_TIMEOUT=60
```

### 方法3：使用配置脚本

运行配置脚本进行交互式配置：

```bash
./configure-external-llm.sh
```

## 推荐的模型选择

### 对于"丰富文字内容"的需求

1. **GPT-4 / GPT-4 Turbo**（OpenAI）
   - 质量最高，适合生成详细、专业的内容
   - 价格：较高
   - 适用场景：需要高质量、详细回答的场景

2. **Claude 3 Opus**（通过OpenRouter）
   - 质量很高，擅长长文本生成
   - 价格：适中
   - 适用场景：需要生成长文本、详细分析的场景

3. **GPT-3.5 Turbo**（OpenAI）
   - 性价比高，速度快
   - 价格：较低
   - 适用场景：一般场景，对质量要求不是特别高的场景

4. **Llama 3 70B**（通过OpenRouter）
   - 开源模型，质量好
   - 价格：较低
   - 适用场景：需要开源模型或成本敏感的场景

## 配置参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `LLM_PROVIDER` | LLM提供商 | `openai` |
| `LLM_BASE_URL` | API基础URL | `http://localhost:8001/v1` |
| `LLM_API_KEY` | API密钥 | `123456` |
| `LLM_MODEL` | 模型名称 | `vllm` |
| `LLM_MAX_TOKENS` | 最大生成token数 | `8192` |
| `LLM_TEMPERATURE` | 温度参数（0-1） | `0.7` |
| `LLM_TIMEOUT` | 请求超时时间（秒） | `60` |

## 注意事项

### 1. API Key安全

- ✅ 使用环境变量或 `.env` 文件存储API Key
- ✅ `.env` 文件已加入 `.gitignore`，不会被提交到代码仓库
- ❌ 不要将API Key硬编码到代码中
- ❌ 不要将API Key提交到代码仓库

### 2. 成本控制

- 设置合理的 `max_tokens` 限制
- 监控API使用量和成本
- 根据需求选择合适的模型（不需要总是用最贵的模型）

### 3. 性能优化

- 使用缓存减少重复调用（系统已实现）
- 根据需求选择合适的模型
- 调整 `temperature` 参数平衡创造性和准确性

### 4. 错误处理

系统已实现自动重试和降级机制：
- 如果外部LLM不可用，会尝试使用本地vLLM
- 如果所有LLM都不可用，会返回友好的错误消息

## 测试配置

配置完成后，可以通过以下方式测试：

1. **查看后端日志**
   ```bash
   ./start-backend-with-logs.sh
   ```
   查看日志中是否有 "OpenAI-compatible provider initialized" 或类似消息

2. **测试LLM调用**
   在前端使用数据合规分析助手提问，查看回答质量

3. **检查API使用**
   在OpenAI或OpenRouter的Dashboard中查看API使用情况

## 常见问题

### Q: 如何切换回本地vLLM？

A: 设置环境变量：
```bash
export LLM_PROVIDER=openai
export LLM_BASE_URL=http://localhost:8001/v1
export LLM_API_KEY=123456
export LLM_MODEL=vllm
```

### Q: 支持哪些OpenRouter模型？

A: 支持OpenRouter上的所有模型，包括：
- `anthropic/claude-3-opus`
- `anthropic/claude-3-sonnet`
- `meta-llama/llama-3-70b-instruct`
- `mistralai/mistral-large`
- 等等

查看完整列表：https://openrouter.ai/models

### Q: 如何同时使用多个LLM？

A: 系统支持自动降级（fallback）机制。如果主LLM失败，会自动尝试其他可用的LLM。

## 更多信息

- OpenAI API文档：https://platform.openai.com/docs
- OpenRouter文档：https://openrouter.ai/docs
- 项目配置：查看 `services/main-app/app/core/config.py`
