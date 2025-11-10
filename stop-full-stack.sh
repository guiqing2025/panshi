#!/bin/bash

# ======================================================
# 停止全栈应用（前端 + 后端）
# ======================================================

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"
PID_DIR="$SCRIPT_DIR/.pids"
BACKEND_PORT=${PORT:-8888}
FRONTEND_PORT=5173

echo -e "${BLUE}停止全栈应用服务...${NC}"
echo

# 停止后端
echo -e "${CYAN}停止后端服务...${NC}"
if [ -f "$LOG_DIR/drass-api.pid" ]; then
    PID=$(cat "$LOG_DIR/drass-api.pid" 2>/dev/null)
    if [ ! -z "$PID" ] && ps -p $PID > /dev/null 2>&1; then
        echo -e "${YELLOW}停止后端进程 (PID: $PID)...${NC}"
        kill $PID 2>/dev/null || true
        sleep 2
        if ps -p $PID > /dev/null 2>&1; then
            kill -9 $PID 2>/dev/null || true
        fi
        echo -e "${GREEN}✓${NC} 后端服务已停止"
        rm -f "$LOG_DIR/drass-api.pid"
    fi
fi

if [ -f "$PID_DIR/backend.pid" ]; then
    PID=$(cat "$PID_DIR/backend.pid" 2>/dev/null)
    if [ ! -z "$PID" ] && ps -p $PID > /dev/null 2>&1; then
        kill $PID 2>/dev/null || true
        sleep 1
        kill -9 $PID 2>/dev/null || true
        rm -f "$PID_DIR/backend.pid"
    fi
fi

# 通过端口停止后端
if lsof -i :$BACKEND_PORT >/dev/null 2>&1; then
    PIDS=$(lsof -ti:$BACKEND_PORT 2>/dev/null)
    if [ ! -z "$PIDS" ]; then
        echo -e "${YELLOW}停止占用端口 $BACKEND_PORT 的进程...${NC}"
        kill $PIDS 2>/dev/null || true
        sleep 2
        if lsof -i :$BACKEND_PORT >/dev/null 2>&1; then
            kill -9 $PIDS 2>/dev/null || true
        fi
        echo -e "${GREEN}✓${NC} 端口 $BACKEND_PORT 已释放"
    fi
fi

echo

# 停止前端
echo -e "${CYAN}停止前端服务...${NC}"
if [ -f "$PID_DIR/frontend.pid" ]; then
    PID=$(cat "$PID_DIR/frontend.pid" 2>/dev/null)
    if [ ! -z "$PID" ] && ps -p $PID > /dev/null 2>&1; then
        echo -e "${YELLOW}停止前端进程 (PID: $PID)...${NC}"
        kill $PID 2>/dev/null || true
        sleep 2
        if ps -p $PID > /dev/null 2>&1; then
            kill -9 $PID 2>/dev/null || true
        fi
        echo -e "${GREEN}✓${NC} 前端服务已停止"
        rm -f "$PID_DIR/frontend.pid"
    fi
fi

# 通过端口停止前端
if lsof -i :$FRONTEND_PORT >/dev/null 2>&1; then
    PIDS=$(lsof -ti:$FRONTEND_PORT 2>/dev/null)
    if [ ! -z "$PIDS" ]; then
        echo -e "${YELLOW}停止占用端口 $FRONTEND_PORT 的进程...${NC}"
        kill $PIDS 2>/dev/null || true
        sleep 2
        if lsof -i :$FRONTEND_PORT >/dev/null 2>&1; then
            kill -9 $PIDS 2>/dev/null || true
        fi
        echo -e "${GREEN}✓${NC} 端口 $FRONTEND_PORT 已释放"
    fi
fi

# 清理vite进程
pkill -f "vite.*$FRONTEND_PORT" 2>/dev/null || true
pkill -f "node.*dev" 2>/dev/null || true

echo
echo -e "${GREEN}所有服务已停止${NC}"

