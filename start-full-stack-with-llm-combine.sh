#!/bin/bash
# ======================================================
# 启动完整系统（前端+后端+LLM合并模式）
# ======================================================
# 功能：
# - 启动后端API服务（启用LLM合并模式）
# - 启动前端服务
# - 自动打开浏览器
# - 实时显示后端日志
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
PID_FILE="$LOG_DIR/drass-api.pid"
VENV_DIR="$BASE_DIR/venv"
ENV_FILE="$BASE_DIR/.env"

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
    echo ""
    echo -e "${CYAN}============================================================${NC}"
    echo -e "${CYAN}$1${NC}"
    echo -e "${CYAN}============================================================${NC}"
    echo ""
}

# 检查并配置LLM合并模式
setup_llm_combine() {
    print_section "配置LLM合并模式"
    
    # 检查.env文件
    if [ ! -f "$ENV_FILE" ]; then
        print_warning ".env文件不存在，创建新文件"
        touch "$ENV_FILE"
    fi
    
    # 检查OpenRouter配置
    if grep -q "^OPENROUTER_API_KEY" "$ENV_FILE" 2>/dev/null; then
        OPENROUTER_KEY=$(grep "^OPENROUTER_API_KEY" "$ENV_FILE" | cut -d'=' -f2 | tr -d '"' | tr -d "'" | xargs)
        if [ -n "$OPENROUTER_KEY" ] && [ "$OPENROUTER_KEY" != "None" ] && [ "$OPENROUTER_KEY" != "" ]; then
            print_success "OpenRouter API Key已配置"
        else
            print_warning "OpenRouter API Key未配置，合并模式可能无法正常工作"
        fi
    else
        print_warning "OpenRouter API Key未配置，合并模式可能无法正常工作"
        print_info "提示：运行 ./check-and-setup-external-llm.sh 配置外部LLM"
    fi
    
    # 确保LLM合并模式已启用
    if grep -q "^LLM_COMBINE_ENABLED" "$ENV_FILE" 2>/dev/null; then
        CURRENT_VALUE=$(grep "^LLM_COMBINE_ENABLED" "$ENV_FILE" | cut -d'=' -f2 | xargs)
        if [ "$CURRENT_VALUE" != "true" ]; then
            print_info "启用LLM合并模式..."
            sed -i 's/^LLM_COMBINE_ENABLED=.*/LLM_COMBINE_ENABLED=true/' "$ENV_FILE"
        fi
    else
        print_info "添加LLM合并模式配置..."
        echo "" >> "$ENV_FILE"
        echo "# LLM合并模式配置" >> "$ENV_FILE"
        echo "LLM_COMBINE_ENABLED=true" >> "$ENV_FILE"
    fi
    
    if ! grep -q "^LLM_COMBINE_STRATEGY" "$ENV_FILE" 2>/dev/null; then
        echo "LLM_COMBINE_STRATEGY=summarize" >> "$ENV_FILE"
    fi
    
    print_success "LLM合并模式配置完成"
}

# 检查端口是否被占用
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        return 0  # 端口被占用
    else
        return 1  # 端口空闲
    fi
}

# 停止现有服务
stop_existing_services() {
    print_section "检查并停止现有服务"
    
    # 停止后端
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            print_info "停止现有后端服务 (PID: $PID)..."
            kill "$PID" 2>/dev/null || true
            sleep 2
        fi
        rm -f "$PID_FILE"
    fi
    
    # 检查并停止占用端口的进程
    if check_port 8888; then
        print_warning "端口8888被占用，尝试停止..."
        lsof -ti:8888 | xargs kill -9 2>/dev/null || true
        sleep 1
    fi
    
    if check_port 5173; then
        print_warning "端口5173被占用，尝试停止..."
        lsof -ti:5173 | xargs kill -9 2>/dev/null || true
        sleep 1
    fi
}

