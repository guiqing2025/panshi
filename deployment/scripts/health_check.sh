#!/bin/bash
# RAG系统健康检查脚本

PROJECT_ROOT="/home/qwkj/drass"
LOG_FILE="$PROJECT_ROOT/logs/health_check.log"

log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

check_service() {
    local service_name="$1"
    local url="$2"
    local expected_status="$3"
    
    if curl -s -o /dev/null -w "%{http_code}" "$url" | grep -q "$expected_status"; then
        log_message "✅ $service_name: 健康"
        return 0
    else
        log_message "❌ $service_name: 不健康"
        return 1
    fi
}

log_message "开始健康检查..."

# 检查各个服务
services=(
    "VLLM服务:http://localhost:8001/v1/models:200"
    "嵌入服务:http://localhost:8010/v1/models:200"
    "重排序服务:http://localhost:8012/v1/models:200"
    "ChromaDB服务:http://localhost:8005/api/v1/heartbeat:200"
    "后端API:http://localhost:8888/health:200"
)

healthy_count=0
total_count=${#services[@]}

for service_info in "${services[@]}"; do
    IFS=':' read -r name url expected <<< "$service_info"
    if check_service "$name" "$url" "$expected"; then
        ((healthy_count++))
    fi
done

log_message "健康检查完成: $healthy_count/$total_count 服务健康"

# 如果所有服务都健康，返回0，否则返回1
if [ $healthy_count -eq $total_count ]; then
    exit 0
else
    exit 1
fi
