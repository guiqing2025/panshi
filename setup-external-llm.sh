#!/bin/bash
# 外部LLM配置脚本

echo "============================================================"
echo "🔧 外部LLM配置向导"
echo "============================================================"
echo ""

# 检查是否已有.env文件
ENV_FILE="/home/qwkj/drass/.env"
if [ -f "$ENV_FILE" ]; then
    echo "⚠️  检测到已存在 .env 文件"
    read -p "是否要覆盖现有配置？(y/n): " overwrite
    if [ "$overwrite" != "y" ]; then
        echo "已取消配置"
        exit 0
    fi
fi

echo "请选择要使用的LLM提供商："
echo ""
echo "1. OpenAI官方API (GPT-4, GPT-3.5等)"
echo "   - 质量最高，需要OpenAI账号和API Key"
echo ""
echo "2. OpenRouter (推荐)"
echo "   - 可以访问多个模型：Claude 3, Llama 3, Mistral等"
echo "   - 统一接口，价格透明"
echo ""
echo "3. 继续使用本地vLLM"
echo "   - 当前配置，无需额外费用"
echo ""
read -p "请输入选项 (1-3): " choice

case $choice in
    1)
        echo ""
        echo "配置OpenAI官方API："
        echo ""
        read -p "请输入OpenAI API Key (sk-开头): " api_key
        if [ -z "$api_key" ]; then
            echo "❌ API Key不能为空"
            exit 1
        fi
        
        echo ""
        echo "请选择模型："
        echo "1. GPT-4 (推荐，质量最高)"
        echo "2. GPT-4 Turbo (更快，质量高)"
        echo "3. GPT-3.5 Turbo (性价比高)"
        echo "4. 自定义模型名称"
        read -p "请输入选项 (1-4): " model_choice
        
        case $model_choice in
            1) model="gpt-4" ;;
            2) model="gpt-4-turbo-preview" ;;
            3) model="gpt-3.5-turbo" ;;
            4)
                read -p "请输入模型名称: " model
                ;;
            *)
                echo "使用默认模型: gpt-4"
                model="gpt-4"
                ;;
        esac
        
        # 写入.env文件
        {
            echo "# LLM Configuration - OpenAI"
            echo "LLM_PROVIDER=openai"
            echo "LLM_BASE_URL=https://api.openai.com/v1"
            echo "LLM_API_KEY=$api_key"
            echo "LLM_MODEL=$model"
            echo "LLM_MAX_TOKENS=8192"
            echo "LLM_TEMPERATURE=0.8"
            echo "LLM_TIMEOUT=60"
        } > "$ENV_FILE"
        
        echo ""
        echo "✅ OpenAI配置完成！"
        echo ""
        echo "配置信息："
        echo "  提供商: OpenAI"
        echo "  Base URL: https://api.openai.com/v1"
        echo "  模型: $model"
        echo "  API Key: ${api_key:0:10}... (已隐藏)"
        ;;
        
    2)
        echo ""
        echo "配置OpenRouter："
        echo ""
        read -p "请输入OpenRouter API Key (sk-or-开头): " api_key
        if [ -z "$api_key" ]; then
            echo "❌ API Key不能为空"
            exit 1
        fi
        
        echo ""
        echo "请选择模型（推荐）："
        echo "1. Claude 3 Opus (质量最高，适合长文本)"
        echo "2. Claude 3 Sonnet (平衡质量和速度)"
        echo "3. Llama 3 70B (开源，性价比高)"
        echo "4. GPT-4 (通过OpenRouter)"
        echo "5. 自定义模型名称"
        read -p "请输入选项 (1-5): " model_choice
        
        case $model_choice in
            1) model="anthropic/claude-3-opus" ;;
            2) model="anthropic/claude-3-sonnet" ;;
            3) model="meta-llama/llama-3-70b-instruct" ;;
            4) model="openai/gpt-4" ;;
            5)
                read -p "请输入模型名称 (例如: anthropic/claude-3-opus): " model
                ;;
            *)
                echo "使用默认模型: anthropic/claude-3-opus"
                model="anthropic/claude-3-opus"
                ;;
        esac
        
        # 写入.env文件
        {
            echo "# LLM Configuration - OpenRouter"
            echo "LLM_PROVIDER=openrouter"
            echo "LLM_API_KEY=$api_key"
            echo "LLM_MODEL=$model"
            echo "LLM_MAX_TOKENS=8192"
            echo "LLM_TEMPERATURE=0.8"
            echo "LLM_TIMEOUT=60"
        } > "$ENV_FILE"
        
        echo ""
        echo "✅ OpenRouter配置完成！"
        echo ""
        echo "配置信息："
        echo "  提供商: OpenRouter"
        echo "  模型: $model"
        echo "  API Key: ${api_key:0:10}... (已隐藏)"
        echo ""
        echo "💡 提示：查看所有可用模型: https://openrouter.ai/models"
        ;;
        
    3)
        echo ""
        echo "保持使用本地vLLM配置"
        echo ""
        # 写入.env文件（本地vLLM配置）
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
        echo "❌ 无效选项"
        exit 1
        ;;
esac

echo ""
echo "============================================================"
echo "📋 配置完成！"
echo "============================================================"
echo ""
echo "配置文件已保存到: $ENV_FILE"
echo ""
echo "下一步："
echo "1. 检查配置是否正确"
echo "2. 重启后端服务使配置生效"
echo ""
echo "重启后端服务："
echo "  ./stop-backend.sh"
echo "  ./start-backend-with-logs.sh"
echo ""
echo "或者使用完整启动脚本："
echo "  ./start-full-stack.sh"
echo ""

