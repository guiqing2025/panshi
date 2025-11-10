#!/bin/bash

# ======================================================
# 启动全栈应用（前端 + 后端 + 实时日志）
# ======================================================
# 功能：
# - 启动后端API服务（后台运行）
# - 启动前端开发服务器（后台运行）
# - 实时显示后端日志
# - 自动打开浏览器访问前端
# ======================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 配置
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$SCRIPT_DIR"
BACKEND_DIR="$BASE_DIR/services/main-app"
FRONTEND_DIR="$BASE_DIR/frontend"
LOG_DIR="$BASE_DIR/logs"
PID_DIR="$BASE_DIR/.pids"
VENV_DIR="$BASE_DIR/venv"

# 端口配置
BACKEND_PORT=${PORT:-8888}
FRONTEND_PORT=5173

# 创建必要的目录
mkdir -p "$LOG_DIR" "$PID_DIR"

# 打印带颜色的消息
print_info() {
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

print_section() {
    echo
    echo -e "${MAGENTA}========================================${NC}"
    echo -e "${MAGENTA}  $1${NC}"
    echo -e "${MAGENTA}========================================${NC}"
}

# 检查端口是否被占用
check_port() {
    local port=$1
    if lsof -i :$port >/dev/null 2>&1; then
        return 0  # 端口被占用
    else
        return 1  # 端口空闲
    fi
}

# 停止现有服务
stop_existing_services() {
    print_section "清理现有服务"
    
    # 停止后端
    if check_port $BACKEND_PORT; then
        print_warning "停止占用端口 $BACKEND_PORT 的后端服务..."
        local pids=$(lsof -ti:$BACKEND_PORT 2>/dev/null)
        if [ ! -z "$pids" ]; then
            kill -9 $pids 2>/dev/null || true
            sleep 2
        fi
    fi
    
    # 停止前端
    if check_port $FRONTEND_PORT; then
        print_warning "停止占用端口 $FRONTEND_PORT 的前端服务..."
        local pids=$(lsof -ti:$FRONTEND_PORT 2>/dev/null)
        if [ ! -z "$pids" ]; then
            kill -9 $pids 2>/dev/null || true
            sleep 2
        fi
    fi
    
    # 清理PID文件
    rm -f "$PID_DIR/backend.pid" "$PID_DIR/frontend.pid" "$LOG_DIR/drass-api.pid"
    
    # 清理vite进程
    pkill -f "vite.*$FRONTEND_PORT" 2>/dev/null || true
    pkill -f "node.*dev" 2>/dev/null || true
    
    print_success "清理完成"
}

# 设置Python环境
setup_python_env() {
    print_section "设置Python环境"
    
    if [ -d "$VENV_DIR" ]; then
        print_info "使用虚拟环境: $VENV_DIR"
        source "$VENV_DIR/bin/activate"
    else
        print_warning "未找到虚拟环境，使用系统Python"
        if command -v python3 >/dev/null 2>&1; then
            alias python=python3
        fi
    fi
    
    print_info "Python路径: $(which python3 || which python)"
    print_info "Python版本: $(python3 --version || python --version)"
    
    # 检查后端依赖（快速检查，不安装）
    if [ -f "$BACKEND_DIR/requirements.txt" ]; then
        print_info "检查后端依赖..."
        cd "$BACKEND_DIR"
        # 只检查关键依赖是否存在，不执行完整安装（避免卡住）
        if python -c "import fastapi, uvicorn" 2>/dev/null; then
            print_info "关键依赖已安装，跳过依赖检查"
        else
            print_warning "关键依赖缺失，尝试快速安装..."
            timeout 30 pip install -q fastapi uvicorn 2>&1 | grep -v "Requirement already satisfied" || true
        fi
        cd "$BASE_DIR"
    fi
}

# 设置环境变量
setup_environment() {
    print_section "设置环境变量"
    
    # 清除代理设置
    unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy ALL_PROXY all_proxy
    
    # LLM配置
    export LLM_PROVIDER="${LLM_PROVIDER:-openai}"
    export LLM_BASE_URL="${LLM_BASE_URL:-http://localhost:8001/v1}"
    export LLM_API_KEY="${LLM_API_KEY:-123456}"
    export LLM_MODEL="${LLM_MODEL:-vllm}"
    
    # Embedding配置
    export EMBEDDING_API_BASE="${EMBEDDING_API_BASE:-http://localhost:8010/v1}"
    export EMBEDDING_API_KEY="${EMBEDDING_API_KEY:-123456}"
    export EMBEDDING_PROVIDER="${EMBEDDING_PROVIDER:-openai}"
    export EMBEDDING_MODEL="${EMBEDDING_MODEL:-embedding}"
    
    # Reranking配置
    export RERANKING_API_BASE="${RERANKING_API_BASE:-http://localhost:8012/v1}"
    export RERANKING_API_KEY="${RERANKING_API_KEY:-123456}"
    export RERANKING_PROVIDER="${RERANKING_PROVIDER:-openai}"
    export RERANKING_ENABLED="${RERANKING_ENABLED:-true}"
    
    # API配置
    export PORT="$BACKEND_PORT"
    export HOST="${HOST:-0.0.0.0}"
    # uvicorn需要小写的日志级别
    export LOG_LEVEL=$(echo "${LOG_LEVEL:-INFO}" | tr '[:upper:]' '[:lower:]')
    
    # 防止代理干扰
    export NO_PROXY="localhost,127.0.0.1,0.0.0.0"
    
    # 前端环境变量
    export NODE_ENV=development
    export VITE_API_BASE_URL="http://localhost:$BACKEND_PORT/api/v1"
    export VITE_WS_URL="ws://localhost:$BACKEND_PORT"
    
    print_info "后端端口: $BACKEND_PORT"
    print_info "前端端口: $FRONTEND_PORT"
    print_info "日志级别: $LOG_LEVEL"
}

# 启动后端服务
start_backend() {
    print_section "启动后端服务"
    
    cd "$BACKEND_DIR"
    
    # 生成日志文件名
    BACKEND_LOG="$LOG_DIR/drass-api-$(date +%Y%m%d-%H%M%S).log"
    print_info "后端日志文件: $BACKEND_LOG"
    
    # 创建启动标记
    {
        echo "=== 启动Drass API后端服务 ==="
        echo "时间: $(date)"
        echo "用户: $(whoami)"
        echo "Python: $(which python3 || which python)"
        echo "工作目录: $(pwd)"
        echo "端口: $BACKEND_PORT"
        echo "日志级别: $LOG_LEVEL"
        echo ""
    } > "$BACKEND_LOG"
    
    # 后台启动后端
    print_info "启动FastAPI后端服务..."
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
    
    print_success "后端服务已启动 (PID: $BACKEND_PID)"
    
    # 等待后端启动
    print_info "等待后端服务启动..."
    local max_attempts=30
    local attempt=0
    while [ $attempt -lt $max_attempts ]; do
        if curl -s "http://localhost:$BACKEND_PORT/health" > /dev/null 2>&1; then
            print_success "后端服务已就绪"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
        echo -n "."
    done
    echo
    print_warning "后端服务可能仍在启动中，请查看日志确认"
    
    cd "$BASE_DIR"
    return 0
}

# 启动前端服务
start_frontend() {
    print_section "启动前端服务"
    
    cd "$FRONTEND_DIR"
    
    # 检查node_modules
    if [ ! -d "node_modules" ]; then
        print_info "安装前端依赖..."
        npm install
    fi
    
    # 生成日志文件名
    FRONTEND_LOG="$LOG_DIR/frontend-$(date +%Y%m%d-%H%M%S).log"
    print_info "前端日志文件: $FRONTEND_LOG"
    
    # 创建启动标记
    {
        echo "=== 启动前端开发服务器 ==="
        echo "时间: $(date)"
        echo "用户: $(whoami)"
        echo "工作目录: $(pwd)"
        echo "端口: $FRONTEND_PORT"
        echo ""
    } > "$FRONTEND_LOG"
    
    # 后台启动前端
    print_info "启动Vite开发服务器..."
    nohup npm run dev -- --host 0.0.0.0 --port $FRONTEND_PORT >> "$FRONTEND_LOG" 2>&1 &
    
    FRONTEND_PID=$!
    echo $FRONTEND_PID > "$PID_DIR/frontend.pid"
    
    print_success "前端服务已启动 (PID: $FRONTEND_PID)"
    
    # 等待前端启动
    print_info "等待前端服务启动..."
    local max_attempts=30
    local attempt=0
    while [ $attempt -lt $max_attempts ]; do
        if curl -s "http://localhost:$FRONTEND_PORT" > /dev/null 2>&1; then
            print_success "前端服务已就绪"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
        echo -n "."
    done
    echo
    print_warning "前端服务可能仍在启动中，请查看日志确认"
    
    cd "$BASE_DIR"
    return 0
}

# 打开浏览器
open_browser() {
    print_section "打开浏览器"
    
    local frontend_url="http://localhost:$FRONTEND_PORT"
    
    # 检测操作系统并打开浏览器
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        if command -v xdg-open > /dev/null; then
            print_info "正在打开浏览器: $frontend_url"
            xdg-open "$frontend_url" 2>/dev/null &
        elif command -v gnome-open > /dev/null; then
            gnome-open "$frontend_url" 2>/dev/null &
        else
            print_warning "未找到浏览器打开命令，请手动访问: $frontend_url"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        print_info "正在打开浏览器: $frontend_url"
        open "$frontend_url" 2>/dev/null &
    else
        print_warning "未知的操作系统，请手动访问: $frontend_url"
    fi
    
    sleep 2
}

# 显示服务信息
show_service_info() {
    print_section "服务信息"
    
    echo -e "${CYAN}前端地址:${NC} http://localhost:$FRONTEND_PORT"
    echo -e "${CYAN}后端API:${NC} http://localhost:$BACKEND_PORT"
    echo -e "${CYAN}API文档:${NC} http://localhost:$BACKEND_PORT/docs"
    echo -e "${CYAN}健康检查:${NC} http://localhost:$BACKEND_PORT/health"
    echo
    echo -e "${CYAN}后端进程ID:${NC} $BACKEND_PID"
    echo -e "${CYAN}前端进程ID:${NC} $FRONTEND_PID"
    echo
    echo -e "${CYAN}后端日志:${NC} $BACKEND_LOG"
    echo -e "${CYAN}前端日志:${NC} $FRONTEND_LOG"
    echo
    echo -e "${YELLOW}查看后端实时日志:${NC} tail -f $BACKEND_LOG"
    echo -e "${YELLOW}查看前端实时日志:${NC} tail -f $FRONTEND_LOG"
    echo -e "${YELLOW}停止所有服务:${NC} ./stop-full-stack.sh 或 Ctrl+C"
    echo
}

# 实时显示后端日志
show_backend_logs() {
    print_section "后端实时日志"
    print_info "按 Ctrl+C 停止查看日志（服务将继续运行）"
    print_info "日志文件: $BACKEND_LOG"
    echo
    echo -e "${MAGENTA}========================================${NC}"
    echo
    
    # 显示实时日志
    tail -f "$BACKEND_LOG" 2>/dev/null || {
        print_warning "无法读取日志文件，显示最后50行:"
        tail -50 "$BACKEND_LOG" 2>/dev/null || echo "日志文件不存在"
    }
}

# 清理函数（Ctrl+C时调用）
cleanup() {
    echo
    echo
    print_section "清理中"
    print_info "服务将继续在后台运行"
    print_info "要停止服务，请运行: ./stop-full-stack.sh"
    echo
    exit 0
}

# 主函数
main() {
    clear
    echo -e "${CYAN}"
    echo "╔══════════════════════════════════════════════════╗"
    echo "║   启动全栈应用（前端 + 后端 + 实时日志）         ║"
    echo "╚══════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    # 注册清理函数
    trap cleanup INT TERM
    
    # 步骤1: 清理现有服务
    stop_existing_services
    
    # 步骤2: 设置Python环境
    setup_python_env
    
    # 步骤3: 设置环境变量
    setup_environment
    
    # 步骤4: 启动后端
    start_backend
    
    # 步骤5: 启动前端
    start_frontend
    
    # 步骤6: 打开浏览器
    open_browser
    
    # 步骤7: 显示服务信息
    show_service_info
    
    # 步骤8: 实时显示后端日志
    show_backend_logs
}

# 运行主函数
main "$@"

