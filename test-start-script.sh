#!/bin/bash
# 测试启动脚本的关键功能

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$SCRIPT_DIR/.env"
LOG_DIR="$SCRIPT_DIR/logs"

echo "============================================================"
echo "测试启动脚本的关键功能"
echo "============================================================"
echo ""

# 测试1: 检查.env文件
echo "【测试1】检查.env文件"
if [ -f "$ENV_FILE" ]; then
    echo "✅ .env文件存在"
    
    # 检查OpenRouter配置
    if grep -q "^OPENROUTER_API_KEY" "$ENV_FILE"; then
        KEY=$(grep "^OPENROUTER_API_KEY" "$ENV_FILE" | cut -d'=' -f2 | tr -d '"' | tr -d "'" | xargs)
        if [ -n "$KEY" ] && [ "$KEY" != "None" ] && [ "$KEY" != "" ]; then
            echo "✅ OPENROUTER_API_KEY已配置: ${KEY:0:10}...${KEY: -4}"
        else
            echo "❌ OPENROUTER_API_KEY未正确配置"
        fi
    else
        echo "❌ OPENROUTER_API_KEY未找到"
    fi
    
    # 检查合并模式配置
    if grep -q "^LLM_COMBINE_ENABLED" "$ENV_FILE"; then
        VALUE=$(grep "^LLM_COMBINE_ENABLED" "$ENV_FILE" | cut -d'=' -f2 | xargs)
        if [ "$VALUE" = "true" ]; then
            echo "✅ LLM_COMBINE_ENABLED=true"
        else
            echo "⚠️  LLM_COMBINE_ENABLED=$VALUE（应该是true）"
        fi
    else
        echo "❌ LLM_COMBINE_ENABLED未配置"
    fi
else
    echo "❌ .env文件不存在"
fi

echo ""

# 测试2: 检查目录结构
echo "【测试2】检查目录结构"
BACKEND_DIR="$SCRIPT_DIR/services/main-app"
FRONTEND_DIR="$SCRIPT_DIR/frontend"
VENV_DIR="$SCRIPT_DIR/venv"

if [ -d "$BACKEND_DIR" ]; then
    echo "✅ 后端目录存在: $BACKEND_DIR"
    if [ -f "$BACKEND_DIR/app/main.py" ]; then
        echo "✅ main.py存在"
    else
        echo "❌ app/main.py不存在"
    fi
else
    echo "❌ 后端目录不存在"
fi

if [ -d "$FRONTEND_DIR" ]; then
    echo "✅ 前端目录存在: $FRONTEND_DIR"
    if [ -f "$FRONTEND_DIR/package.json" ]; then
        echo "✅ package.json存在"
    else
        echo "❌ package.json不存在"
    fi
else
    echo "❌ 前端目录不存在"
fi

if [ -d "$VENV_DIR" ]; then
    echo "✅ 虚拟环境目录存在"
    if [ -f "$VENV_DIR/bin/activate" ]; then
        echo "✅ 虚拟环境可激活"
    else
        echo "⚠️  虚拟环境可能未正确设置"
    fi
else
    echo "⚠️  虚拟环境目录不存在（将使用系统Python）"
fi

echo ""

# 测试3: 检查端口
echo "【测试3】检查端口占用"
if command -v lsof > /dev/null; then
    if lsof -Pi :8888 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "⚠️  端口8888已被占用"
    else
        echo "✅ 端口8888空闲"
    fi
    
    if lsof -Pi :5173 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "⚠️  端口5173已被占用"
    else
        echo "✅ 端口5173空闲"
    fi
else
    echo "⚠️  lsof命令不可用，无法检查端口"
fi

echo ""

# 测试4: 检查必要的命令
echo "【测试4】检查必要的命令"
for cmd in python curl npm; do
    if command -v $cmd > /dev/null; then
        echo "✅ $cmd 已安装: $(which $cmd)"
    else
        echo "❌ $cmd 未安装"
    fi
done

echo ""

# 测试5: 检查脚本权限
echo "【测试5】检查脚本权限"
if [ -x "start-full-stack-with-llm-combine.sh" ]; then
    echo "✅ 脚本有执行权限"
else
    echo "❌ 脚本没有执行权限，运行: chmod +x start-full-stack-with-llm-combine.sh"
fi

echo ""

# 总结
echo "============================================================"
echo "测试完成"
echo "============================================================"
echo ""
echo "如果所有测试都通过，可以运行："
echo "  ./start-full-stack-with-llm-combine.sh"
echo ""

