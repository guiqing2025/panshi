#!/bin/bash

# ======================================================
# 启动后端服务并查看日志
# ======================================================
# 功能：
# - 启动后端API服务
# - 实时显示日志输出
# - 支持后台运行模式
# - 支持查看历史日志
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
LOG_DIR="$BASE_DIR/logs"
PID_FILE="$LOG_DIR/drass-api.pid"
VENV_DIR="$BASE_DIR/venv"

# 创建日志目录
mkdir -p "$LOG_DIR"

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
stop_existing_service() {
    local port=${1:-8888}
    
    if check_port $port; then
        print_warning "检测到端口 $port 已被占用，正在停止现有服务..."
        local pids=$(lsof -ti:$port 2>/dev/null)
        if [ ! -z "$pids" ]; then
            kill -9 $pids 2>/dev/null || true
            sleep 2
            print_success "已停止占用端口 $port 的进程"
        fi
    fi
    
    # 如果存在PID文件，也尝试停止
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE" 2>/dev/null)
        if [ ! -z "$pid" ] && ps -p $pid > /dev/null 2>&1; then
            print_warning "停止现有进程 (PID: $pid)..."
            kill -9 $pid 2>/dev/null || true
            sleep 1
        fi
        rm -f "$PID_FILE"
    fi
}

# 设置Python环境
setup_python_env() {
    print_section "设置Python环境"
    
    # 检查虚拟环境
    if [ -d "$VENV_DIR" ]; then
        print_info "使用虚拟环境: $VENV_DIR"
        source "$VENV_DIR/bin/activate"
    else
        print_warning "未找到虚拟环境，使用系统Python"
        if command -v python3 >/dev/null 2>&1; then
            alias python=python3
        fi
    fi
    
    # 显示Python信息
    print_info "Python路径: $(which python3 || which python)"
    print_info "Python版本: $(python3 --version || python --version)"
    
    # 检查依赖
    if [ -f "$BACKEND_DIR/requirements.txt" ]; then
        print_info "检查依赖..."
        cd "$BACKEND_DIR"
        pip install -q -r requirements.txt 2>&1 | grep -v "Requirement already satisfied" || true
        cd "$BASE_DIR"
    fi
}

# 设置环境变量
setup_environment() {
    print_section "设置环境变量"
    
    # 清除代理设置（避免干扰本地连接）
    unset HTTP_PROXY
    unset HTTPS_PROXY
    unset http_proxy
    unset https_proxy
    unset ALL_PROXY
    unset all_proxy
    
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
    export PORT="${PORT:-8888}"
    export HOST="${HOST:-0.0.0.0}"
    # uvicorn需要小写的日志级别
    export LOG_LEVEL=$(echo "${LOG_LEVEL:-INFO}" | tr '[:upper:]' '[:lower:]')
    
    # 防止代理干扰
    export NO_PROXY="localhost,127.0.0.1,0.0.0.0"
    
    print_info "LLM_BASE_URL=$LLM_BASE_URL"
    print_info "PORT=$PORT"
    print_info "LOG_LEVEL=$LOG_LEVEL"
}

# 启动后端服务（前台运行，显示日志）
start_backend_foreground() {
    print_section "启动后端服务（前台模式）"
    
    cd "$BACKEND_DIR"
    
    print_info "启动FastAPI后端服务..."
    print_info "服务地址: http://$HOST:$PORT"
    print_info "API文档: http://$HOST:$PORT/docs"
    print_info "按 Ctrl+C 停止服务"
    echo
    
    # 前台运行，直接显示日志
    python3 -m uvicorn app.main:app \
        --host "$HOST" \
        --port "$PORT" \
        --workers 1 \
        --loop asyncio \
        --log-level "$LOG_LEVEL" \
        --reload
}

