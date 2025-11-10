#!/bin/bash
# ======================================================
# 配置使用Cursor可能使用的模型（通过OpenRouter或直接API）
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
echo "配置Cursor模型（通过OpenRouter或直接API）"
echo "============================================================"
echo ""

# Cursor可能使用的模型列表
echo "Cursor可能使用的模型："
echo "1. Claude 3.5 Sonnet (Anthropic) - 推荐用于长文本分析"
echo "2. GPT-4 Turbo (OpenAI) - 推荐用于复杂分析"
echo "3. GPT-4o (OpenAI) - 最新模型"
echo "4. Claude 3 Opus (Anthropic) - 高质量分析"
echo "5. 其他模型（通过OpenRouter）"
echo ""

read -p "请选择配置方式 [1=OpenRouter(推荐) 2=直接API]: " config_type

if [ "$config_type" = "1" ]; then
    print_info "配置OpenRouter方式..."
    
    if [ ! -f "$ENV_FILE" ]; then
        touch "$ENV_FILE"
    fi
    
    # 检查是否已有OpenRouter配置
    if grep -q "OPENROUTER_API_KEY" "$ENV_FILE"; then
        print_warning "检测到已有OpenRouter配置"
        read -p "是否要更新？[y/N]: " update
        if [ "$update" != "y" ] && [ "$update" != "Y" ]; then
            echo "取消配置"
            exit 0
        fi
    fi
    
    read -p "请输入OpenRouter API Key: " api_key
    if [ -z "$api_key" ]; then
        print_warning "API Key为空，跳过配置"
        exit 1
    fi
    
    echo ""
    echo "请选择模型："
    echo "1. anthropic/claude-3.5-sonnet (推荐)"
    echo "2. openai/gpt-4-turbo"
    echo "3. openai/gpt-4o"
    echo "4. anthropic/claude-3-opus"
    echo "5. 自定义模型ID"
    read -p "请选择 [1-5]: " model_choice
    
    case $model_choice in
        1)
            model="anthropic/claude-3.5-sonnet"
            ;;
        2)
            model="openai/gpt-4-turbo"
            ;;
        3)
            model="openai/gpt-4o"
            ;;
        4)
            model="anthropic/claude-3-opus"
            ;;
        5)
            read -p "请输入模型ID: " model
            ;;
        *)
            model="anthropic/claude-3.5-sonnet"
            print_info "使用默认模型: $model"
            ;;
    esac
    
    # 更新.env文件
    if grep -q "OPENROUTER_API_KEY" "$ENV_FILE"; then
        sed -i "s|OPENROUTER_API_KEY=.*|OPENROUTER_API_KEY=$api_key|" "$ENV_FILE"
    else
        echo "" >> "$ENV_FILE"
        echo "# OpenRouter Configuration (Cursor Model)" >> "$ENV_FILE"
        echo "OPENROUTER_API_KEY=$api_key" >> "$ENV_FILE"
    fi
    
    if grep -q "OPENROUTER_MODEL" "$ENV_FILE"; then
        sed -i "s|OPENROUTER_MODEL=.*|OPENROUTER_MODEL=$model|" "$ENV_FILE"
    else
        echo "OPENROUTER_MODEL=$model" >> "$ENV_FILE"
    fi
    
    # 配置使用OpenRouter作为主要provider
    if grep -q "LLM_PROVIDER" "$ENV_FILE"; then
        sed -i "s|LLM_PROVIDER=.*|LLM_PROVIDER=openrouter|" "$ENV_FILE"
    else
        echo "LLM_PROVIDER=openrouter" >> "$ENV_FILE"
    fi
    
    print_success "OpenRouter配置完成！"
    print_info "模型: $model"
    print_info "请重启后端服务以使配置生效"
    
