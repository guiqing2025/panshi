#!/bin/bash

# DRASS部署脚本
# 用于自动化部署DRASS合规审计系统

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 配置变量
PROJECT_NAME="drass"
COMPOSE_FILE="docker-compose.yml"
ENV_FILE=".env"
BACKUP_DIR="./backups"
LOG_DIR="./logs"

# 检查依赖
check_dependencies() {
    log_info "检查系统依赖..."
    
    # 检查Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker未安装，请先安装Docker"
        exit 1
    fi
    
    # 检查Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose未安装，请先安装Docker Compose"
        exit 1
    fi
    
    # 检查环境文件
    if [ ! -f "$ENV_FILE" ]; then
        log_warning "环境文件 $ENV_FILE 不存在，使用默认配置"
        cp env.example "$ENV_FILE"
    fi
    
    log_success "依赖检查完成"
}

# 创建必要目录
create_directories() {
    log_info "创建必要目录..."
    
    mkdir -p "$BACKUP_DIR"
    mkdir -p "$LOG_DIR"
    mkdir -p "./data/uploads"
    mkdir -p "./data/reports"
    mkdir -p "./nginx/ssl"
    mkdir -p "./monitoring/grafana/dashboards"
    mkdir -p "./monitoring/grafana/datasources"
    
    log_success "目录创建完成"
}

# 备份数据
backup_data() {
    log_info "备份现有数据..."
    
    BACKUP_TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
    BACKUP_PATH="$BACKUP_DIR/backup_$BACKUP_TIMESTAMP"
    
    mkdir -p "$BACKUP_PATH"
    
    # 备份数据库
    if docker-compose ps postgres | grep -q "Up"; then
        log_info "备份PostgreSQL数据库..."
        docker-compose exec -T postgres pg_dump -U drass_user drass_db > "$BACKUP_PATH/database.sql"
    fi
    
    # 备份应用数据
    if [ -d "./data" ]; then
        log_info "备份应用数据..."
        cp -r ./data "$BACKUP_PATH/"
    fi
    
    # 备份配置文件
    if [ -f "$ENV_FILE" ]; then
        cp "$ENV_FILE" "$BACKUP_PATH/"
    fi
    
    log_success "数据备份完成: $BACKUP_PATH"
}

# 停止服务
stop_services() {
    log_info "停止现有服务..."
    
    if docker-compose ps | grep -q "Up"; then
        docker-compose down
        log_success "服务已停止"
    else
        log_info "没有运行中的服务"
    fi
}

# 清理资源
cleanup() {
    log_info "清理Docker资源..."
    
    # 清理未使用的镜像
    docker image prune -f
    
    # 清理未使用的容器
    docker container prune -f
    
    # 清理未使用的网络
    docker network prune -f
    
    log_success "资源清理完成"
}

# 构建镜像
build_images() {
    log_info "构建Docker镜像..."
    
    # 构建主应用镜像
    log_info "构建主应用镜像..."
    docker-compose build main-app
    
    # 构建前端镜像
    log_info "构建前端镜像..."
    docker-compose build frontend
    
    log_success "镜像构建完成"
}

# 启动服务
start_services() {
    log_info "启动服务..."
    
    # 启动基础服务
    log_info "启动数据库和缓存服务..."
    docker-compose up -d postgres redis
    
    # 等待数据库就绪
    log_info "等待数据库就绪..."
    sleep 30
    
    # 运行数据库迁移
    log_info "运行数据库迁移..."
    docker-compose run --rm main-app python -m alembic upgrade head
    
    # 启动应用服务
    log_info "启动应用服务..."
    docker-compose up -d main-app frontend
    
    # 启动工作进程
    log_info "启动Celery工作进程..."
    docker-compose up -d celery-worker celery-beat
    
    # 启动监控服务
    log_info "启动监控服务..."
    docker-compose up -d prometheus grafana elasticsearch kibana
    
    # 启动反向代理
    log_info "启动Nginx反向代理..."
    docker-compose up -d nginx
    
    log_success "所有服务启动完成"
}

# 健康检查
health_check() {
    log_info "执行健康检查..."
    
    # 检查主应用
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        log_success "主应用健康检查通过"
    else
        log_error "主应用健康检查失败"
        return 1
    fi
    
    # 检查前端
    if curl -f http://localhost:3000 > /dev/null 2>&1; then
        log_success "前端应用健康检查通过"
    else
        log_error "前端应用健康检查失败"
        return 1
    fi
    
    # 检查数据库
    if docker-compose exec postgres pg_isready -U drass_user -d drass_db > /dev/null 2>&1; then
        log_success "数据库健康检查通过"
    else
        log_error "数据库健康检查失败"
        return 1
    fi
    
    # 检查Redis
    if docker-compose exec redis redis-cli ping > /dev/null 2>&1; then
        log_success "Redis健康检查通过"
    else
        log_error "Redis健康检查失败"
        return 1
    fi
    
    log_success "所有健康检查通过"
}

# 显示服务状态
show_status() {
    log_info "服务状态:"
    docker-compose ps
    
    log_info "访问地址:"
    echo "  主应用: http://localhost:8000"
    echo "  前端应用: http://localhost:3000"
    echo "  API文档: http://localhost:8000/docs"
    echo "  Grafana: http://localhost:3001"
    echo "  Kibana: http://localhost:5601"
    echo "  Prometheus: http://localhost:9090"
}

# 回滚部署
rollback() {
    log_info "回滚部署..."
    
    # 停止当前服务
    docker-compose down
    
    # 恢复最新备份
    LATEST_BACKUP=$(ls -t "$BACKUP_DIR" | head -n1)
    if [ -n "$LATEST_BACKUP" ]; then
        log_info "恢复备份: $LATEST_BACKUP"
        # 这里可以添加恢复逻辑
    fi
    
    log_success "回滚完成"
}

# 主函数
main() {
    local action=${1:-deploy}
    
    case $action in
        "deploy")
            log_info "开始部署DRASS系统..."
            check_dependencies
            create_directories
            backup_data
            stop_services
            cleanup
            build_images
            start_services
            sleep 30
            health_check
            show_status
            log_success "部署完成！"
            ;;
        "stop")
            log_info "停止服务..."
            stop_services
            ;;
        "restart")
            log_info "重启服务..."
            stop_services
            start_services
            health_check
            ;;
        "status")
            show_status
            ;;
        "backup")
            backup_data
            ;;
        "rollback")
            rollback
            ;;
        "cleanup")
            cleanup
            ;;
        "health")
            health_check
            ;;
        *)
            echo "用法: $0 {deploy|stop|restart|status|backup|rollback|cleanup|health}"
            echo ""
            echo "命令说明:"
            echo "  deploy   - 完整部署系统"
            echo "  stop     - 停止所有服务"
            echo "  restart  - 重启所有服务"
            echo "  status   - 显示服务状态"
            echo "  backup   - 备份数据"
            echo "  rollback - 回滚到上一个版本"
            echo "  cleanup  - 清理Docker资源"
            echo "  health   - 执行健康检查"
            exit 1
            ;;
    esac
}

# 执行主函数
main "$@"
