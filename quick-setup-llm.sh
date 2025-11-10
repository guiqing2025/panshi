#!/bin/bash
# 快速配置外部LLM（非交互式版本）

ENV_FILE="/home/qwkj/drass/.env"

# 备份现有配置
if [ -f "$ENV_FILE" ]; then
    cp "$ENV_FILE" "${ENV_FILE}.backup.$(date +%Y%m%d_%H%M%S)"
    echo "✅ 已备份现有配置"
fi

# 根据参数配置
case "$1" in
    openai)
        if [ -z "$2" ]; then
            echo "❌ 请提供OpenAI API Key"
            echo "用法: $0 openai <api_key> [model]"
            exit 1
        fi
        API_KEY="$2"
        MODEL="${3:-gpt-4}"
        
        {
            echo "# LLM Configuration - OpenAI"
            echo "LLM_PROVIDER=openai"
            echo "LLM_BASE_URL=https://api.openai.com/v1"
            echo "LLM_API_KEY=$API_KEY"
            echo "LLM_MODEL=$MODEL"
            echo "LLM_MAX_TOKENS=8192"
            echo "LLM_TEMPERATURE=0.8"
            echo "LLM_TIMEOUT=60"
        } > "$ENV_FILE"
        
        echo "✅ OpenAI配置完成！"
        echo "  模型: $MODEL"
        ;;
        
    openrouter)
        if [ -z "$2" ]; then
            echo "❌ 请提供OpenRouter API Key"
            echo "用法: $0 openrouter <api_key> [model]"
            exit 1
        fi
        API_KEY="$2"
        MODEL="${3:-anthropic/claude-3-opus}"
        
        {
            echo "# LLM Configuration - OpenRouter"
            echo "LLM_PROVIDER=openrouter"
            echo "LLM_API_KEY=$API_KEY"
            echo "LLM_MODEL=$MODEL"
            echo "LLM_MAX_TOKENS=8192"
            echo "LLM_TEMPERATURE=0.8"
            echo "LLM_TIMEOUT=60"
        } > "$ENV_FILE"
        
        echo "✅ OpenRouter配置完成！"
        echo "  模型: $MODEL"
        ;;
        
    local)
        {
            echo "# LLM Configuration - Local vLLM"
            echo "LLM_PROVIDER=openai"
            echo "LLM_BASE_URL=http://localhost:8001/v1"
            echo "LLM_API_KEY=123456"
            echo "LLM_MODEL=vllm"
            echo "LLM_MAX_TOKENS=8192"
            echo "LLM_TEMPERATURE=0.8"
            echo "LLM_TIMEOUT=60"
        } > "$ENV_FILE"
        
        echo "✅ 已配置为使用本地vLLM"
        ;;
        
    *)
        echo "用法:"
        echo "  $0 openai <api_key> [model]          # 配置OpenAI"
        echo "  $0 openrouter <api_key> [model]     # 配置OpenRouter"
        echo "  $0 local                            # 使用本地vLLM"
        echo ""
        echo "示例:"
        echo "  $0 openai sk-xxx gpt-4"
        echo "  $0 openrouter sk-or-xxx anthropic/claude-3-opus"
        echo "  $0 local"
        exit 1
        ;;
esac

echo ""
echo "配置文件: $ENV_FILE"
echo ""
echo "下一步：重启后端服务"
echo "  ./stop-backend.sh && ./start-backend-with-logs.sh"