elif [ "$config_type" = "2" ]; then
    print_info "配置直接API方式..."
    
    echo ""
    echo "请选择API提供商："
    echo "1. OpenAI (GPT-4)"
    echo "2. Anthropic (Claude)"
    read -p "请选择 [1-2]: " api_provider
    
    if [ "$api_provider" = "1" ]; then
        read -p "请输入OpenAI API Key: " api_key
        if [ -z "$api_key" ]; then
            print_warning "API Key为空，跳过配置"
            exit 1
        fi
        
        echo ""
        echo "请选择模型："
        echo "1. gpt-4-turbo-preview (推荐)"
        echo "2. gpt-4o"
        echo "3. gpt-4"
        read -p "请选择 [1-3]: " model_choice
        
        case $model_choice in
            1)
                model="gpt-4-turbo-preview"
                ;;
            2)
                model="gpt-4o"
                ;;
            3)
                model="gpt-4"
                ;;
            *)
                model="gpt-4-turbo-preview"
                ;;
        esac
        
        # 更新.env文件
        if grep -q "LLM_API_KEY" "$ENV_FILE"; then
            sed -i "s|LLM_API_KEY=.*|LLM_API_KEY=$api_key|" "$ENV_FILE"
        else
            echo "" >> "$ENV_FILE"
            echo "# OpenAI Configuration (Cursor Model)" >> "$ENV_FILE"
            echo "LLM_API_KEY=$api_key" >> "$ENV_FILE"
        fi
        
        if grep -q "LLM_BASE_URL" "$ENV_FILE"; then
            sed -i "s|LLM_BASE_URL=.*|LLM_BASE_URL=https://api.openai.com/v1|" "$ENV_FILE"
        else
            echo "LLM_BASE_URL=https://api.openai.com/v1" >> "$ENV_FILE"
        fi
        
        if grep -q "LLM_MODEL" "$ENV_FILE"; then
            sed -i "s|LLM_MODEL=.*|LLM_MODEL=$model|" "$ENV_FILE"
        else
            echo "LLM_MODEL=$model" >> "$ENV_FILE"
        fi
        
        if grep -q "LLM_PROVIDER" "$ENV_FILE"; then
            sed -i "s|LLM_PROVIDER=.*|LLM_PROVIDER=openai|" "$ENV_FILE"
        else
            echo "LLM_PROVIDER=openai" >> "$ENV_FILE"
        fi
        
        print_success "OpenAI配置完成！"
        print_info "模型: $model"
        
    elif [ "$api_provider" = "2" ]; then
        read -p "请输入Anthropic API Key: " api_key
        if [ -z "$api_key" ]; then
            print_warning "API Key为空，跳过配置"
            exit 1
        fi
        
        echo ""
        echo "请选择模型："
        echo "1. claude-3-5-sonnet-20241022 (推荐)"
        echo "2. claude-3-opus-20240229"
        echo "3. claude-3-sonnet-20240229"
        read -p "请选择 [1-3]: " model_choice
        
        case $model_choice in
            1)
                model="claude-3-5-sonnet-20241022"
                ;;
            2)
                model="claude-3-opus-20240229"
                ;;
            3)
                model="claude-3-sonnet-20240229"
                ;;
            *)
                model="claude-3-5-sonnet-20241022"
                ;;
        esac
        
        print_warning "注意：Anthropic API需要通过OpenRouter使用"
        print_info "建议使用方式1（OpenRouter）来配置Claude模型"
        
        # 可以通过OpenRouter使用Anthropic
        if [ ! -f "$ENV_FILE" ]; then
            touch "$ENV_FILE"
        fi
        
        read -p "请输入OpenRouter API Key（用于访问Claude）: " openrouter_key
        if [ -z "$openrouter_key" ]; then
            print_warning "跳过配置"
            exit 1
        fi
        
        if grep -q "OPENROUTER_API_KEY" "$ENV_FILE"; then
            sed -i "s|OPENROUTER_API_KEY=.*|OPENROUTER_API_KEY=$openrouter_key|" "$ENV_FILE"
        else
            echo "" >> "$ENV_FILE"
            echo "# OpenRouter Configuration (Claude via OpenRouter)" >> "$ENV_FILE"
            echo "OPENROUTER_API_KEY=$openrouter_key" >> "$ENV_FILE"
        fi
        
        if grep -q "OPENROUTER_MODEL" "$ENV_FILE"; then
            sed -i "s|OPENROUTER_MODEL=.*|OPENROUTER_MODEL=anthropic/$model|" "$ENV_FILE"
        else
            echo "OPENROUTER_MODEL=anthropic/$model" >> "$ENV_FILE"
        fi
        
        if grep -q "LLM_PROVIDER" "$ENV_FILE"; then
            sed -i "s|LLM_PROVIDER=.*|LLM_PROVIDER=openrouter|" "$ENV_FILE"
        else
            echo "LLM_PROVIDER=openrouter" >> "$ENV_FILE"
        fi
        
        print_success "Claude配置完成（通过OpenRouter）！"
        print_info "模型: anthropic/$model"
    fi
    
    print_info "请重启后端服务以使配置生效"
else
    print_warning "无效的选择"
    exit 1
fi

echo ""
echo "============================================================"
echo "配置完成！"
echo "============================================================"
echo ""
echo "下一步："
echo "1. 重启后端服务"
echo "2. 测试数据合规分析助手"
echo ""
