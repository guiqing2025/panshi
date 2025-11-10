#!/bin/bash

# 实时检查文档处理状态

LATEST_LOG=$(ls -t /home/qwkj/drass/logs/drass-api-*.log 2>/dev/null | head -1)

echo "🔍 实时监控文档处理状态"
echo "日志文件: $LATEST_LOG"
echo ""
echo "按 Ctrl+C 停止监控"
echo ""

# 持续监控
while true; do
    # 检查处理完成的日志
    COMPLETED=$(tail -n 200 "$LATEST_LOG" 2>/dev/null | grep -E "(处理完成|COMPLETED|Worker.*处理成功|向量化完成)" | tail -1)
    PROCESSING=$(tail -n 200 "$LATEST_LOG" 2>/dev/null | grep -E "(Worker.*processing document|开始向量化)" | tail -1)
    ERROR=$(tail -n 200 "$LATEST_LOG" 2>/dev/null | grep -E "(FAILED|失败|Error)" | tail -1)
    
    if [ -n "$COMPLETED" ]; then
        echo "✅ $(date '+%H:%M:%S') - 文档处理完成！"
        echo "   $COMPLETED"
        break
    elif [ -n "$ERROR" ]; then
        echo "❌ $(date '+%H:%M:%S') - 处理失败"
        echo "   $ERROR"
        break
    elif [ -n "$PROCESSING" ]; then
        echo "⏳ $(date '+%H:%M:%S') - 正在处理中..."
    else
        echo "⏳ $(date '+%H:%M:%S') - 等待处理..."
    fi
    
    sleep 5
done

echo ""
echo "监控结束"

