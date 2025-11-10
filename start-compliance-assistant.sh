#!/bin/bash

<<<<<<< HEAD
# 磐石数据合规助手启动脚本
# 集成VLLM本地模型的完整启动流程

set -e

# 颜色定义
=======
# ======================================================
# 数据合规分析助手 - 启动脚本
# ======================================================
# 功能：
# 1. 启动后端服务，确保连接到本地LLM（DeepSeek-R1-0528-Qwen3-8B）
# 2. 启动前端服务，自动打开浏览器到登录页面
# ======================================================

set -e  # Exit on error

# Colors for output
>>>>>>> archive
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
<<<<<<< HEAD
NC='\033[0m' # No Color

# 函数定义
=======
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$PROJECT_ROOT/logs"
PID_DIR="$PROJECT_ROOT/.pids"

# Ports
BACKEND_PORT=8000
FRONTEND_PORT=3000
LLM_PORT=8001

# Create necessary directories
mkdir -p "$LOG_DIR" "$PID_DIR"

# Function to print colored messages
>>>>>>> archive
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

<<<<<<< HEAD
# 检查服务状态
check_service() {
    local service_name=$1
    local port=$2
    local url=${3:-"http://localhost:$port"}
    
    # 特殊处理VLLM服务，需要API密钥
    if [[ "$url" == *"/v1/models"* ]]; then
        if curl -sf -H "Authorization: Bearer 123456" "$url" > /dev/null 2>&1; then
            print_success "$service_name 正在运行 (端口 $port)"
            return 0
        else
            print_error "$service_name 未运行 (端口 $port)"
            return 1
        fi
    else
        if curl -sf "$url" > /dev/null 2>&1; then
            print_success "$service_name 正在运行 (端口 $port)"
            return 0
        else
            print_error "$service_name 未运行 (端口 $port)"
            return 1
=======
print_section() {
    echo
    echo -e "${MAGENTA}========================================${NC}"
    echo -e "${MAGENTA}  $1${NC}"
    echo -e "${MAGENTA}========================================${NC}"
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
            print_warning "停止端口 $port 上的 $service 服务 (PID: $pids)"
            kill -9 $pids 2>/dev/null || true
            sleep 2
>>>>>>> archive
        fi
    fi
}

<<<<<<< HEAD
# 启动服务
start_service() {
    local service_name=$1
    local start_command=$2
    local check_port=$3
    
    print_status "启动 $service_name..."
    
    # 在后台启动服务
    eval "$start_command" &
    local pid=$!
    
    # 等待服务启动
    local max_wait=30
    local wait_count=0
    
    while [ $wait_count -lt $max_wait ]; do
        if curl -sf "http://localhost:$check_port" > /dev/null 2>&1; then
            print_success "$service_name 启动成功 (PID: $pid)"
            return 0
        fi
        sleep 2
        wait_count=$((wait_count + 1))
        echo -n "."
    done
    
    print_error "$service_name 启动失败或超时"
    return 1
}

# 主函数
main() {
    echo "=========================================="
    echo "🚀 磐石数据合规助手启动"
    echo "=========================================="
    echo "集成VLLM本地模型的智能合规分析系统"
    echo "=========================================="

    # 检查当前目录
    if [ ! -f "package.json" ] && [ ! -f "frontend/package.json" ]; then
        print_error "请在项目根目录下运行此脚本"
        exit 1
    fi

    # 1. 检查VLLM服务状态
    print_status "检查VLLM模型服务状态..."
    
    if ! check_service "VLLM主模型服务" "8001" "http://localhost:8001/v1/models"; then
        print_warning "VLLM主模型服务未运行，请先启动VLLM服务"
        echo "启动命令示例："
        echo "  ./deployment/scripts/restart-vllm-optimized.sh"
        echo "  或者手动启动："
        echo "  vllm serve '/path/to/model' --port 8001 --api-key 123456 --served-model-name vllm"
        read -p "是否继续启动其他服务? (y/n): " continue_without_vllm
        if [ "$continue_without_vllm" != "y" ]; then
            exit 1
        fi
    fi

    # 2. 启动后端API服务
    print_status "启动后端API服务..."
    
    if ! check_service "后端API服务" "8888" "http://localhost:8888/health"; then
        # 复制环境配置文件
        if [ ! -f "services/main-app/.env" ]; then
            print_status "复制VLLM环境配置..."
            cp deployment/configs/env-ubuntu-vllm.env services/main-app/.env
        fi
        
        # 启动后端服务
        cd services/main-app
        if [ ! -d "venv" ]; then
            print_status "创建Python虚拟环境..."
            python3 -m venv venv
            source venv/bin/activate
            pip install -r requirements.txt
        else
            source venv/bin/activate
        fi
        
        # 启动API服务
        print_status "启动FastAPI服务..."
        nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8888 > ../../logs/api.log 2>&1 &
        API_PID=$!
        echo $API_PID > ../../logs/api.pid
        
        cd ../..
        
        # 等待API服务启动
        sleep 5
        if check_service "后端API服务" "8888" "http://localhost:8888/health"; then
            print_success "后端API服务启动成功 (PID: $API_PID)"
        else
            print_error "后端API服务启动失败"
            exit 1
        fi
    fi

    # 3. 启动前端服务
    print_status "启动前端服务..."
    
    if ! check_service "前端服务" "5173" "http://localhost:5173"; then
        cd frontend
        
        # 安装依赖
        if [ ! -d "node_modules" ]; then
            print_status "安装前端依赖..."
            npm install
        fi
        
        # 设置环境变量并启动开发服务器
        print_status "启动前端开发服务器..."
        export VITE_API_BASE_URL="http://localhost:8888/api/v1"
        nohup npm run dev > ../logs/frontend.log 2>&1 &
        FRONTEND_PID=$!
        echo $FRONTEND_PID > ../logs/frontend.pid
        
        cd ..
        
        # 等待前端服务启动
        sleep 10
        if check_service "前端服务" "5173" "http://localhost:5173"; then
            print_success "前端服务启动成功 (PID: $FRONTEND_PID)"
        else
            print_error "前端服务启动失败"
            exit 1
        fi
    fi

    # 4. 最终状态检查
    echo ""
    echo "=========================================="
    echo "🎉 服务状态检查"
    echo "=========================================="
    
    check_service "VLLM主模型服务" "8001" "http://localhost:8001/v1/models" || true
    check_service "后端API服务" "8888" "http://localhost:8888/health"
    check_service "前端服务" "5173" "http://localhost:5173"
    
    echo ""
    echo "=========================================="
    echo "✅ 磐石数据合规助手启动完成"
    echo "=========================================="
    echo ""
    echo "🌐 访问地址: http://localhost:5173"
    echo "📊 API文档: http://localhost:8888/docs"
    echo "🔧 健康检查: http://localhost:8888/health"
    echo ""
    echo "📝 日志文件:"
    echo "  - 后端API: logs/api.log"
    echo "  - 前端: logs/frontend.log"
    echo ""
    echo "🛑 停止服务: ./stop-all.sh"
    echo ""
    
    # 测试API连接
    print_status "测试API连接..."
    if curl -sf "http://localhost:8888/api/v1/test/services-status" > /dev/null 2>&1; then
        print_success "API连接正常"
    else
        print_warning "API连接测试失败，请检查服务状态"
    fi
    
    print_success "🎯 现在可以开始使用基于VLLM的磐石合规助手了！"
    
    # 可选：自动打开浏览器
    read -p "是否自动打开浏览器? (y/n): " open_browser
    if [ "$open_browser" = "y" ]; then
        if command -v xdg-open > /dev/null; then
            xdg-open http://localhost:5173
        elif command -v open > /dev/null; then
            open http://localhost:5173
        else
            print_status "请手动打开浏览器访问 http://localhost:5173"
        fi
    fi
}

# 创建日志目录
mkdir -p logs

# 运行主函数
main "$@"
=======
# Function to wait for service
wait_for_service() {
    local url=$1
    local name=$2
    local max_attempts=60
    local attempt=0
    
    print_status "等待 $name 启动..."
    while [ $attempt -lt $max_attempts ]; do
        if curl -s "$url" > /dev/null 2>&1; then
            print_success "$name 已就绪！"
            return 0
        fi
        sleep 1
        attempt=$((attempt + 1))
        if [ $((attempt % 5)) -eq 0 ]; then
            echo -n "."
        fi
    done
    echo
    print_error "$name 启动超时（等待了 ${max_attempts} 秒）"
    return 1
}

# Function to check LLM service
check_llm_service() {
    print_section "检查本地LLM服务"
    
    if check_port $LLM_PORT; then
        print_status "检测到LLM服务运行在端口 $LLM_PORT"
        
        # 测试LLM服务是否可用
        if curl -s "http://localhost:$LLM_PORT/health" > /dev/null 2>&1 || \
           curl -s "http://localhost:$LLM_PORT/v1/models" > /dev/null 2>&1; then
            print_success "本地LLM服务（DeepSeek-R1-0528-Qwen3-8B）已就绪"
            return 0
        else
            print_warning "端口 $LLM_PORT 被占用，但服务可能未就绪"
            print_warning "请确保vLLM服务正在运行：http://localhost:$LLM_PORT"
            return 1
        fi
    else
        print_error "本地LLM服务未运行！"
        print_error "请先启动vLLM服务（端口 $LLM_PORT）"
        print_error "LLM服务地址应为: http://localhost:$LLM_PORT/v1"
        print_error "模型: DeepSeek-R1-0528-Qwen3-8B"
        return 1
    fi
}

# Function to start backend
start_backend() {
    print_section "启动后端服务"
    
    if check_port $BACKEND_PORT; then
        print_warning "后端服务已在端口 $BACKEND_PORT 运行"
        return 0
    fi
    
    cd "$PROJECT_ROOT/services/main-app"
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        print_status "创建Python虚拟环境..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies if needed
    if [ ! -f ".deps_installed" ]; then
        print_status "安装后端依赖..."
        pip install -q -r requirements.txt 2>&1 | grep -v "Requirement already satisfied" || true
        touch .deps_installed
    fi
    
    # Set environment variables for LLM connection
    export LLM_PROVIDER=openai
    export LLM_BASE_URL=http://localhost:$LLM_PORT/v1
    export LLM_MODEL=vllm
    export LLM_API_KEY=123456
    export LLM_TEMPERATURE=0.7
    export LLM_MAX_TOKENS=4096
    export LLM_TIMEOUT=600
    
    print_status "启动FastAPI后端服务（端口 $BACKEND_PORT）..."
    print_status "LLM配置: $LLM_BASE_URL, 模型: $LLM_MODEL"
    
    # Start backend in background
    nohup uvicorn app.main:app \
        --host 0.0.0.0 \
        --port $BACKEND_PORT \
        --reload \
        > "$LOG_DIR/backend.log" 2>&1 &
    
    BACKEND_PID=$!
    echo $BACKEND_PID > "$PID_DIR/backend.pid"
    
    cd "$PROJECT_ROOT"
    
    # Wait for backend to be ready
    if wait_for_service "http://localhost:$BACKEND_PORT/health" "后端服务"; then
        # Wait a bit more for LLM service initialization
        print_status "等待后端初始化LLM连接..."
        sleep 5
        
        # Check if LLM service is connected
        print_status "检查后端LLM连接状态..."
        LLM_HEALTH=$(curl -s "http://localhost:$BACKEND_PORT/health" 2>/dev/null || echo "")
        if echo "$LLM_HEALTH" | grep -q "llm" || echo "$LLM_HEALTH" | grep -q "healthy"; then
            print_success "后端已成功连接到本地LLM服务！"
        else
            print_warning "后端已启动，但LLM连接状态未知"
            print_warning "请检查日志: $LOG_DIR/backend.log"
        fi
    else
        print_error "后端启动失败，请检查日志: $LOG_DIR/backend.log"
        return 1
    fi
}

# Function to start frontend
start_frontend() {
    print_section "启动前端服务"
    
    if check_port $FRONTEND_PORT; then
        print_warning "前端服务已在端口 $FRONTEND_PORT 运行"
        return 0
    fi
    
    cd "$PROJECT_ROOT/frontend"
    
    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        print_status "安装前端依赖..."
        npm install
    fi
    
    print_status "启动前端开发服务器（端口 $FRONTEND_PORT）..."
    
    # Start frontend in background
    nohup npm run dev > "$LOG_DIR/frontend.log" 2>&1 &
    
    FRONTEND_PID=$!
    echo $FRONTEND_PID > "$PID_DIR/frontend.pid"
    
    cd "$PROJECT_ROOT"
    
    # Wait for frontend to be ready
    if wait_for_service "http://localhost:$FRONTEND_PORT" "前端服务"; then
        print_success "前端服务已启动！"
        
        # Open browser to login page
        print_status "正在打开浏览器到登录页面..."
        sleep 2  # Give frontend a moment to fully initialize
        
        # Detect OS and open browser
        if [[ "$OSTYPE" == "darwin"* ]]; then
            # macOS
            open "http://localhost:$FRONTEND_PORT/login" 2>/dev/null || true
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            # Linux
            if command -v xdg-open > /dev/null; then
                xdg-open "http://localhost:$FRONTEND_PORT/login" 2>/dev/null || true
            elif command -v gnome-open > /dev/null; then
                gnome-open "http://localhost:$FRONTEND_PORT/login" 2>/dev/null || true
            else
                print_warning "无法自动打开浏览器，请手动访问: http://localhost:$FRONTEND_PORT/login"
            fi
        elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
            # Windows
            start "http://localhost:$FRONTEND_PORT/login" 2>/dev/null || true
        else
            print_warning "无法自动打开浏览器，请手动访问: http://localhost:$FRONTEND_PORT/login"
        fi
    else
        print_error "前端启动失败，请检查日志: $LOG_DIR/frontend.log"
        return 1
    fi
}

# Function to cleanup
cleanup() {
    print_section "清理现有进程"
    
    kill_port $BACKEND_PORT "后端服务"
    kill_port $FRONTEND_PORT "前端服务"
    
    # Clean up PID files
    rm -f "$PID_DIR"/*.pid 2>/dev/null || true
    
    print_success "清理完成"
}

# Function to show status
show_status() {
    print_section "🚀 系统启动完成！"
    
    echo
    echo -e "${CYAN}📋 服务地址:${NC}"
    echo -e "  ${GREEN}•${NC} 前端登录页面:    http://localhost:$FRONTEND_PORT/login"
    echo -e "  ${GREEN}•${NC} 前端主页:         http://localhost:$FRONTEND_PORT"
    echo -e "  ${GREEN}•${NC} 后端API:          http://localhost:$BACKEND_PORT"
    echo -e "  ${GREEN}•${NC} API文档:          http://localhost:$BACKEND_PORT/api/docs"
    echo -e "  ${GREEN}•${NC} 健康检查:         http://localhost:$BACKEND_PORT/health"
    echo -e "  ${GREEN}•${NC} 本地LLM服务:     http://localhost:$LLM_PORT/v1"
    
    echo
    echo -e "${CYAN}📁 日志文件:${NC}"
    echo -e "  ${GREEN}•${NC} 后端日志:  $LOG_DIR/backend.log"
    echo -e "  ${GREEN}•${NC} 前端日志:  $LOG_DIR/frontend.log"
    
    echo
    echo -e "${CYAN}🎯 快速操作:${NC}"
    echo -e "  ${GREEN}•${NC} 查看后端日志: tail -f $LOG_DIR/backend.log"
    echo -e "  ${GREEN}•${NC} 查看前端日志: tail -f $LOG_DIR/frontend.log"
    echo -e "  ${GREEN}•${NC} 停止服务:     ./stop-compliance-assistant.sh (如果存在)"
    
    echo
    echo -e "${YELLOW}💡 提示:${NC}"
    echo -e "  ${GREEN}•${NC} 确保本地LLM服务（vLLM）正在运行在端口 $LLM_PORT"
    echo -e "  ${GREEN}•${NC} 模型: DeepSeek-R1-0528-Qwen3-8B"
    echo -e "  ${GREEN}•${NC} 后端会自动连接到本地LLM服务"
    echo -e "  ${GREEN}•${NC} 如果浏览器未自动打开，请手动访问登录页面"
    
    echo
    echo -e "${MAGENTA}========================================${NC}"
}

# Main execution
main() {
    clear
    echo -e "${CYAN}"
    echo "╔══════════════════════════════════════════════════╗"
    echo "║      数据合规分析助手 - 启动脚本                ║"
    echo "║      Data Compliance Assistant Startup          ║"
    echo "╚══════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    # Step 1: Cleanup
    cleanup
    
    # Step 2: Check LLM service
    if ! check_llm_service; then
        print_error "本地LLM服务未运行，无法继续启动"
        print_error "请先启动vLLM服务，然后重新运行此脚本"
        exit 1
    fi
    
    # Step 3: Start backend
    if ! start_backend; then
        print_error "后端启动失败"
        exit 1
    fi
    
    # Step 4: Start frontend
    if ! start_frontend; then
        print_error "前端启动失败"
        exit 1
    fi
    
    # Step 5: Show status
    show_status
}

# Run main function
main

>>>>>>> archive
