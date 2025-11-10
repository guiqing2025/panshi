#!/bin/bash
# ======================================================
# 律所数据合规分析助手系统 - 一键启动脚本（优化版）
# ======================================================
# 修复启动问题，确保快速启动
# ======================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 配置
PROJECT_ROOT="/home/qwkj/drass"
BACKEND_DIR="$PROJECT_ROOT/services/main-app"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
BACKEND_LOG="/tmp/backend.log"
FRONTEND_LOG="/tmp/frontend.log"
BACKEND_PORT=8888
FRONTEND_PORT=5173
MAX_STARTUP_WAIT=60  # 最大等待时间（秒）

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_section() {
    echo ""
    echo -e "${CYAN}========================================${NC}"
    echo -e "${CYAN}  $1${NC}"
    echo -e "${CYAN}========================================${NC}"
    echo ""
}

# 清理旧进程
cleanup_old_processes() {
    print_section "清理旧进程"
    
    # 清理后端进程
    if pgrep -f "uvicorn.*8888" > /dev/null; then
        print_info "清理后端进程..."
        pkill -9 -f "uvicorn.*8888" 2>/dev/null || true
        sleep 2
    fi
    
    # 清理前端进程
    if pgrep -f "vite" > /dev/null; then
        print_info "清理前端进程..."
        pkill -9 -f "vite" 2>/dev/null || true
        sleep 2
    fi
    
    # 清理端口占用
    if lsof -ti:$BACKEND_PORT > /dev/null 2>&1; then
        print_info "清理后端端口 $BACKEND_PORT..."
        lsof -ti:$BACKEND_PORT | xargs kill -9 2>/dev/null || true
        sleep 1
    fi
    
    if lsof -ti:$FRONTEND_PORT > /dev/null 2>&1; then
        print_info "清理前端端口 $FRONTEND_PORT..."
        lsof -ti:$FRONTEND_PORT | xargs kill -9 2>/dev/null || true
        sleep 1
    fi
    
    print_success "清理完成"
}

# 检查目录和依赖
check_prerequisites() {
    print_section "检查前置条件"
    
    # 检查后端目录
    if [ ! -d "$BACKEND_DIR" ]; then
        print_error "后端目录不存在: $BACKEND_DIR"
        exit 1
    fi
    
    # 检查前端目录
    if [ ! -d "$FRONTEND_DIR" ]; then
        print_error "前端目录不存在: $FRONTEND_DIR"
        exit 1
    fi
    
    # 检查Python
    if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
        print_error "Python未安装"
        exit 1
    fi
    
    # 检查Node.js
    if ! command -v node &> /dev/null; then
        print_error "Node.js未安装"
        exit 1
    fi
    
    print_success "前置条件检查通过"
}

# 启动后端服务
start_backend() {
    print_section "启动后端服务"
    
    cd "$BACKEND_DIR"
    
    # 查找并激活虚拟环境
    VENV_ACTIVATED=false
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
        VENV_ACTIVATED=true
    elif [ -f "../venv/bin/activate" ]; then
        source ../venv/bin/activate
        VENV_ACTIVATED=true
    elif [ -f "$PROJECT_ROOT/venv/bin/activate" ]; then
        source "$PROJECT_ROOT/venv/bin/activate"
        VENV_ACTIVATED=true
    fi
    
    if [ "$VENV_ACTIVATED" = true ]; then
        print_info "虚拟环境已激活: $(which python)"
    else
        print_warning "未找到虚拟环境，使用系统Python"
    fi
    
    # 检查uvicorn
    if ! python -m uvicorn --version &> /dev/null; then
        print_error "uvicorn未安装，请先安装依赖"
        exit 1
    fi
    
    # 启动后端（不使用reload，避免watch文件导致的延迟）
    print_info "启动后端服务（端口 $BACKEND_PORT）..."
    nohup python -m uvicorn app.main:app --host 0.0.0.0 --port $BACKEND_PORT > "$BACKEND_LOG" 2>&1 &
    BACKEND_PID=$!
    
    print_info "后端进程ID: $BACKEND_PID"
    print_info "日志文件: $BACKEND_LOG"
    
    # 等待后端启动
    print_info "等待后端服务启动..."
    BACKEND_STARTED=false
    for i in $(seq 1 $MAX_STARTUP_WAIT); do
        if curl -s --max-time 2 http://localhost:${BACKEND_PORT}/health > /dev/null 2>&1; then
            BACKEND_STARTED=true
            print_success "后端服务启动成功！(耗时: ${i}秒)"
            break
        fi
        
        # 检查进程是否还在运行
        if ! kill -0 $BACKEND_PID 2>/dev/null; then
            print_error "后端进程已退出，查看日志: tail -f $BACKEND_LOG"
            exit 1
        fi
        
        if [ $((i % 5)) -eq 0 ]; then
            print_info "等待中... ($i/$MAX_STARTUP_WAIT秒)"
        fi
        sleep 1
    done
    
    if [ "$BACKEND_STARTED" = false ]; then
        print_error "后端服务启动超时（${MAX_STARTUP_WAIT}秒）"
        print_info "查看日志: tail -f $BACKEND_LOG"
        exit 1
    fi
}

