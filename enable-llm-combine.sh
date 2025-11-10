#!/bin/bash
# ======================================================
# 启用LLM合并模式
# ======================================================

set -e

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}启用LLM合并模式${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# 检查是否已设置
if [ -n "$LLM_COMBINE_ENABLED" ]; then
    echo -e "${YELLOW}当前LLM_COMBINE_ENABLED: $LLM_COMBINE_ENABLED${NC}"
else
    echo -e "${YELLOW}LLM_COMBINE_ENABLED未设置（默认: false）${NC}"
fi

echo ""
echo "请选择启用方式："
echo "1. 临时启用（仅当前终端会话有效）"
echo "2. 在.env文件中配置（永久生效）"
echo "3. 在启动脚本中配置（推荐）"
echo ""
read -p "请输入选项 (1/2/3): " choice

case $choice in
    1)
        echo ""
        echo -e "${GREEN}设置环境变量（仅当前终端会话有效）...${NC}"
        export LLM_COMBINE_ENABLED=true
        export LLM_COMBINE_STRATEGY=summarize
        export LLM_COMBINE_PROVIDERS='["openai_compatible", "openrouter"]'
        echo ""
        echo -e "${GREEN}✅ 已设置环境变量：${NC}"
        echo "  LLM_COMBINE_ENABLED=true"
        echo "  LLM_COMBINE_STRATEGY=summarize"
        echo "  LLM_COMBINE_PROVIDERS=[\"openai_compatible\", \"openrouter\"]"
        echo ""
        echo -e "${YELLOW}⚠️  注意：这些设置仅在当前终端会话有效${NC}"
        echo -e "${YELLOW}   如需永久生效，请选择选项2或3${NC}"
        ;;
    2)
        echo ""
        echo -e "${GREEN}在.env文件中配置...${NC}"
        
        # 查找.env文件
        ENV_FILE=""
        if [ -f ".env" ]; then
            ENV_FILE=".env"
        elif [ -f "services/main-app/.env" ]; then
            ENV_FILE="services/main-app/.env"
        else
            echo "未找到.env文件，创建新的.env文件..."
            ENV_FILE=".env"
            touch "$ENV_FILE"
        fi
        
        # 检查是否已存在配置
        if grep -q "LLM_COMBINE_ENABLED" "$ENV_FILE" 2>/dev/null; then
            echo "更新现有配置..."
            sed -i 's/^LLM_COMBINE_ENABLED=.*/LLM_COMBINE_ENABLED=true/' "$ENV_FILE"
            sed -i 's/^LLM_COMBINE_STRATEGY=.*/LLM_COMBINE_STRATEGY=summarize/' "$ENV_FILE" 2>/dev/null || echo "LLM_COMBINE_STRATEGY=summarize" >> "$ENV_FILE"
        else
            echo "添加新配置..."
            echo "" >> "$ENV_FILE"
            echo "# LLM合并模式配置" >> "$ENV_FILE"
            echo "LLM_COMBINE_ENABLED=true" >> "$ENV_FILE"
            echo "LLM_COMBINE_STRATEGY=summarize" >> "$ENV_FILE"
            echo "LLM_COMBINE_PROVIDERS=[\"openai_compatible\", \"openrouter\"]" >> "$ENV_FILE"
        fi
        
        echo ""
        echo -e "${GREEN}✅ 已更新 $ENV_FILE${NC}"
        echo ""
        echo -e "${YELLOW}⚠️  请重启后端服务使配置生效${NC}"
        ;;
    3)
        echo ""
        echo -e "${GREEN}在启动脚本中配置...${NC}"
        
        SCRIPT_FILE="start-backend-with-logs.sh"
        if [ ! -f "$SCRIPT_FILE" ]; then
            echo -e "${YELLOW}未找到 $SCRIPT_FILE，请手动配置${NC}"
            exit 1
        fi
        
        # 检查是否已存在配置
        if grep -q "LLM_COMBINE_ENABLED" "$SCRIPT_FILE"; then
            echo "更新现有配置..."
            sed -i 's/export LLM_COMBINE_ENABLED=.*/export LLM_COMBINE_ENABLED=true/' "$SCRIPT_FILE"
        else
            echo "添加新配置..."
            # 在脚本开头添加配置（在set -e之后）
            sed -i '/^set -e$/a\\n# LLM合并模式配置\nexport LLM_COMBINE_ENABLED=true\nexport LLM_COMBINE_STRATEGY=summarize\nexport LLM_COMBINE_PROVIDERS='"'"'["openai_compatible", "openrouter"]'"'"'' "$SCRIPT_FILE"
        fi
        
        echo ""
        echo -e "${GREEN}✅ 已更新 $SCRIPT_FILE${NC}"
        echo ""
        echo -e "${YELLOW}⚠️  下次启动后端服务时将自动启用合并模式${NC}"
        ;;
    *)
        echo -e "${YELLOW}无效选项${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}配置说明${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""
echo "LLM_COMBINE_ENABLED: 是否启用合并模式"
echo "  - true: 启用（并行调用本地LLM和外部LLM）"
echo "  - false: 禁用（仅使用单个LLM）"
echo ""
echo "LLM_COMBINE_STRATEGY: 合并策略"
echo "  - summarize: 使用LLM智能合并（推荐）"
echo "  - concat: 简单拼接"
echo "  - segment: 分段合并"
echo ""
echo "LLM_COMBINE_PROVIDERS: 要合并的providers"
echo "  - 默认: [\"openai_compatible\", \"openrouter\"]"
echo "  - 确保这些providers已正确配置"
echo ""
echo -e "${YELLOW}注意事项：${NC}"
echo "1. 确保外部LLM（如OpenRouter）已配置API KEY"
echo "2. 合并模式会增加响应时间和token使用量"
echo "3. 重启后端服务后配置才会生效"
echo ""

