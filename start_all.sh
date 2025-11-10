#!/bin/bash
# ======================================================
# 律所数据合规分析助手系统 - 一键启动脚本
# ======================================================
# 启动后端和前端服务
# ======================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
PROJECT_ROOT="/home/qwkj/drass"
BACKEND_DIR="$PROJECT_ROOT/services/main-app"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
BACKEND_LOG="/tmp/backend.log"
FRONTEND_LOG="/tmp/frontend.log"
BACKEND_PORT=8888
FRONTEND_PORT=5173

echo ""
echo "=========================================="
echo "  律所数据合规分析助手系统"
echo "  一键启动脚本"
echo "=========================================="
echo ""

# 清理旧进程
echo -e "${BLUE}[1/5]${NC} 清理旧进程..."
pkill -f "uvicorn.*8888" 2>/dev/null || true
pkill -f "vite" 2>/dev/null || true
sleep 2

# 清理端口占用
if lsof -ti:$BACKEND_PORT > /dev/null 2>&1; then
    echo -e "${YELLOW}  清理后端端口 ${BACKEND_PORT}...${NC}"
    lsof -ti:$BACKEND_PORT | xargs kill -9 2>/dev/null || true
fi

if lsof -ti:$FRONTEND_PORT > /dev/null 2>&1; then
    echo -e "${YELLOW}  清理前端端口 ${FRONTEND_PORT}...${NC}"
    lsof -ti:$FRONTEND_PORT | xargs kill -9 2>/dev/null || true
fi

sleep 1
echo -e "${GREEN}  ✅ 清理完成${NC}"
echo ""

# 检查后端目录
if [ ! -d "$BACKEND_DIR" ]; then
    echo -e "${RED}❌ 后端目录不存在: $BACKEND_DIR${NC}"
    exit 1
fi

# 检查前端目录
if [ ! -d "$FRONTEND_DIR" ]; then
    echo -e "${RED}❌ 前端目录不存在: $FRONTEND_DIR${NC}"
    exit 1
fi

# 启动后端
echo -e "${BLUE}[2/5]${NC} 启动后端服务 (端口 ${BACKEND_PORT})..."
cd "$BACKEND_DIR"

# 检查虚拟环境
if [ ! -d "venv/bin/activate" ]; then
    if [ -f "../venv/bin/activate" ]; then
        VENV_PATH="../venv/bin/activate"
    elif [ -f "$PROJECT_ROOT/venv/bin/activate" ]; then
        VENV_PATH="$PROJECT_ROOT/venv/bin/activate"
    else
        echo -e "${YELLOW}⚠️  未找到虚拟环境，尝试直接使用python${NC}"
        VENV_PATH=""
    fi
else
    VENV_PATH="venv/bin/activate"
fi

# 激活虚拟环境并启动后端
if [ -n "$VENV_PATH" ]; then
    source "$VENV_PATH"
fi

nohup python -m uvicorn app.main:app --host 0.0.0.0 --port $BACKEND_PORT --reload > "$BACKEND_LOG" 2>&1 &
BACKEND_PID=$!
echo "   后端进程ID: $BACKEND_PID"
echo "   日志文件: $BACKEND_LOG"
sleep 5

# 启动前端
echo ""
echo -e "${BLUE}[3/5]${NC} 启动前端服务 (端口 ${FRONTEND_PORT})..."
cd "$FRONTEND_DIR"

# 检查node_modules
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}  安装前端依赖...${NC}"
    npm install
fi

nohup npm run dev > "$FRONTEND_LOG" 2>&1 &
FRONTEND_PID=$!
echo "   前端进程ID: $FRONTEND_PID"
echo "   日志文件: $FRONTEND_LOG"
sleep 5

# 检查服务状态
echo ""
echo -e "${BLUE}[4/5]${NC} 检查服务状态..."
echo ""

# 检查后端
echo -e "${BLUE}  检查后端服务...${NC}"
BACKEND_OK=false
for i in {1..10}; do
    if curl -s --max-time 3 http://localhost:${BACKEND_PORT}/health > /dev/null 2>&1; then
        echo -e "${GREEN}  ✅ 后端服务运行正常${NC}"
        echo "      地址: http://localhost:${BACKEND_PORT}"
        echo "      API文档: http://localhost:${BACKEND_PORT}/docs"
        BACKEND_OK=true
        break
    else
        echo -e "${YELLOW}  等待后端启动... ($i/10)${NC}"
        sleep 2
    fi
done

if [ "$BACKEND_OK" = false ]; then
    echo -e "${YELLOW}  ⚠️  后端服务启动中，请稍候...${NC}"
    echo "      查看日志: tail -f $BACKEND_LOG"
fi

# 检查前端
echo ""
echo -e "${BLUE}  检查前端服务...${NC}"
FRONTEND_OK=false
for i in {1..10}; do
    if curl -s --max-time 3 http://localhost:${FRONTEND_PORT} > /dev/null 2>&1; then
        echo -e "${GREEN}  ✅ 前端服务运行正常${NC}"
        echo "      地址: http://localhost:${FRONTEND_PORT}"
        FRONTEND_OK=true
        break
    else
        echo -e "${YELLOW}  等待前端启动... ($i/10)${NC}"
        sleep 2
    fi
done

if [ "$FRONTEND_OK" = false ]; then
    echo -e "${YELLOW}  ⚠️  前端服务启动中，请稍候...${NC}"
    echo "      查看日志: tail -f $FRONTEND_LOG"
fi

# 显示总结
echo ""
echo "=========================================="
echo -e "${GREEN}服务启动完成${NC}"
echo "=========================================="
echo ""
echo "🌐 访问地址:"
echo "   - 前端界面: http://localhost:${FRONTEND_PORT}"
echo "   - 后端API:  http://localhost:${BACKEND_PORT}"
echo "   - API文档:  http://localhost:${BACKEND_PORT}/docs"
echo ""
echo "📝 日志查看:"
echo "   - 后端日志: tail -f $BACKEND_LOG"
echo "   - 前端日志: tail -f $FRONTEND_LOG"
echo ""
echo "🛑 停止服务:"
echo "   ./stop_all.sh"
echo "   或手动执行:"
echo "   pkill -f 'uvicorn.*8888'"
echo "   pkill -f 'vite'"
echo ""
echo "=========================================="