# 启动前端服务
start_frontend() {
    print_section "启动前端服务"
    
    cd "$FRONTEND_DIR"
    
    # 检查node_modules
    if [ ! -d "node_modules" ]; then
        print_warning "node_modules不存在，安装依赖..."
        npm install
    fi
    
    # 启动前端
    print_info "启动前端服务（端口 $FRONTEND_PORT）..."
    nohup npm run dev > "$FRONTEND_LOG" 2>&1 &
    FRONTEND_PID=$!
    
    print_info "前端进程ID: $FRONTEND_PID"
    print_info "日志文件: $FRONTEND_LOG"
    
    # 等待前端启动
    print_info "等待前端服务启动..."
    FRONTEND_STARTED=false
    for i in $(seq 1 30); do
        if curl -s --max-time 2 http://localhost:${FRONTEND_PORT} > /dev/null 2>&1; then
            FRONTEND_STARTED=true
            print_success "前端服务启动成功！(耗时: ${i}秒)"
            break
        fi
        
        # 检查进程是否还在运行
        if ! kill -0 $FRONTEND_PID 2>/dev/null; then
            print_error "前端进程已退出，查看日志: tail -f $FRONTEND_LOG"
            exit 1
        fi
        
        if [ $((i % 5)) -eq 0 ]; then
            print_info "等待中... ($i/30秒)"
        fi
        sleep 1
    done
    
    if [ "$FRONTEND_STARTED" = false ]; then
        print_error "前端服务启动超时（30秒）"
        print_info "查看日志: tail -f $FRONTEND_LOG"
        exit 1
    fi
}

# 显示启动总结
show_summary() {
    print_section "启动完成"
    
    echo -e "${GREEN}✅ 所有服务已成功启动！${NC}"
    echo ""
    echo "🌐 访问地址:"
    echo "   - 前端界面: http://localhost:${FRONTEND_PORT}"
    echo "   - 后端API:  http://localhost:${BACKEND_PORT}"
    echo "   - API文档:  http://localhost:${BACKEND_PORT}/docs"
    echo "   - 健康检查: http://localhost:${BACKEND_PORT}/health"
    echo ""
    echo "📝 日志查看:"
    echo "   - 后端日志: tail -f $BACKEND_LOG"
    echo "   - 前端日志: tail -f $FRONTEND_LOG"
    echo ""
    echo "🛑 停止服务:"
    echo "   ./stop_system.sh"
    echo ""
    echo "========================================"
}

# 主函数
main() {
    print_section "律所数据合规分析助手系统 - 一键启动"
    
    # 清理旧进程
    cleanup_old_processes
    
    # 检查前置条件
    check_prerequisites
    
    # 启动后端
    start_backend
    
    # 启动前端
    start_frontend
    
    # 显示总结
    show_summary
}

# 执行主函数
main "$@"

