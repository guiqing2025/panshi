#!/bin/bash

# GitHub代码推送脚本
# 使用方法: 
#   1. ./push-to-github.sh <你的token>
#   2. 或者设置环境变量: export GITHUB_TOKEN='你的token' && ./push-to-github.sh
#   3. 或者在 .github_token 文件中输入token，然后运行: ./push-to-github.sh

set -e

echo "═══════════════════════════════════════════"
echo "  📤 GitHub代码推送脚本"
echo "═══════════════════════════════════════════"
echo ""

# 尝试从多个来源获取token
TOKEN=""

# 1. 从命令行参数获取
if [ -n "$1" ]; then
    TOKEN="$1"
    echo "✅ 从命令行参数获取token"
# 2. 从环境变量获取
elif [ -n "$GITHUB_TOKEN" ]; then
    TOKEN="$GITHUB_TOKEN"
    echo "✅ 从环境变量获取token"
# 3. 从文件获取
elif [ -f ".github_token" ]; then
    # 读取文件，跳过注释和空行
    TOKEN=$(grep -v '^#' .github_token | grep -v '^$' | head -1 | tr -d '[:space:]')
    if [ -n "$TOKEN" ]; then
        echo "✅ 从 .github_token 文件获取token"
    fi
fi

# 检查token是否有效
if [ -z "$TOKEN" ]; then
    echo "❌ 错误: 未找到GitHub Personal Access Token"
    echo ""
    echo "请使用以下方式之一提供token:"
    echo ""
    echo "方式1: 命令行参数"
    echo "  ./push-to-github.sh <你的token>"
    echo ""
    echo "方式2: 环境变量"
    echo "  export GITHUB_TOKEN='你的token'"
    echo "  ./push-to-github.sh"
    echo ""
    echo "方式3: 配置文件"
    echo "  编辑 .github_token 文件，输入你的token"
    echo "  然后运行: ./push-to-github.sh"
    echo ""
    echo "获取token:"
    echo "  访问: https://github.com/settings/tokens"
    echo "  点击 'Generate new token (classic)'"
    echo "  勾选 'repo' 权限"
    echo "  生成并复制token"
    exit 1
fi

# 验证token格式（GitHub token通常以ghp_开头）
if [[ ! "$TOKEN" =~ ^ghp_ ]]; then
    echo "⚠️  警告: token格式可能不正确（GitHub token通常以 'ghp_' 开头）"
    read -p "是否继续? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo ""
echo "✅ 开始推送代码到GitHub..."
echo "   仓库: https://github.com/guiqing2025/panshi.git"
echo "   分支: main"
echo ""

# 使用token推送
if git push https://${TOKEN}@github.com/guiqing2025/panshi.git main; then
    echo ""
    echo "✅ 代码推送成功！"
    echo ""
    echo "查看仓库: https://github.com/guiqing2025/panshi"
    echo ""
    # 清理token显示（安全考虑）
    TOKEN=""
else
    echo ""
    echo "❌ 推送失败，请检查:"
    echo "   1. token是否正确"
    echo "   2. token是否有 'repo' 权限"
    echo "   3. 网络连接是否正常"
    echo "   4. 仓库是否存在且有写入权限"
    exit 1
fi

