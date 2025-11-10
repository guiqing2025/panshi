# 使用外部LLM指南

## 快速开始

### 步骤1：获取API Key

#### OpenAI（推荐，质量最高）
1. 访问：https://platform.openai.com/api-keys
2. 登录或注册账号
3. 创建新的API Key（格式：`sk-...`）
4. 复制API Key

#### OpenRouter（推荐，可访问多个模型）
1. 访问：https://openrouter.ai/keys
2. 注册账号
3. 创建API Key（格式：`sk-or-...`）
4. 复制API Key

### 步骤2：配置LLM

#### 方法1：交互式配置（最简单）

```bash
./setup-external-llm.sh
```

按提示选择：
1. OpenAI官方API
2. OpenRouter
3. 继续使用本地vLLM

然后输入您的API Key和模型名称。

#### 方法2：快速配置（命令行）

**配置OpenAI：**
```bash
./quick-setup-llm.sh openai sk-your-api-key gpt-4
```

**配置OpenRouter：**
```bash
./quick-setup-llm.sh openrouter sk-or-your-api-key anthropic/claude-3-opus
```

#### 方法3：手动编辑.env文件

在项目根目录编辑 `.env` 文件：

```env
# OpenAI配置
LLM_PROVIDER=openai
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-your-openai-api-key
LLM_MODEL=gpt-4
LLM_MAX_TOKENS=20000
LLM_TEMPERATURE=0.8

# 或OpenRouter配置
LLM_PROVIDER=openrouter
LLM_API_KEY=sk-or-your-openrouter-key
LLM_MODEL=anthropic/claude-3-opus
LLM_MAX_TOKENS=20000
LLM_TEMPERATURE=0.8
```

### 步骤3：重启后端服务

配置完成后，重启后端服务使配置生效：

```bash
./stop-backend.sh
./start-backend-with-logs.sh
```

或者使用完整启动脚本：

```bash
./start-full-stack.sh
```

### 步骤4：验证配置

查看后端日志，应该看到：
- OpenAI: "OpenAI-compatible provider initialized"
- OpenRouter: "OpenRouter provider initialized"

## 推荐的模型选择

### 对于2万字输出需求

1. **GPT-4 / GPT-4 Turbo**（OpenAI）
   - 质量最高
   - 支持32k+ tokens
   - 可以轻松输出2万字
   - 价格：较高

2. **Claude 3 Opus**（通过OpenRouter）
   - 质量很高
   - 支持200k tokens
   - 擅长长文本生成
   - 价格：适中

3. **GPT-3.5 Turbo**（OpenAI）
   - 性价比高
   - 支持16k tokens
   - 可能无法达到2万字
   - 价格：较低

## 常见问题

### Q: 如何切换回本地vLLM？

A: 运行：
```bash
./quick-setup-llm.sh local
```

### Q: 支持哪些OpenRouter模型？

A: 支持OpenRouter上的所有模型，包括：
- `anthropic/claude-3-opus`
- `anthropic/claude-3-sonnet`
- `meta-llama/llama-3-70b-instruct`
- `openai/gpt-4`
- 等等

查看完整列表：https://openrouter.ai/models

### Q: 如何查看API使用情况？

A: 
- OpenAI: https://platform.openai.com/usage
- OpenRouter: https://openrouter.ai/activity

### Q: 配置后仍然使用本地vLLM？

A: 检查：
1. `.env` 文件是否正确配置
2. 环境变量是否生效
3. 后端服务是否重启
4. 查看后端日志确认

## 更多信息

- 详细配置文档：`EXTERNAL_LLM_CONFIG.md`
- 快速配置指南：`README_LLM_CONFIG.md`
