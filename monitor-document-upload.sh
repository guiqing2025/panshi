#!/bin/bash

# 监控文档上传和处理日志

LATEST_LOG=$(ls -t /home/qwkj/drass/logs/drass-api-*.log 2>/dev/null | head -1)

if [ -z "$LATEST_LOG" ]; then
    echo "❌ 未找到日志文件"
    exit 1
fi

echo "=========================================="
echo "监控文档上传和处理日志"
echo "日志文件: $LATEST_LOG"
echo "=========================================="
echo ""
echo "等待文档上传..."
echo "（按 Ctrl+C 停止监控）"
echo ""

# 监控关键词
tail -f "$LATEST_LOG" 2>/dev/null | grep --line-buffered -E "(POST.*upload|已上传|已添加到处理队列|Added document|Worker.*processing|处理完成|状态已更新|PROCESSING|COMPLETED|FAILED)" | while read line; do
    timestamp=$(echo "$line" | grep -oP '"\d{4}-\d{2}-\d{2}T[^"]+"' | head -1 | tr -d '"')
    if [[ "$line" == *"POST"*"upload"* ]]; then
        echo "📤 [上传] $line"
    elif [[ "$line" == *"已添加到处理队列"* ]] || [[ "$line" == *"Added document"* ]]; then
        echo "✅ [队列] $line"
    elif [[ "$line" == *"Worker"*"processing"* ]]; then
        echo "⚙️  [处理] $line"
    elif [[ "$line" == *"处理完成"* ]] || [[ "$line" == *"COMPLETED"* ]]; then
        echo "🎉 [完成] $line"
    elif [[ "$line" == *"FAILED"* ]] || [[ "$line" == *"失败"* ]]; then
        echo "❌ [失败] $line"
    elif [[ "$line" == *"状态已更新"* ]]; then
        echo "🔄 [状态] $line"
    else
        echo "ℹ️  [信息] $line"
    fi
done

