#!/bin/bash
# 恢复到昨天（2025-11-07）或最近git提交的脚本

set -e

echo "============================================================"
echo "恢复到最近git提交状态"
echo "============================================================"
echo ""
echo "⚠️  警告：此操作会丢失所有未提交的更改！"
echo ""
echo "当前未提交的更改："
git status --short | head -20
echo ""
read -p "确认要继续吗？(yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "❌ 操作已取消"
    exit 1
fi

echo ""
echo "正在恢复..."

# 1. 恢复所有已跟踪的文件到最近提交
git reset --hard HEAD

# 2. 删除未跟踪的文件（可选，谨慎使用）
# git clean -fd

echo ""
echo "✅ 恢复完成！"
echo ""
echo "注意：simple_document_analysis_service.py 是新文件，"
echo "      如果需要，可以从备份恢复："
echo "      .backup/simple_document_analysis_service.py.20251108_101342"
