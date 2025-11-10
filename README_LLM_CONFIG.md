# 外部LLM配置快速指南

## 当前状态

当前系统配置为使用本地vLLM。

## 快速配置

### 方式1：使用OpenAI

```bash
./quick-setup-llm.sh openai <your-api-key> [model]
```

示例：
```bash
./quick-setup-llm.sh openai sk-xxx gpt-4
```

### 方式2：使用OpenRouter

```bash
./quick-setup-llm.sh openrouter <your-api-key> [model]
```

示例：
```bash
./quick-setup-llm.sh openrouter sk-or-xxx anthropic/claude-3-opus
```

### 方式3：交互式配置

```bash
./setup-external-llm.sh
```

## 获取API Key

- **OpenAI**: https://platform.openai.com/api-keys
- **OpenRouter**: https://openrouter.ai/keys

## 配置完成后

重启后端服务：
```bash
./stop-backend.sh
./start-backend-with-logs.sh
```

## 验证配置

查看后端日志，应该看到：
- "OpenAI-compatible provider initialized" (OpenAI)
- 或 "OpenRouter provider initialized" (OpenRouter)

