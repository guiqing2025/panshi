#!/bin/bash

# GitHub代码推送脚本
# 使用方法: ./push-to-github.sh [你的Personal Access Token]

set -e

echo "═══════════════════════════════════════════"
echo "  📤 GitHub代码推送脚本"
echo "═══════════════════════════════════════════"
echo ""

# 检查是否提供了token
if [ -z "$1" ]; then
    echo "❌ 错误: 请提供GitHub Personal Access Token"
    echo ""
    echo "使用方法:"
    echo "  ./push-to-github.sh <你的token>"
    echo ""
    echo "或者设置环境变量:"
    echo "  export GITHUB_TOKEN='你的token'"
    echo "  ./push-to-github.sh"
    echo ""
    echo "获取token:"
    echo "  访问: https://github.com/settings/tokens"
    echo "  点击 'Generate new token (classic)'"
    echo "  勾选 'repo' 权限"
    exit 1
fi

TOKEN="${1:-$GITHUB_TOKEN}"

if [ -z "$TOKEN" ]; then
    echo "❌ 错误: 未找到token"
    exit 1
fi

echo "✅ 开始推送代码到GitHub..."
echo ""

# 使用token推送
git push https://${TOKEN}@github.com/guiqing2025/panshi.git main

echo ""
echo "✅ 代码推送完成！"
echo ""
echo "查看仓库: https://github.com/guiqing2025/panshi"

