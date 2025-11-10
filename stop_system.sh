#!/bin/bash
# ======================================================
# 律所数据合规分析助手系统 - 一键停止脚本
# ======================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

BACKEND_PORT=8888
FRONTEND_PORT=5173

echo ""
echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}  停止律所数据合规分析助手系统${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

# 停止后端
echo -e "${BLUE}[1/2]${NC} 停止后端服务..."
if pgrep -f "uvicorn.*8888" > /dev/null; then
    pkill -9 -f "uvicorn.*8888" 2>/dev/null
    echo -e "${GREEN}  ✅ 后端服务已停止${NC}"
else
    echo -e "${YELLOW}  ⚠️  后端服务未运行${NC}"
fi

# 清理后端端口
if lsof -ti:$BACKEND_PORT > /dev/null 2>&1; then
    lsof -ti:$BACKEND_PORT | xargs kill -9 2>/dev/null || true
    echo -e "${GREEN}  ✅ 后端端口已释放${NC}"
fi

sleep 1

# 停止前端
echo ""
echo -e "${BLUE}[2/2]${NC} 停止前端服务..."
if pgrep -f "vite" > /dev/null; then
    pkill -9 -f "vite" 2>/dev/null
    echo -e "${GREEN}  ✅ 前端服务已停止${NC}"
else
    echo -e "${YELLOW}  ⚠️  前端服务未运行${NC}"
fi

# 清理前端端口
if lsof -ti:$FRONTEND_PORT > /dev/null 2>&1; then
    lsof -ti:$FRONTEND_PORT | xargs kill -9 2>/dev/null || true
    echo -e "${GREEN}  ✅ 前端端口已释放${NC}"
fi

sleep 1

echo ""
echo -e "${CYAN}========================================${NC}"
echo -e "${GREEN}所有服务已停止${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

