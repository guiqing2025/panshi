#!/bin/bash
# ======================================================
# 检查并配置外部LLM
# ======================================================

set -e

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$SCRIPT_DIR/.env"

echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}检查并配置外部LLM${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# 检查当前配置
echo -e "${BLUE}【步骤1：检查当前配置】${NC}"
echo ""

# 检查环境变量
OPENROUTER_KEY=""
LLM_PROVIDER=""
LLM_API_KEY=""

if [ -n "$OPENROUTER_API_KEY" ]; then
    OPENROUTER_KEY="$OPENROUTER_API_KEY"
    echo -e "${GREEN}✅ 检测到环境变量 OPENROUTER_API_KEY${NC}"
elif [ -f "$ENV_FILE" ] && grep -q "OPENROUTER_API_KEY" "$ENV_FILE"; then
    OPENROUTER_KEY=$(grep "OPENROUTER_API_KEY" "$ENV_FILE" | cut -d'=' -f2 | tr -d '"' | tr -d "'" | xargs)
    echo -e "${GREEN}✅ 检测到 .env 文件中的 OPENROUTER_API_KEY${NC}"
else
    echo -e "${YELLOW}⚠️  未检测到 OPENROUTER_API_KEY${NC}"
fi

if [ -n "$LLM_PROVIDER" ]; then
    echo -e "${GREEN}✅ LLM_PROVIDER: $LLM_PROVIDER${NC}"
elif [ -f "$ENV_FILE" ] && grep -q "LLM_PROVIDER" "$ENV_FILE"; then
    LLM_PROVIDER=$(grep "LLM_PROVIDER" "$ENV_FILE" | cut -d'=' -f2 | xargs)
    echo -e "${GREEN}✅ LLM_PROVIDER: $LLM_PROVIDER${NC}"
else
    echo -e "${YELLOW}⚠️  LLM_PROVIDER 未设置（默认使用本地vLLM）${NC}"
fi

echo ""

# 如果已有配置，询问是否要重新配置
if [ -n "$OPENROUTER_KEY" ] && [ "$OPENROUTER_KEY" != "None" ] && [ "$OPENROUTER_KEY" != "" ]; then
    echo -e "${GREEN}当前外部LLM配置状态：${NC}"
    echo "  OPENROUTER_API_KEY: ${OPENROUTER_KEY:0:10}...${OPENROUTER_KEY: -4}"
    echo ""
    read -p "是否要重新配置外部LLM？(y/n，默认n): " reconfigure
    if [ "$reconfigure" != "y" ] && [ "$reconfigure" != "Y" ]; then
        echo ""
        echo -e "${GREEN}✅ 外部LLM已配置，无需重新配置${NC}"
        echo ""
        echo "当前配置："
        echo "  OPENROUTER_API_KEY: 已设置"
        if [ -f "$ENV_FILE" ]; then
            echo "  配置文件: $ENV_FILE"
        fi
        echo ""
        echo "如需启用合并模式，请运行："
        echo "  ./enable-llm-combine.sh"
        exit 0
    fi
fi

# 配置外部LLM
echo ""
echo -e "${BLUE}【步骤2：配置外部LLM】${NC}"
echo ""
echo "请选择要使用的外部LLM提供商："
echo ""
echo "1. OpenRouter（推荐）"
echo "   - 可以访问多个模型：Claude 3, Llama 3, Mistral等"
echo "   - 统一接口，价格透明"
echo "   - 获取API Key: https://openrouter.ai/keys"
echo ""
echo "2. OpenAI官方API"
echo "   - 质量最高，支持GPT-4, GPT-3.5等"
echo "   - 获取API Key: https://platform.openai.com/api-keys"
echo ""
echo "3. 跳过（仅使用本地vLLM）"
echo ""
read -p "请输入选项 (1/2/3，默认1): " choice
choice=${choice:-1}

case $choice in
    1)
        echo ""
        echo -e "${BLUE}配置OpenRouter：${NC}"
        echo ""
        echo "获取API Key步骤："
        echo "1. 访问 https://openrouter.ai/keys"
        echo "2. 注册或登录账号"
        echo "3. 创建新的API Key"
        echo "4. 复制API Key（格式：sk-or-...）"
        echo ""
        read -p "请输入OpenRouter API Key: " api_key
        
        if [ -z "$api_key" ]; then
            echo -e "${RED}❌ API Key不能为空${NC}"
            exit 1
        fi
        
        # 验证API Key格式
        if [[ ! "$api_key" =~ ^sk-or- ]]; then
            echo -e "${YELLOW}⚠️  警告：API Key格式可能不正确（通常以'sk-or-'开头）${NC}"
            read -p "是否继续？(y/n): " continue_anyway
            if [ "$continue_anyway" != "y" ] && [ "$continue_anyway" != "Y" ]; then
                exit 1
            fi
        fi
        
        read -p "请输入模型名称（默认: anthropic/claude-3-opus，按Enter使用默认）: " model
        model=${model:-anthropic/claude-3-opus}
        
        # 更新或创建.env文件
        if [ ! -f "$ENV_FILE" ]; then
            touch "$ENV_FILE"
        fi
        
        # 更新OPENROUTER_API_KEY
        if grep -q "^OPENROUTER_API_KEY" "$ENV_FILE"; then
            sed -i "s|^OPENROUTER_API_KEY=.*|OPENROUTER_API_KEY=$api_key|" "$ENV_FILE"
        else
            echo "" >> "$ENV_FILE"
            echo "# OpenRouter配置" >> "$ENV_FILE"
            echo "OPENROUTER_API_KEY=$api_key" >> "$ENV_FILE"
        fi
        
        # 更新LLM_PROVIDER（如果需要）
        if ! grep -q "^LLM_PROVIDER" "$ENV_FILE"; then
            echo "LLM_PROVIDER=openai" >> "$ENV_FILE"
        fi
        
        echo ""
        echo -e "${GREEN}✅ OpenRouter配置已保存到 $ENV_FILE${NC}"
        echo ""
        echo "配置内容："
        echo "  OPENROUTER_API_KEY=$api_key"
        echo "  模型: $model"
        echo ""
        echo -e "${YELLOW}注意：合并模式会使用OpenRouter作为外部LLM${NC}"
        ;;
    2)
        echo ""
        echo -e "${BLUE}配置OpenAI官方API：${NC}"
        echo ""
        echo "获取API Key步骤："
        echo "1. 访问 https://platform.openai.com/api-keys"
        echo "2. 登录或注册账号"
        echo "3. 创建新的API Key"
        echo "4. 复制API Key（格式：sk-...）"
        echo ""
        read -p "请输入OpenAI API Key: " api_key
        
        if [ -z "$api_key" ]; then
            echo -e "${RED}❌ API Key不能为空${NC}"
            exit 1
        fi
        
        # 验证API Key格式
        if [[ ! "$api_key" =~ ^sk- ]]; then
            echo -e "${YELLOW}⚠️  警告：API Key格式可能不正确（通常以'sk-'开头）${NC}"
            read -p "是否继续？(y/n): " continue_anyway
            if [ "$continue_anyway" != "y" ] && [ "$continue_anyway" != "Y" ]; then
                exit 1
            fi
        fi
        
        read -p "请输入模型名称（默认: gpt-4，按Enter使用默认）: " model
        model=${model:-gpt-4}
        
        read -p "请输入BASE_URL（默认: https://api.openai.com/v1，按Enter使用默认）: " base_url
        base_url=${base_url:-https://api.openai.com/v1}
        
        # 更新或创建.env文件
        if [ ! -f "$ENV_FILE" ]; then
            touch "$ENV_FILE"
        fi
        
        # 更新配置
        if grep -q "^LLM_API_KEY" "$ENV_FILE"; then
            sed -i "s|^LLM_API_KEY=.*|LLM_API_KEY=$api_key|" "$ENV_FILE"
        else
            echo "" >> "$ENV_FILE"
            echo "# OpenAI配置" >> "$ENV_FILE"
            echo "LLM_API_KEY=$api_key" >> "$ENV_FILE"
        fi
        
        if grep -q "^LLM_BASE_URL" "$ENV_FILE"; then
            sed -i "s|^LLM_BASE_URL=.*|LLM_BASE_URL=$base_url|" "$ENV_FILE"
        else
            echo "LLM_BASE_URL=$base_url" >> "$ENV_FILE"
        fi
        
        if grep -q "^LLM_MODEL" "$ENV_FILE"; then
            sed -i "s|^LLM_MODEL=.*|LLM_MODEL=$model|" "$ENV_FILE"
        else
            echo "LLM_MODEL=$model" >> "$ENV_FILE"
        fi
        
        if ! grep -q "^LLM_PROVIDER" "$ENV_FILE"; then
            echo "LLM_PROVIDER=openai" >> "$ENV_FILE"
        fi
        
        echo ""
        echo -e "${GREEN}✅ OpenAI配置已保存到 $ENV_FILE${NC}"
        echo ""
        echo "配置内容："
        echo "  LLM_API_KEY=$api_key"
        echo "  LLM_BASE_URL=$base_url"
        echo "  LLM_MODEL=$model"
        ;;
    3)
        echo ""
        echo -e "${YELLOW}跳过外部LLM配置，继续使用本地vLLM${NC}"
        echo ""
        echo "注意：如果启用合并模式，需要至少配置一个外部LLM"
        exit 0
        ;;
    *)
        echo -e "${RED}❌ 无效选项${NC}"
        exit 1
        ;;
