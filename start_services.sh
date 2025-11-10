#!/bin/bash
# 启动后端和前端服务的脚本

echo "=========================================="
echo "启动律所数据合规分析助手系统"
echo "=========================================="
echo ""

# 检查并清理旧进程
echo "1. 清理旧进程..."
pkill -f "uvicorn.*8888" 2>/dev/null
pkill -f "vite" 2>/dev/null
sleep 2

# 清理端口占用
lsof -ti:8888 | xargs kill -9 2>/dev/null
lsof -ti:5173 | xargs kill -9 2>/dev/null
sleep 1

echo "✅ 清理完成"
echo ""

# 启动后端
echo "2. 启动后端服务 (端口 8888)..."
cd /home/qwkj/drass/services/main-app
source venv/bin/activate
nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8888 --reload > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "   后端进程ID: $BACKEND_PID"
echo "   日志文件: /tmp/backend.log"
sleep 3

# 启动前端
echo ""
echo "3. 启动前端服务 (端口 5173)..."
cd /home/qwkj/drass/frontend
nohup npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   前端进程ID: $FRONTEND_PID"
echo "   日志文件: /tmp/frontend.log"
sleep 5

# 检查服务状态
echo ""
echo "4. 检查服务状态..."
echo ""

# 检查后端
sleep 5
if curl -s --max-time 3 http://localhost:8888/health > /dev/null 2>&1; then
    echo "   ✅ 后端服务运行正常"
    echo "      地址: http://localhost:8888"
    echo "      API文档: http://localhost:8888/api/docs"
else
    echo "   ⚠️  后端服务启动中，请稍候..."
    echo "      查看日志: tail -f /tmp/backend.log"
fi

# 检查前端
sleep 3
if curl -s --max-time 3 http://localhost:5173 > /dev/null 2>&1; then
    echo ""
    echo "   ✅ 前端服务运行正常"
    echo "      地址: http://localhost:5173"
else
    echo ""
    echo "   ⚠️  前端服务启动中，请稍候..."
    echo "      查看日志: tail -f /tmp/frontend.log"
fi

echo ""
echo "=========================================="
echo "服务启动完成"
echo "=========================================="
echo ""
echo "访问地址:"
echo "  - 前端: http://localhost:5173"
echo "  - 后端: http://localhost:8888"
echo "  - API文档: http://localhost:8888/api/docs"
echo ""
echo "查看日志:"
echo "  - 后端: tail -f /tmp/backend.log"
echo "  - 前端: tail -f /tmp/frontend.log"
echo ""
echo "停止服务:"
echo "  pkill -f 'uvicorn.*8888'"
echo "  pkill -f 'vite'"