# 启动后端服务
start_backend() {
    print_section "启动后端服务"
    
    cd "$BACKEND_DIR"
    
    # 激活虚拟环境
    if [ -d "$VENV_DIR" ]; then
        print_info "激活虚拟环境..."
        source "$VENV_DIR/bin/activate"
    else
        print_warning "虚拟环境不存在，使用系统Python"
    fi
    
    # 设置环境变量
    export LLM_COMBINE_ENABLED=true
    export LLM_COMBINE_STRATEGY=summarize
    
    # 加载.env文件中的环境变量
    if [ -f "$ENV_FILE" ]; then
        print_info "加载.env文件中的环境变量..."
        set -a
        source "$ENV_FILE"
        set +a
    fi
    
    print_info "启动后端API服务（端口8888）..."
    print_info "LLM合并模式: 已启用"
    
    # 获取LOG_LEVEL（如果存在）
    if [ -f "$ENV_FILE" ]; then
        LOG_LEVEL=$(grep "^LOG_LEVEL" "$ENV_FILE" 2>/dev/null | cut -d'=' -f2 | xargs || echo "")
    else
        LOG_LEVEL=""
    fi
    
    # 如果LOG_LEVEL为空或无效，使用默认值
    if [ -z "$LOG_LEVEL" ]; then
        LOG_LEVEL="info"
    fi
    
    # 转换为小写并验证
    LOG_LEVEL=$(echo "$LOG_LEVEL" | tr '[:upper:]' '[:lower:]')
    
    # 验证LOG_LEVEL是否有效
    case "$LOG_LEVEL" in
        critical|error|warning|info|debug|trace)
            ;;
        *)
            print_warning "无效的LOG_LEVEL: $LOG_LEVEL，使用默认值: info"
            LOG_LEVEL="info"
            ;;
    esac
    
    # 启动后端服务
    print_info "使用日志级别: $LOG_LEVEL"
    nohup python -m uvicorn app.main:app \
        --host 0.0.0.0 \
        --port 8888 \
        --reload \
        --log-level "$LOG_LEVEL" \
        > "$LOG_DIR/backend.log" 2>&1 &
    
    BACKEND_PID=$!
    echo $BACKEND_PID > "$PID_FILE"
    
    print_success "后端服务已启动 (PID: $BACKEND_PID)"
    print_info "日志文件: $LOG_DIR/backend.log"
    
    # 等待后端启动
    print_info "等待后端服务启动..."
    local max_attempts=30
    local attempt=0
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://localhost:8888/health > /dev/null 2>&1; then
            print_success "后端服务已就绪"
            break
        fi
        if [ $attempt -eq $((max_attempts - 1)) ]; then
            print_warning "后端服务可能仍在启动中，继续启动前端..."
            print_info "请稍后查看日志确认后端状态: $LOG_DIR/backend.log"
            break
        fi
        sleep 1
        attempt=$((attempt + 1))
        echo -n "."
    done
    echo ""
}

# 启动前端服务
start_frontend() {
    print_section "启动前端服务"
    
    cd "$FRONTEND_DIR"
    
    # 检查node_modules
    if [ ! -d "node_modules" ]; then
        print_warning "node_modules不存在，正在安装依赖..."
        npm install
    fi
    
    print_info "启动前端开发服务器（端口5173）..."
    
    # 启动前端服务（后台运行）
    nohup npm run dev > "$LOG_DIR/frontend.log" 2>&1 &
    FRONTEND_PID=$!
    
    print_success "前端服务已启动 (PID: $FRONTEND_PID)"
    print_info "日志文件: $LOG_DIR/frontend.log"
    
    # 等待前端启动
    print_info "等待前端服务启动..."
    sleep 5
    
    # 自动打开浏览器
    FRONTEND_URL="http://localhost:5173"
    print_info "打开浏览器: $FRONTEND_URL"
    
    if command -v xdg-open > /dev/null; then
        xdg-open "$FRONTEND_URL" 2>/dev/null &
    elif command -v open > /dev/null; then
        open "$FRONTEND_URL" 2>/dev/null &
    elif command -v start > /dev/null; then
        start "$FRONTEND_URL" 2>/dev/null &
    else
        print_warning "无法自动打开浏览器，请手动访问: $FRONTEND_URL"
    fi
}

# 显示实时日志
show_logs() {
    print_section "实时日志"
    
    print_info "按 Ctrl+C 停止服务并退出"
    print_info "后端日志: $LOG_DIR/backend.log"
    print_info "前端日志: $LOG_DIR/frontend.log"
    echo ""
    
    # 使用tail -f显示后端日志
    tail -f "$LOG_DIR/backend.log" 2>/dev/null || {
        print_warning "无法读取后端日志，显示最后50行："
        tail -n 50 "$LOG_DIR/backend.log" 2>/dev/null || echo "日志文件不存在"
    }
}

# 清理函数
cleanup() {
    print_section "清理资源"
    
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            print_info "停止后端服务 (PID: $PID)..."
            kill "$PID" 2>/dev/null || true
        fi
        rm -f "$PID_FILE"
    fi
    
    # 停止前端服务
    if [ -n "$FRONTEND_PID" ] && ps -p "$FRONTEND_PID" > /dev/null 2>&1; then
        print_info "停止前端服务 (PID: $FRONTEND_PID)..."
        kill "$FRONTEND_PID" 2>/dev/null || true
    fi
    
    # 清理端口（通过PID文件）
    if [ -f "$PID_DIR/frontend.pid" ] 2>/dev/null; then
        FRONTEND_PID_FROM_FILE=$(cat "$PID_DIR/frontend.pid" 2>/dev/null)
        if [ -n "$FRONTEND_PID_FROM_FILE" ] && ps -p "$FRONTEND_PID_FROM_FILE" > /dev/null 2>&1; then
            kill "$FRONTEND_PID_FROM_FILE" 2>/dev/null || true
        fi
    fi
    
    # 清理端口（如果命令可用）
    if command -v lsof > /dev/null; then
        lsof -ti:8888 | xargs kill -9 2>/dev/null || true
        lsof -ti:5173 | xargs kill -9 2>/dev/null || true
    fi
    
    print_success "清理完成"
    exit 0
}

# 注册清理函数
trap cleanup SIGINT SIGTERM

# 主函数
main() {
    print_section "启动完整系统（前端+后端+LLM合并模式）"
    
    # 配置LLM合并模式
    setup_llm_combine
    
    # 停止现有服务
    stop_existing_services
    
    # 启动后端
    start_backend
    
    # 启动前端
    start_frontend
    
    # 显示实时日志
    show_logs
}

# 运行主函数
main

