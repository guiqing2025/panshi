#!/bin/bash
# 配置外部LLM的脚本示例

echo "============================================================"
echo "配置外部LLM服务"
echo "============================================================"
echo ""

# 选择LLM提供商
echo "请选择要使用的LLM提供商："
echo "1. OpenAI官方API (GPT-4, GPT-3.5)"
echo "2. OpenRouter (支持多个模型：Claude, Llama, Mistral等)"
echo "3. 自定义OpenAI兼容API"
echo ""
read -p "请输入选项 (1-3): " choice

case $choice in
    1)
        echo ""
        echo "配置OpenAI官方API："
        read -p "请输入OpenAI API Key: " api_key
        read -p "请输入模型名称 (默认: gpt-4): " model
        model=${model:-gpt-4}
        
        export LLM_PROVIDER=openai
        export LLM_BASE_URL=https://api.openai.com/v1
        export LLM_API_KEY=$api_key
        export LLM_MODEL=$model
        
        echo ""
        echo "✅ 配置完成！"
        echo "LLM_PROVIDER=openai"
        echo "LLM_BASE_URL=https://api.openai.com/v1"
        echo "LLM_API_KEY=$api_key"
        echo "LLM_MODEL=$model"
        ;;
    2)
        echo ""
        echo "配置OpenRouter："
        read -p "请输入OpenRouter API Key: " api_key
        read -p "请输入模型名称 (例如: anthropic/claude-3-opus, meta-llama/llama-3-70b-instruct): " model
        model=${model:-anthropic/claude-3-opus}
        
        export LLM_PROVIDER=openrouter
        export LLM_API_KEY=$api_key
        export LLM_MODEL=$model
        
        echo ""
        echo "✅ 配置完成！"
        echo "LLM_PROVIDER=openrouter"
        echo "LLM_API_KEY=$api_key"
        echo "LLM_MODEL=$model"
        ;;
    3)
        echo ""
        echo "配置自定义OpenAI兼容API："
        read -p "请输入API Base URL (例如: https://api.example.com/v1): " base_url
        read -p "请输入API Key: " api_key
        read -p "请输入模型名称: " model
        
        export LLM_PROVIDER=openai
        export LLM_BASE_URL=$base_url
        export LLM_API_KEY=$api_key
        export LLM_MODEL=$model
        
        echo ""
        echo "✅ 配置完成！"
        echo "LLM_PROVIDER=openai"
        echo "LLM_BASE_URL=$base_url"
        echo "LLM_API_KEY=$api_key"
        echo "LLM_MODEL=$model"
        ;;
    *)
        echo "无效选项"
        exit 1
        ;;
esac

echo ""
echo "============================================================"
echo "配置说明："
echo "============================================================"
echo ""
echo "1. 将以上环境变量添加到 .env 文件或启动脚本中"
echo "2. 重启后端服务使配置生效"
echo "3. 数据合规分析助手将使用配置的LLM来生成回答"
echo ""
echo "示例 .env 配置："
echo "LLM_PROVIDER=openai"
echo "LLM_BASE_URL=https://api.openai.com/v1"
echo "LLM_API_KEY=sk-your-api-key"
echo "LLM_MODEL=gpt-4"
echo "LLM_MAX_TOKENS=8192"
echo "LLM_TEMPERATURE=0.8"
echo ""

