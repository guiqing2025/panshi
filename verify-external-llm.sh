#!/bin/bash
# ======================================================
# 验证外部LLM配置
# ======================================================

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$SCRIPT_DIR/.env"

echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}验证外部LLM配置${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# 检查OpenRouter配置
echo -e "${BLUE}【检查OpenRouter配置】${NC}"
OPENROUTER_KEY=""
if [ -n "$OPENROUTER_API_KEY" ]; then
    OPENROUTER_KEY="$OPENROUTER_API_KEY"
    echo -e "${GREEN}✅ 环境变量 OPENROUTER_API_KEY 已设置${NC}"
elif [ -f "$ENV_FILE" ] && grep -q "^OPENROUTER_API_KEY" "$ENV_FILE"; then
    OPENROUTER_KEY=$(grep "^OPENROUTER_API_KEY" "$ENV_FILE" | cut -d'=' -f2 | tr -d '"' | tr -d "'" | xargs)
    echo -e "${GREEN}✅ .env 文件中的 OPENROUTER_API_KEY 已设置${NC}"
else
    echo -e "${RED}❌ OPENROUTER_API_KEY 未配置${NC}"
fi

if [ -n "$OPENROUTER_KEY" ] && [ "$OPENROUTER_KEY" != "None" ] && [ "$OPENROUTER_KEY" != "" ]; then
    echo "  API Key: ${OPENROUTER_KEY:0:10}...${OPENROUTER_KEY: -4}"
    
    # 验证API Key格式
    if [[ "$OPENROUTER_KEY" =~ ^sk-or- ]]; then
        echo -e "${GREEN}  ✅ API Key格式正确${NC}"
    else
        echo -e "${YELLOW}  ⚠️  API Key格式可能不正确（通常以'sk-or-'开头）${NC}"
    fi
else
    echo -e "${YELLOW}  💡 提示：运行 ./check-and-setup-external-llm.sh 进行配置${NC}"
fi

echo ""

# 检查OpenAI配置
echo -e "${BLUE}【检查OpenAI配置】${NC}"
LLM_API_KEY=""
LLM_BASE_URL=""
if [ -n "$LLM_API_KEY" ] && [[ "$LLM_API_KEY" != "123456" ]]; then
    LLM_API_KEY="$LLM_API_KEY"
    echo -e "${GREEN}✅ 环境变量 LLM_API_KEY 已设置（非默认值）${NC}"
elif [ -f "$ENV_FILE" ] && grep -q "^LLM_API_KEY" "$ENV_FILE"; then
    LLM_API_KEY=$(grep "^LLM_API_KEY" "$ENV_FILE" | cut -d'=' -f2 | tr -d '"' | tr -d "'" | xargs)
    if [[ "$LLM_API_KEY" != "123456" ]] && [[ "$LLM_API_KEY" != "" ]]; then
        echo -e "${GREEN}✅ .env 文件中的 LLM_API_KEY 已设置（非默认值）${NC}"
    else
        echo -e "${YELLOW}⚠️  LLM_API_KEY 是默认值（123456），可能未配置外部LLM${NC}"
        LLM_API_KEY=""
    fi
else
    echo -e "${YELLOW}⚠️  LLM_API_KEY 未配置或使用默认值${NC}"
fi

if [ -n "$LLM_API_KEY" ] && [[ "$LLM_API_KEY" =~ ^sk- ]]; then
    echo "  API Key: ${LLM_API_KEY:0:10}...${LLM_API_KEY: -4}"
    if [ -f "$ENV_FILE" ] && grep -q "^LLM_BASE_URL" "$ENV_FILE"; then
        LLM_BASE_URL=$(grep "^LLM_BASE_URL" "$ENV_FILE" | cut -d'=' -f2 | xargs)
        if [[ "$LLM_BASE_URL" != "http://localhost:8001/v1" ]]; then
            echo "  Base URL: $LLM_BASE_URL"
            echo -e "${GREEN}  ✅ 配置为外部LLM${NC}"
        else
            echo -e "${YELLOW}  ⚠️  Base URL指向本地vLLM${NC}"
        fi
    fi
fi

echo ""

# 总结
echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}配置状态总结${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

if [ -n "$OPENROUTER_KEY" ] && [ "$OPENROUTER_KEY" != "None" ] && [ "$OPENROUTER_KEY" != "" ]; then
    echo -e "${GREEN}✅ OpenRouter已配置，可以用于合并模式${NC}"
    EXTERNAL_LLM_CONFIGURED=true
elif [ -n "$LLM_API_KEY" ] && [[ "$LLM_API_KEY" =~ ^sk- ]] && [[ "$LLM_BASE_URL" != "http://localhost:8001/v1" ]]; then
    echo -e "${GREEN}✅ OpenAI已配置，可以用于合并模式${NC}"
    EXTERNAL_LLM_CONFIGURED=true
else
    echo -e "${RED}❌ 外部LLM未配置${NC}"
    echo ""
    echo "当前配置："
    if [ -f "$ENV_FILE" ]; then
        echo "  使用本地vLLM（LLM_BASE_URL=http://localhost:8001/v1）"
    fi
    echo ""
    echo -e "${YELLOW}要启用合并模式，需要配置外部LLM：${NC}"
    echo "  运行: ./check-and-setup-external-llm.sh"
    EXTERNAL_LLM_CONFIGURED=false
fi

echo ""

if [ "$EXTERNAL_LLM_CONFIGURED" = true ]; then
    echo -e "${GREEN}✅ 外部LLM已配置，可以启用合并模式${NC}"
    echo ""
    echo "下一步："
    echo "  1. 启用合并模式: ./enable-llm-combine.sh"
    echo "  2. 重启后端服务: ./stop-backend.sh && ./start-backend-with-logs.sh"
else
    echo -e "${YELLOW}⚠️  需要先配置外部LLM才能启用合并模式${NC}"
    echo ""
    echo "配置步骤："
    echo "  1. 运行配置脚本: ./check-and-setup-external-llm.sh"
    echo "  2. 按提示输入API Key"
    echo "  3. 重启后端服务"
    echo "  4. 启用合并模式: ./enable-llm-combine.sh"
fi

echo ""

