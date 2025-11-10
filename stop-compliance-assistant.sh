#!/bin/bash

# ======================================================
# 数据合规分析助手 - 停止脚本
# ======================================================
# 功能：停止后端和前端服务
# ======================================================

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_DIR="$PROJECT_ROOT/.pids"

# Ports
BACKEND_PORT=8000
FRONTEND_PORT=3000

# Function to print colored messages
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Function to check if port is in use
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 || netstat -an 2>/dev/null | grep -q ":$port.*LISTEN"; then
        return 0  # Port is in use
    else
        return 1  # Port is free
    fi
}

# Function to kill process on port
kill_port() {
    local port=$1
    local service=$2
    if check_port $port; then
        local pids=$(lsof -ti:$port 2>/dev/null || netstat -an 2>/dev/null | grep ":$port.*LISTEN" | awk '{print $NF}' | head -1)
        if [ ! -z "$pids" ]; then
            print_status "停止 $service (端口 $port, PID: $pids)"
            kill -9 $pids 2>/dev/null || true
            sleep 1
            return 0
        fi
    fi
    return 1
}

# Function to kill process by PID file
kill_by_pid_file() {
    local pid_file=$1
    local service=$2
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file" 2>/dev/null)
        if [ ! -z "$pid" ] && kill -0 $pid 2>/dev/null; then
            print_status "停止 $service (PID: $pid)"
            kill -9 $pid 2>/dev/null || true
            rm -f "$pid_file"
            return 0
        else
            rm -f "$pid_file"
        fi
    fi
    return 1
}

# Main execution
main() {
    echo -e "${BLUE}正在停止数据合规分析助手服务...${NC}"
    echo
    
    # Stop by PID files first
    kill_by_pid_file "$PID_DIR/backend.pid" "后端服务"
    kill_by_pid_file "$PID_DIR/frontend.pid" "前端服务"
    
    # Stop by port (fallback)
    kill_port $BACKEND_PORT "后端服务"
    kill_port $FRONTEND_PORT "前端服务"
    
    # Clean up PID files
    rm -f "$PID_DIR"/*.pid 2>/dev/null || true
    
    echo
    print_success "所有服务已停止"
    echo
    print_status "提示: 本地LLM服务（vLLM）仍在运行，如需停止请手动停止"
}

# Run main function
main

