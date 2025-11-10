#!/bin/bash

# ======================================================
# 一键启动脚本 - 前端 + 后端 + 自动打开浏览器
# ======================================================

# set -e  # 不立即退出，允许错误处理

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m'

# 配置
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$SCRIPT_DIR"
BACKEND_DIR="$BASE_DIR/services/main-app"
FRONTEND_DIR="$BASE_DIR/frontend"
LOG_DIR="$BASE_DIR/logs"
PID_DIR="$BASE_DIR/.pids"
VENV_DIR="$BASE_DIR/venv"

BACKEND_PORT=${PORT:-8888}
FRONTEND_PORT=5173

mkdir -p "$LOG_DIR" "$PID_DIR"

print_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_section() {
    echo
    echo -e "${MAGENTA}========================================${NC}"
    echo -e "${MAGENTA}  $1${NC}"
    echo -e "${MAGENTA}========================================${NC}"
}

# 检查端口
check_port() {
    local port=$1
    lsof -i :$port >/dev/null 2>&1 || ss -tlnp 2>/dev/null | grep -q ":$port " && return 0 || return 1
}

# 停止现有服务
stop_existing_services() {
    print_section "清理现有服务"
    
    for port in $BACKEND_PORT $FRONTEND_PORT; do
        if check_port $port; then
            print_warning "停止占用端口 $port 的服务..."
            local pids=$(lsof -ti:$port 2>/dev/null || ss -tlnp 2>/dev/null | grep ":$port " | grep -oP 'pid=\K[0-9]+' | head -1)
            [ ! -z "$pids" ] && kill -9 $pids 2>/dev/null || true
            sleep 1
        fi
    done
    
    pkill -f "uvicorn.*$BACKEND_PORT" 2>/dev/null || true
    pkill -f "vite.*$FRONTEND_PORT" 2>/dev/null || true
    pkill -f "node.*vite" 2>/dev/null || true
    rm -f "$PID_DIR"/*.pid "$LOG_DIR"/drass-api.pid
    
    print_success "清理完成"
}

# 设置环境
setup_environment() {
    print_section "设置环境"
    
    unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy ALL_PROXY all_proxy
    
    export LLM_PROVIDER="${LLM_PROVIDER:-openai}"
    export LLM_BASE_URL="${LLM_BASE_URL:-http://localhost:8001/v1}"
    export LLM_API_KEY="${LLM_API_KEY:-123456}"
    export LLM_MODEL="${LLM_MODEL:-vllm}"
    
    export EMBEDDING_API_BASE="${EMBEDDING_API_BASE:-http://localhost:8010/v1}"
    export EMBEDDING_API_KEY="${EMBEDDING_API_KEY:-123456}"
    export EMBEDDING_PROVIDER="${EMBEDDING_PROVIDER:-openai}"
    export EMBEDDING_MODEL="${EMBEDDING_MODEL:-embedding}"
    
    export RERANKING_API_BASE="${RERANKING_API_BASE:-http://localhost:8012/v1}"
    export RERANKING_API_KEY="${RERANKING_API_KEY:-123456}"
    export RERANKING_PROVIDER="${RERANKING_PROVIDER:-openai}"
    export RERANKING_ENABLED="${RERANKING_ENABLED:-true}"
    
    export PORT="$BACKEND_PORT"
    export HOST="${HOST:-0.0.0.0}"
    export LOG_LEVEL=$(echo "${LOG_LEVEL:-INFO}" | tr '[:upper:]' '[:lower:]')
    export ENVIRONMENT="${ENVIRONMENT:-development}"
    export NO_PROXY="localhost,127.0.0.1,0.0.0.0"
    
    export NODE_ENV=development
    export VITE_API_BASE_URL="http://localhost:$BACKEND_PORT/api/v1"
    export VITE_WS_URL="ws://localhost:$BACKEND_PORT"
    
    print_info "后端端口: $BACKEND_PORT"
    print_info "前端端口: $FRONTEND_PORT"
}

# 启动后端
start_backend() {
    print_section "启动后端服务"
    
    cd "$BACKEND_DIR"
    
    if [ -d "$VENV_DIR" ]; then
        source "$VENV_DIR/bin/activate"
    fi
    
    BACKEND_LOG="$LOG_DIR/drass-api-$(date +%Y%m%d-%H%M%S).log"
    print_info "后端日志: $BACKEND_LOG"
    
    {
        echo "=== 启动后端服务 ==="
        echo "时间: $(date)"
        echo "端口: $BACKEND_PORT"
        echo ""
    } > "$BACKEND_LOG"
    
    nohup python3 -m uvicorn app.main:app \
        --host "$HOST" \
        --port "$BACKEND_PORT" \
        --workers 1 \
        --loop asyncio \
        --log-level "$LOG_LEVEL" \
        >> "$BACKEND_LOG" 2>&1 &
    
    BACKEND_PID=$!
    echo $BACKEND_PID > "$PID_DIR/backend.pid"
    echo $BACKEND_PID > "$LOG_DIR/drass-api.pid"
    
    print_success "后端已启动 (PID: $BACKEND_PID)"
    cd "$BASE_DIR"
}

# 启动前端
start_frontend() {
    print_section "启动前端服务"
    
    cd "$FRONTEND_DIR"
    
    [ ! -d "node_modules" ] && print_info "安装依赖..." && npm install
    
    FRONTEND_LOG="$LOG_DIR/frontend-$(date +%Y%m%d-%H%M%S).log"
    print_info "前端日志: $FRONTEND_LOG"
    
    {
        echo "=== 启动前端服务 ==="
        echo "时间: $(date)"
        echo "端口: $FRONTEND_PORT"
        echo ""
    } > "$FRONTEND_LOG"
    
    nohup npm run dev -- --host 0.0.0.0 --port $FRONTEND_PORT >> "$FRONTEND_LOG" 2>&1 &
    
    FRONTEND_PID=$!
    echo $FRONTEND_PID > "$PID_DIR/frontend.pid"
    
    print_success "前端已启动 (PID: $FRONTEND_PID)"
    cd "$BASE_DIR"
}

# 等待服务就绪
wait_for_service() {
    local url=$1
    local name=$2
    local max=${3:-60}
    local attempt=0
    
    print_info "等待 $name 就绪..."
    
    while [ $attempt -lt $max ]; do
        if curl -s -f "$url" > /dev/null 2>&1; then
            print_success "$name 已就绪"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
        [ $((attempt % 10)) -eq 0 ] && echo -n "."
    done
    
    echo
    print_warning "$name 可能仍在启动中"
    return 1
}

# 打开浏览器
open_browser() {
    local url="http://localhost:$FRONTEND_PORT"
    print_section "打开浏览器"
    
    sleep 2
    
    if command -v xdg-open > /dev/null; then
        xdg-open "$url" 2>/dev/null &
        print_success "已打开浏览器: $url"
    elif command -v gnome-open > /dev/null; then
        gnome-open "$url" 2>/dev/null &
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        open "$url" 2>/dev/null &
    else
        print_warning "请手动访问: $url"
    fi
}

# 显示信息
show_info() {
    print_section "服务信息"
    echo -e "${CYAN}前端:${NC} http://localhost:$FRONTEND_PORT"
    echo -e "${CYAN}后端:${NC} http://localhost:$BACKEND_PORT"
    echo -e "${CYAN}API文档:${NC} http://localhost:$BACKEND_PORT/api/docs"
    echo -e "${CYAN}健康检查:${NC} http://localhost:$BACKEND_PORT/health"
    echo
    echo -e "${CYAN}后端PID:${NC} $BACKEND_PID"
    echo -e "${CYAN}前端PID:${NC} $FRONTEND_PID"
    echo
    echo -e "${YELLOW}查看日志:${NC} tail -f $BACKEND_LOG"
    echo -e "${YELLOW}停止服务:${NC} ./stop.sh"
    echo
}

# 主函数
main() {
    clear
    echo -e "${CYAN}"
    echo "╔══════════════════════════════════════════════════╗"
    echo "║   一键启动 - 前端 + 后端 + 自动打开浏览器         ║"
    echo "╚══════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    stop_existing_services
    setup_environment
    start_backend
    start_frontend
    
    print_section "等待服务就绪"
    wait_for_service "http://localhost:$BACKEND_PORT/health" "后端" 60
    wait_for_service "http://localhost:$FRONTEND_PORT" "前端" 30
    
    show_info
    open_browser
    
    print_success "启动完成！"
    echo
    print_info "服务在后台运行，可关闭此终端"
    print_info "停止服务: ./stop.sh"
    echo
}

main "$@"
