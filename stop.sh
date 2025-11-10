#!/bin/bash

# ======================================================
# 停止脚本 - 停止前端和后端服务
# ======================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$SCRIPT_DIR"
LOG_DIR="$BASE_DIR/logs"
PID_DIR="$BASE_DIR/.pids"

BACKEND_PORT=${PORT:-8888}
FRONTEND_PORT=5173

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# 检查端口是否被占用
check_port() {
    local port=$1
    if lsof -i :$port >/dev/null 2>&1 || ss -tlnp 2>/dev/null | grep -q ":$port "; then
        return 0  # 端口被占用
    else
        return 1  # 端口空闲
    fi
}

# 停止服务
stop_services() {
    echo
    echo "正在停止服务..."
    echo
    
    local stopped=false
    
    # 停止后端
    if check_port $BACKEND_PORT; then
        print_info "停止后端服务 (端口 $BACKEND_PORT)..."
        local pids=$(lsof -ti:$BACKEND_PORT 2>/dev/null || ss -tlnp 2>/dev/null | grep ":$BACKEND_PORT " | grep -oP 'pid=\K[0-9]+' | head -1)
        if [ ! -z "$pids" ]; then
            kill $pids 2>/dev/null || true
            sleep 2
            if check_port $BACKEND_PORT; then
                kill -9 $pids 2>/dev/null || true
            fi
            stopped=true
        fi
    fi
    
    # 停止前端
    if check_port $FRONTEND_PORT; then
        print_info "停止前端服务 (端口 $FRONTEND_PORT)..."
        local pids=$(lsof -ti:$FRONTEND_PORT 2>/dev/null || ss -tlnp 2>/dev/null | grep ":$FRONTEND_PORT " | grep -oP 'pid=\K[0-9]+' | head -1)
        if [ ! -z "$pids" ]; then
            kill $pids 2>/dev/null || true
            sleep 2
            if check_port $FRONTEND_PORT; then
                kill -9 $pids 2>/dev/null || true
            fi
            stopped=true
        fi
    fi
    
    # 通过进程名停止
    print_info "清理相关进程..."
    pkill -f "uvicorn.*$BACKEND_PORT" 2>/dev/null || true
    pkill -f "vite.*$FRONTEND_PORT" 2>/dev/null || true
    pkill -f "node.*vite" 2>/dev/null || true
    
    # 清理PID文件
    rm -f "$PID_DIR/backend.pid" "$PID_DIR/frontend.pid" "$LOG_DIR/drass-api.pid"
    
    if [ "$stopped" = true ]; then
        print_success "服务已停止"
    else
        print_warning "未找到运行中的服务"
    fi
    
    echo
}

# 主函数
main() {
    stop_services
}

# 运行主函数
main "$@"

