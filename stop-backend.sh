#!/bin/bash

# ======================================================
# 停止后端服务
# ======================================================

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"
PID_FILE="$LOG_DIR/drass-api.pid"
PORT=${PORT:-8888}

echo -e "${BLUE}停止后端服务...${NC}"

# 从PID文件停止
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE" 2>/dev/null)
    if [ ! -z "$PID" ] && ps -p $PID > /dev/null 2>&1; then
        echo -e "${YELLOW}停止进程 (PID: $PID)...${NC}"
        kill $PID 2>/dev/null || true
        sleep 2
        if ps -p $PID > /dev/null 2>&1; then
            echo -e "${YELLOW}强制停止进程...${NC}"
            kill -9 $PID 2>/dev/null || true
        fi
        echo -e "${GREEN}✓${NC} 服务已停止"
        rm -f "$PID_FILE"
    else
        echo -e "${YELLOW}PID文件存在但进程未运行${NC}"
        rm -f "$PID_FILE"
    fi
fi

# 通过端口停止
if lsof -i :$PORT >/dev/null 2>&1; then
    PIDS=$(lsof -ti:$PORT 2>/dev/null)
    if [ ! -z "$PIDS" ]; then
        echo -e "${YELLOW}停止占用端口 $PORT 的进程...${NC}"
        kill $PIDS 2>/dev/null || true
        sleep 2
        if lsof -i :$PORT >/dev/null 2>&1; then
            kill -9 $PIDS 2>/dev/null || true
        fi
        echo -e "${GREEN}✓${NC} 端口 $PORT 已释放"
    fi
else
    echo -e "${BLUE}端口 $PORT 未被占用${NC}"
fi

echo -e "${GREEN}完成${NC}"

