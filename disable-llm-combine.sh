#!/bin/bash
# ======================================================
# 禁用LLM合并模式，恢复单模式
# ======================================================

set -e

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

ENV_FILE=".env"

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

echo "============================================================"
echo "禁用LLM合并模式，恢复单模式"
echo "============================================================"
echo ""

# 检查.env文件
if [ ! -f "$ENV_FILE" ]; then
    print_warning ".env文件不存在，创建新文件"
    touch "$ENV_FILE"
fi

# 禁用LLM合并模式
if grep -q "^LLM_COMBINE_ENABLED" "$ENV_FILE" 2>/dev/null; then
    CURRENT_VALUE=$(grep "^LLM_COMBINE_ENABLED" "$ENV_FILE" | cut -d'=' -f2 | xargs)
    if [ "$CURRENT_VALUE" != "false" ]; then
        print_info "禁用LLM合并模式..."
        sed -i 's/^LLM_COMBINE_ENABLED=.*/LLM_COMBINE_ENABLED=false/' "$ENV_FILE"
        print_success "已禁用LLM合并模式"
    else
        print_success "LLM合并模式已经是禁用状态"
    fi
else
    print_info "添加LLM合并模式配置（禁用）..."
    echo "" >> "$ENV_FILE"
    echo "# LLM合并模式配置（已禁用，使用单模式）" >> "$ENV_FILE"
    echo "LLM_COMBINE_ENABLED=false" >> "$ENV_FILE"
    print_success "已添加配置并禁用合并模式"
fi

echo ""
echo "============================================================"
echo "配置完成！"
echo "============================================================"
echo ""
echo "当前配置："
grep "^LLM_COMBINE_ENABLED" "$ENV_FILE" 2>/dev/null || echo "LLM_COMBINE_ENABLED=false (默认)"
echo ""
echo "下一步："
echo "1. 重启后端服务使配置生效"
echo "2. 数据合规分析助手将使用单模式LLM（仅使用本地LLM或配置的主要LLM）"
echo ""