esac

# 验证配置
echo ""
echo -e "${BLUE}【步骤3：验证配置】${NC}"
echo ""

if [ -f "$ENV_FILE" ]; then
    echo "配置文件内容："
    echo "----------------------------------------"
    if [ "$choice" == "1" ]; then
        grep "OPENROUTER" "$ENV_FILE" | grep -v "^#" || echo "未找到OPENROUTER配置"
    else
        grep -E "LLM_API_KEY|LLM_BASE_URL|LLM_MODEL|LLM_PROVIDER" "$ENV_FILE" | grep -v "^#" || echo "未找到LLM配置"
    fi
    echo "----------------------------------------"
fi

echo ""
echo -e "${GREEN}✅ 配置完成！${NC}"
echo ""
echo -e "${YELLOW}下一步：${NC}"
echo "1. 重启后端服务使配置生效："
echo "   ./stop-backend.sh"
echo "   ./start-backend-with-logs.sh"
echo ""
echo "2. 启用合并模式（可选）："
echo "   ./enable-llm-combine.sh"
echo ""
echo "3. 验证配置是否生效："
echo "   查看后端日志，应该看到："
if [ "$choice" == "1" ]; then
    echo "   - 'OpenRouter provider initialized'"
else
    echo "   - 'OpenAI-compatible provider initialized'"
fi
echo ""