# 启动后端服务（后台运行）
start_backend_background() {
    print_section "启动后端服务（后台模式）"
    
    cd "$BACKEND_DIR"
    
    # 生成日志文件名（带时间戳）
    LOG_FILE="$LOG_DIR/drass-api-$(date +%Y%m%d-%H%M%S).log"
    print_info "日志文件: $LOG_FILE"
    
    # 创建启动标记
    echo "=== 启动Drass API后端服务 ===" > "$LOG_FILE"
    echo "时间: $(date)" >> "$LOG_FILE"
    echo "用户: $(whoami)" >> "$LOG_FILE"
    echo "Python: $(which python3 || which python)" >> "$LOG_FILE"
    echo "工作目录: $(pwd)" >> "$LOG_FILE"
    echo "端口: $PORT" >> "$LOG_FILE"
    echo "日志级别: $LOG_LEVEL" >> "$LOG_FILE"
    echo "" >> "$LOG_FILE"
    
    # 后台启动
    nohup python3 -m uvicorn app.main:app \
        --host "$HOST" \
        --port "$PORT" \
        --workers 1 \
        --loop asyncio \
        --log-level "$LOG_LEVEL" \
        >> "$LOG_FILE" 2>&1 &
    
    API_PID=$!
    echo $API_PID > "$PID_FILE"
    
    print_success "后端服务已启动 (PID: $API_PID)"
    
    # 等待服务启动
    print_info "等待服务启动..."
    sleep 3
    
    # 检查服务状态
    if ps -p $API_PID > /dev/null 2>&1; then
        if check_port $PORT; then
            print_success "服务正在运行并监听端口 $PORT"
            
            # 测试健康检查
            sleep 2
            if curl -s "http://localhost:$PORT/health" > /dev/null 2>&1; then
                print_success "健康检查通过"
            else
                print_warning "健康检查未通过，服务可能仍在启动中"
            fi
        else
            print_warning "进程运行中但未监听端口，请检查日志"
        fi
    else
        print_error "服务启动失败"
        print_info "查看日志: tail -50 $LOG_FILE"
        tail -20 "$LOG_FILE"
        exit 1
    fi
    
    echo
    print_section "服务信息"
    echo -e "${CYAN}服务地址:${NC} http://localhost:$PORT"
    echo -e "${CYAN}API文档:${NC} http://localhost:$PORT/docs"
    echo -e "${CYAN}日志文件:${NC} $LOG_FILE"
    echo -e "${CYAN}进程ID:${NC} $API_PID"
    echo
    echo -e "${YELLOW}查看实时日志:${NC} tail -f $LOG_FILE"
    echo -e "${YELLOW}停止服务:${NC} kill $API_PID 或 ./stop-backend.sh"
}

# 查看历史日志
view_logs() {
    local lines=${1:-50}
    
    print_section "查看历史日志"
    
    # 查找最新的日志文件
    local latest_log=$(ls -t "$LOG_DIR"/drass-api-*.log 2>/dev/null | head -1)
    
    if [ -z "$latest_log" ]; then
        print_error "未找到日志文件"
        return 1
    fi
    
    print_info "显示最新 $lines 行日志: $latest_log"
    echo
    tail -n "$lines" "$latest_log"
}

# 显示使用说明
show_usage() {
    echo -e "${CYAN}用法:${NC}"
    echo "  $0 [选项]"
    echo
    echo -e "${CYAN}选项:${NC}"
    echo "  (无参数)      - 前台运行并实时显示日志"
    echo "  -d, --daemon  - 后台运行服务"
    echo "  -l, --logs    - 查看历史日志（默认50行）"
    echo "  -n, --lines N - 查看最近N行日志"
    echo "  -s, --stop    - 停止运行中的服务"
    echo "  -h, --help    - 显示此帮助信息"
    echo
    echo -e "${CYAN}示例:${NC}"
    echo "  $0              # 前台运行并显示日志"
    echo "  $0 -d           # 后台运行"
    echo "  $0 -l           # 查看最近50行日志"
    echo "  $0 -n 100       # 查看最近100行日志"
    echo "  $0 -s           # 停止服务"
}

# 停止服务
stop_service() {
    print_section "停止后端服务"
    
    local stopped=false
    
    # 从PID文件停止
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE" 2>/dev/null)
        if [ ! -z "$pid" ] && ps -p $pid > /dev/null 2>&1; then
            print_info "停止进程 (PID: $pid)..."
            kill $pid 2>/dev/null || true
            sleep 2
            if ! ps -p $pid > /dev/null 2>&1; then
                print_success "服务已停止"
                stopped=true
            else
                print_warning "强制停止进程..."
                kill -9 $pid 2>/dev/null || true
                stopped=true
            fi
            rm -f "$PID_FILE"
        fi
    fi
    
    # 通过端口停止
    if check_port ${PORT:-8888}; then
        local pids=$(lsof -ti:${PORT:-8888} 2>/dev/null)
        if [ ! -z "$pids" ]; then
            print_info "停止占用端口 ${PORT:-8888} 的进程..."
            kill $pids 2>/dev/null || true
            sleep 2
            if check_port ${PORT:-8888}; then
                kill -9 $pids 2>/dev/null || true
            fi
            stopped=true
        fi
    fi
    
    if [ "$stopped" = true ]; then
        print_success "服务已停止"
    else
        print_warning "未找到运行中的服务"
    fi
}

# 主函数
main() {
    # 解析参数
    case "${1:-}" in
        -d|--daemon)
            stop_existing_service ${PORT:-8888}
            setup_python_env
            setup_environment
            start_backend_background
            ;;
        -l|--logs)
            view_logs 50
            ;;
        -n|--lines)
            if [ -z "$2" ]; then
                print_error "请指定要查看的行数"
                show_usage
                exit 1
            fi
            view_logs "$2"
            ;;
        -s|--stop)
            stop_service
            ;;
        -h|--help)
            show_usage
            ;;
        "")
            # 无参数，前台运行
            stop_existing_service ${PORT:-8888}
            setup_python_env
            setup_environment
            start_backend_foreground
            ;;
        *)
            print_error "未知选项: $1"
            show_usage
            exit 1
            ;;
    esac
}

# 运行主函数
main "$@"

