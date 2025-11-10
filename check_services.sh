#!/bin/bash
# 检查服务状态的脚本

echo "=========================================="
echo "服务状态检查"
echo "=========================================="
echo ""

# 检查后端
echo "后端服务 (8888):"
if curl -s --max-time 3 http://localhost:8888/health > /dev/null 2>&1; then
    echo "  ✅ 运行正常"
    echo "  地址: http://localhost:8888"
    echo "  API文档: http://localhost:8888/api/docs"
    curl -s --max-time 3 http://localhost:8888/ | python3 -m json.tool 2>/dev/null | head -3
else
    echo "  ⚠️  未响应（可能还在启动中）"
    echo "  查看日志: tail -f /tmp/backend.log"
fi

echo ""

# 检查前端
echo "前端服务 (5173):"
if curl -s --max-time 3 http://localhost:5173 > /dev/null 2>&1; then
    echo "  ✅ 运行正常"
    echo "  地址: http://localhost:5173"
else
    echo "  ⚠️  未响应"
    echo "  查看日志: tail -f /tmp/frontend.log"
fi

echo ""

# 检查进程
echo "运行中的进程:"
ps aux | grep -E "(uvicorn.*8888|vite)" | grep -v grep | awk '{print "  PID:", $2, "|", $11, $12, $13, $14}' | head -3

echo ""
echo "=========================================="

