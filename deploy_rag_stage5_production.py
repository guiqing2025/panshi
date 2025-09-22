#!/usr/bin/env python3
"""
RAG第五阶段 - 生产环境部署脚本
配置生产环境部署、监控系统、日志系统、备份恢复
"""

import os
import json
import shutil
import subprocess
import time
from pathlib import Path

class RAGProductionDeployer:
    """RAG生产环境部署器"""
    
    def __init__(self, project_root: str = "/home/qwkj/drass"):
        self.project_root = Path(project_root)
        self.deployment_dir = self.project_root / "deployment"
        self.config_dir = self.deployment_dir / "configs"
        self.scripts_dir = self.deployment_dir / "scripts"
        self.monitoring_dir = self.deployment_dir / "monitoring"
        self.backup_dir = self.deployment_dir / "backup"
        
    def create_directories(self):
        """创建部署目录结构"""
        print("📁 创建部署目录结构...")
        
        directories = [
            self.deployment_dir,
            self.config_dir,
            self.scripts_dir,
            self.monitoring_dir,
            self.backup_dir
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"  ✅ 创建目录: {directory}")
    
    def create_production_config(self):
        """创建生产环境配置"""
        print("⚙️ 创建生产环境配置...")
        
        # 生产环境配置
        production_config = {
            "environment": "production",
            "debug": False,
            "log_level": "INFO",
            "services": {
                "vllm": {
                    "host": "localhost",
                    "port": 8001,
                    "api_key": "123456",
                    "model": "DeepSeek-R1-0528-Qwen3-8B",
                    "max_tokens": 2048,
                    "temperature": 0.7
                },
                "embedding": {
                    "host": "localhost",
                    "port": 8010,
                    "api_key": "123456",
                    "model": "Qwen3-Embedding-8B",
                    "max_tokens": 8096
                },
                "reranking": {
                    "host": "localhost",
                    "port": 8012,
                    "api_key": "123456",
                    "model": "Qwen3-Reranker-8B"
                },
                "chromadb": {
                    "host": "localhost",
                    "port": 8005,
                    "persist_directory": "/home/qwkj/drass/data/chromadb"
                },
                "backend": {
                    "host": "0.0.0.0",
                    "port": 8888,
                    "workers": 4,
                    "reload": False
                }
            },
            "database": {
                "type": "sqlite",
                "path": "/home/qwkj/drass/data/database.db"
            },
            "vector_store": {
                "type": "chroma",
                "collection_name": "compliance_documents",
                "persist_directory": "/home/qwkj/drass/data/chromadb"
            },
            "security": {
                "secret_key": "your-secret-key-here",
                "access_token_expire_minutes": 30,
                "cors_origins": ["http://localhost:5173", "https://yourdomain.com"]
            },
            "monitoring": {
                "enabled": True,
                "metrics_interval": 60,
                "log_retention_days": 30,
                "alert_thresholds": {
                    "response_time": 5.0,
                    "error_rate": 0.05,
                    "memory_usage": 0.8
                }
            }
        }
        
        config_file = self.config_dir / "production.json"
        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(production_config, f, ensure_ascii=False, indent=2)
        
        print(f"  ✅ 创建生产配置: {config_file}")
    
    def create_startup_scripts(self):
        """创建启动脚本"""
        print("🚀 创建启动脚本...")
        
        # 主启动脚本
        startup_script = """#!/bin/bash
# RAG系统生产环境启动脚本

set -e

PROJECT_ROOT="/home/qwkj/drass"
CONFIG_FILE="$PROJECT_ROOT/deployment/configs/production.json"
LOG_DIR="$PROJECT_ROOT/logs"
PID_DIR="$PROJECT_ROOT/pids"

# 创建必要目录
mkdir -p "$LOG_DIR" "$PID_DIR"

# 激活虚拟环境
source "$PROJECT_ROOT/venv/bin/activate"

# 启动VLLM服务
echo "启动VLLM服务..."
cd "$PROJECT_ROOT"
nohup python -m vllm.entrypoints.openai.api_server \\
    --model /home/qwkj/.cache/modelscope/hub/models/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B \\
    --port 8001 --dtype float16 --tensor-parallel-size 2 \\
    --block-size 32 --max-num-seqs 64 --max-model-len 12288 \\
    --gpu_memory_utilization=0.45 --api_key 123456 \\
    --served-model-name vllm > "$LOG_DIR/vllm.log" 2>&1 &
echo $! > "$PID_DIR/vllm.pid"

# 启动嵌入服务
echo "启动嵌入服务..."
nohup python -m vllm.entrypoints.openai.api_server \\
    --model /home/qwkj/.cache/modelscope/hub/models/Qwen/Qwen3-Embedding-8B \\
    --tensor-parallel-size 2 --max-model-len 8096 \\
    --gpu-memory-utilization 0.3 --port 8010 --host 0.0.0.0 \\
    --served-model-name Qwen3-Embedding-8B --task embed \\
    --api-key 123456 > "$LOG_DIR/embedding.log" 2>&1 &
echo $! > "$PID_DIR/embedding.pid"

# 启动重排序服务
echo "启动重排序服务..."
nohup python -m vllm.entrypoints.openai.api_server \\
    --model /home/qwkj/Qwen3-Reranker-8B --tensor-parallel-size 2 \\
    --max_model_len=8096 --gpu_memory_utilization=0.3 \\
    --port 8012 --host 0.0.0.0 --served-model-name Qwen3-Reranker-8B \\
    --task embed --api_key 123456 > "$LOG_DIR/reranking.log" 2>&1 &
echo $! > "$PID_DIR/reranking.pid"

# 启动ChromaDB服务
echo "启动ChromaDB服务..."
nohup chroma run --path /home/qwkj/drass/data/chromadb \\
    --port 8005 --host 0.0.0.0 > "$LOG_DIR/chromadb.log" 2>&1 &
echo $! > "$PID_DIR/chromadb.pid"

# 等待服务启动
echo "等待服务启动..."
sleep 10

# 启动后端API服务
echo "启动后端API服务..."
cd "$PROJECT_ROOT/services/main-app"
nohup uvicorn app.main:app --host 0.0.0.0 --port 8888 \\
    --workers 4 > "$LOG_DIR/backend.log" 2>&1 &
echo $! > "$PID_DIR/backend.pid"

# 启动监控服务
echo "启动监控服务..."
cd "$PROJECT_ROOT"
nohup python deployment/scripts/monitoring_service.py \\
    --config "$CONFIG_FILE" > "$LOG_DIR/monitoring.log" 2>&1 &
echo $! > "$PID_DIR/monitoring.pid"

echo "所有服务启动完成！"
echo "VLLM服务: http://localhost:8001"
echo "嵌入服务: http://localhost:8010"
echo "重排序服务: http://localhost:8012"
echo "ChromaDB服务: http://localhost:8005"
echo "后端API: http://localhost:8888"
"""
        
        startup_file = self.scripts_dir / "start_production.sh"
        with open(startup_file, "w", encoding="utf-8") as f:
            f.write(startup_script)
        os.chmod(startup_file, 0o755)
        print(f"  ✅ 创建启动脚本: {startup_file}")
        
        # 停止脚本
        stop_script = """#!/bin/bash
# RAG系统生产环境停止脚本

PROJECT_ROOT="/home/qwkj/drass"
PID_DIR="$PROJECT_ROOT/pids"

echo "停止RAG系统服务..."

# 停止所有服务
for service in monitoring backend chromadb reranking embedding vllm; do
    PID_FILE="$PID_DIR/$service.pid"
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "停止 $service 服务 (PID: $PID)..."
            kill "$PID"
            rm -f "$PID_FILE"
        else
            echo "$service 服务未运行"
            rm -f "$PID_FILE"
        fi
    else
        echo "$service 服务PID文件不存在"
    fi
done

echo "所有服务已停止"
"""
        
        stop_file = self.scripts_dir / "stop_production.sh"
        with open(stop_file, "w", encoding="utf-8") as f:
            f.write(stop_script)
        os.chmod(stop_file, 0o755)
        print(f"  ✅ 创建停止脚本: {stop_file}")
    
    def create_monitoring_config(self):
        """创建监控配置"""
        print("📊 创建监控配置...")
        
        # Prometheus配置
        prometheus_config = """
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "rag_rules.yml"

scrape_configs:
  - job_name: 'rag-backend'
    static_configs:
      - targets: ['localhost:8888']
    metrics_path: '/metrics'
    scrape_interval: 30s

  - job_name: 'rag-vllm'
    static_configs:
      - targets: ['localhost:8001']
    metrics_path: '/metrics'
    scrape_interval: 30s

  - job_name: 'rag-embedding'
    static_configs:
      - targets: ['localhost:8010']
    metrics_path: '/metrics'
    scrape_interval: 30s

  - job_name: 'rag-reranking'
    static_configs:
      - targets: ['localhost:8012']
    metrics_path: '/metrics'
    scrape_interval: 30s

  - job_name: 'rag-chromadb'
    static_configs:
      - targets: ['localhost:8005']
    metrics_path: '/metrics'
    scrape_interval: 30s
"""
        
        prometheus_file = self.monitoring_dir / "prometheus.yml"
        with open(prometheus_file, "w", encoding="utf-8") as f:
            f.write(prometheus_config)
        print(f"  ✅ 创建Prometheus配置: {prometheus_file}")
        
        # Grafana仪表盘配置
        grafana_dashboard = {
            "dashboard": {
                "title": "RAG系统监控仪表盘",
                "panels": [
                    {
                        "title": "API响应时间",
                        "type": "graph",
                        "targets": [
                            {
                                "expr": "rag_api_response_time_seconds",
                                "legendFormat": "响应时间"
                            }
                        ]
                    },
                    {
                        "title": "请求数量",
                        "type": "graph",
                        "targets": [
                            {
                                "expr": "rag_api_requests_total",
                                "legendFormat": "总请求数"
                            }
                        ]
                    },
                    {
                        "title": "错误率",
                        "type": "graph",
                        "targets": [
                            {
                                "expr": "rag_api_errors_total / rag_api_requests_total * 100",
                                "legendFormat": "错误率%"
                            }
                        ]
                    },
                    {
                        "title": "内存使用率",
                        "type": "graph",
                        "targets": [
                            {
                                "expr": "rag_memory_usage_percent",
                                "legendFormat": "内存使用率%"
                            }
                        ]
                    }
                ]
            }
        }
        
        grafana_file = self.monitoring_dir / "grafana_dashboard.json"
        with open(grafana_file, "w", encoding="utf-8") as f:
            json.dump(grafana_dashboard, f, ensure_ascii=False, indent=2)
        print(f"  ✅ 创建Grafana仪表盘: {grafana_file}")
    
    def create_backup_scripts(self):
        """创建备份脚本"""
        print("💾 创建备份脚本...")
        
        backup_script = """#!/bin/bash
# RAG系统数据备份脚本

set -e

PROJECT_ROOT="/home/qwkj/drass"
BACKUP_DIR="$PROJECT_ROOT/deployment/backup"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_NAME="rag_backup_$TIMESTAMP"

echo "开始备份RAG系统数据..."

# 创建备份目录
mkdir -p "$BACKUP_DIR/$BACKUP_NAME"

# 备份数据库
echo "备份数据库..."
if [ -f "$PROJECT_ROOT/data/database.db" ]; then
    cp "$PROJECT_ROOT/data/database.db" "$BACKUP_DIR/$BACKUP_NAME/"
fi

# 备份向量数据库
echo "备份向量数据库..."
if [ -d "$PROJECT_ROOT/data/chromadb" ]; then
    cp -r "$PROJECT_ROOT/data/chromadb" "$BACKUP_DIR/$BACKUP_NAME/"
fi

# 备份上传文档
echo "备份上传文档..."
if [ -d "$PROJECT_ROOT/data/uploads" ]; then
    cp -r "$PROJECT_ROOT/data/uploads" "$BACKUP_DIR/$BACKUP_NAME/"
fi

# 备份配置文件
echo "备份配置文件..."
if [ -d "$PROJECT_ROOT/deployment/configs" ]; then
    cp -r "$PROJECT_ROOT/deployment/configs" "$BACKUP_DIR/$BACKUP_NAME/"
fi

# 备份日志文件
echo "备份日志文件..."
if [ -d "$PROJECT_ROOT/logs" ]; then
    cp -r "$PROJECT_ROOT/logs" "$BACKUP_DIR/$BACKUP_NAME/"
fi

# 创建备份信息文件
cat > "$BACKUP_DIR/$BACKUP_NAME/backup_info.txt" << EOF
备份时间: $(date)
备份类型: 完整备份
备份内容: 数据库、向量数据库、上传文档、配置文件、日志文件
系统版本: RAG Stage 5
EOF

# 压缩备份
echo "压缩备份文件..."
cd "$BACKUP_DIR"
tar -czf "${BACKUP_NAME}.tar.gz" "$BACKUP_NAME"
rm -rf "$BACKUP_NAME"

echo "备份完成: $BACKUP_DIR/${BACKUP_NAME}.tar.gz"

# 清理旧备份（保留最近7天）
echo "清理旧备份..."
find "$BACKUP_DIR" -name "rag_backup_*.tar.gz" -mtime +7 -delete

echo "备份任务完成"
"""
        
        backup_file = self.scripts_dir / "backup_data.sh"
        with open(backup_file, "w", encoding="utf-8") as f:
            f.write(backup_script)
        os.chmod(backup_file, 0o755)
        print(f"  ✅ 创建备份脚本: {backup_file}")
        
        # 恢复脚本
        restore_script = """#!/bin/bash
# RAG系统数据恢复脚本

set -e

PROJECT_ROOT="/home/qwkj/drass"
BACKUP_DIR="$PROJECT_ROOT/deployment/backup"

if [ $# -eq 0 ]; then
    echo "用法: $0 <备份文件名>"
    echo "可用备份:"
    ls -la "$BACKUP_DIR"/*.tar.gz 2>/dev/null || echo "没有找到备份文件"
    exit 1
fi

BACKUP_FILE="$1"
if [ ! -f "$BACKUP_FILE" ]; then
    echo "错误: 备份文件不存在: $BACKUP_FILE"
    exit 1
fi

echo "警告: 此操作将覆盖当前数据！"
read -p "确认继续? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "操作已取消"
    exit 1
fi

echo "停止RAG系统服务..."
"$PROJECT_ROOT/deployment/scripts/stop_production.sh"

echo "恢复数据从: $BACKUP_FILE"

# 解压备份
TEMP_DIR=$(mktemp -d)
tar -xzf "$BACKUP_FILE" -C "$TEMP_DIR"
BACKUP_NAME=$(basename "$BACKUP_FILE" .tar.gz)

# 恢复数据
echo "恢复数据库..."
if [ -f "$TEMP_DIR/$BACKUP_NAME/database.db" ]; then
    cp "$TEMP_DIR/$BACKUP_NAME/database.db" "$PROJECT_ROOT/data/"
fi

echo "恢复向量数据库..."
if [ -d "$TEMP_DIR/$BACKUP_NAME/chromadb" ]; then
    rm -rf "$PROJECT_ROOT/data/chromadb"
    cp -r "$TEMP_DIR/$BACKUP_NAME/chromadb" "$PROJECT_ROOT/data/"
fi

echo "恢复上传文档..."
if [ -d "$TEMP_DIR/$BACKUP_NAME/uploads" ]; then
    rm -rf "$PROJECT_ROOT/data/uploads"
    cp -r "$TEMP_DIR/$BACKUP_NAME/uploads" "$PROJECT_ROOT/data/"
fi

echo "恢复配置文件..."
if [ -d "$TEMP_DIR/$BACKUP_NAME/configs" ]; then
    cp -r "$TEMP_DIR/$BACKUP_NAME/configs"/* "$PROJECT_ROOT/deployment/configs/"
fi

echo "恢复日志文件..."
if [ -d "$TEMP_DIR/$BACKUP_NAME/logs" ]; then
    cp -r "$TEMP_DIR/$BACKUP_NAME/logs"/* "$PROJECT_ROOT/logs/"
fi

# 清理临时文件
rm -rf "$TEMP_DIR"

echo "数据恢复完成"
echo "启动RAG系统服务..."
"$PROJECT_ROOT/deployment/scripts/start_production.sh"
"""
        
        restore_file = self.scripts_dir / "restore_data.sh"
        with open(restore_file, "w", encoding="utf-8") as f:
            f.write(restore_script)
        os.chmod(restore_file, 0o755)
        print(f"  ✅ 创建恢复脚本: {restore_file}")
    
    def create_health_check_script(self):
        """创建健康检查脚本"""
        print("🏥 创建健康检查脚本...")
        
        health_check_script = """#!/bin/bash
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
"""
        
        health_check_file = self.scripts_dir / "health_check.sh"
        with open(health_check_file, "w", encoding="utf-8") as f:
            f.write(health_check_script)
        os.chmod(health_check_file, 0o755)
        print(f"  ✅ 创建健康检查脚本: {health_check_file}")
    
    def create_docker_config(self):
        """创建Docker配置"""
        print("🐳 创建Docker配置...")
        
        # Docker Compose配置
        docker_compose = """
version: '3.8'

services:
  vllm:
    build: .
    ports:
      - "8001:8001"
    environment:
      - MODEL_PATH=/models/DeepSeek-R1-0528-Qwen3-8B
    volumes:
      - ./models:/models
    command: >
      vllm serve /models/DeepSeek-R1-0528-Qwen3-8B
      --port 8001 --dtype float16 --tensor-parallel-size 2
      --block-size 32 --max-num-seqs 64 --max-model-len 12288
      --gpu_memory_utilization=0.45 --api_key 123456
      --served-model-name vllm

  embedding:
    build: .
    ports:
      - "8010:8010"
    environment:
      - MODEL_PATH=/models/Qwen3-Embedding-8B
    volumes:
      - ./models:/models
    command: >
      python -m vllm.entrypoints.openai.api_server
      --model /models/Qwen3-Embedding-8B
      --tensor-parallel-size 2 --max-model-len 8096
      --gpu-memory-utilization 0.3 --port 8010 --host 0.0.0.0
      --served-model-name Qwen3-Embedding-8B --task embed
      --api-key 123456

  reranking:
    build: .
    ports:
      - "8012:8012"
    environment:
      - MODEL_PATH=/models/Qwen3-Reranker-8B
    volumes:
      - ./models:/models
    command: >
      python -m vllm.entrypoints.openai.api_server
      --model /models/Qwen3-Reranker-8B
      --tensor-parallel-size 2 --max_model_len=8096
      --gpu_memory_utilization=0.3 --port 8012 --host 0.0.0.0
      --served-model-name Qwen3-Reranker-8B --task embed
      --api_key 123456

  chromadb:
    image: chromadb/chroma:latest
    ports:
      - "8005:8000"
    volumes:
      - ./data/chromadb:/chroma/chroma
    environment:
      - CHROMA_SERVER_HOST=0.0.0.0
      - CHROMA_SERVER_HTTP_PORT=8000

  backend:
    build: .
    ports:
      - "8888:8888"
    depends_on:
      - vllm
      - embedding
      - reranking
      - chromadb
    environment:
      - VLLM_API_BASE=http://vllm:8001/v1
      - EMBEDDING_API_BASE=http://embedding:8010/v1
      - RERANKING_API_BASE=http://reranking:8012/v1
      - CHROMA_HOST=chromadb
      - CHROMA_PORT=8000
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs

  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./deployment/monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - ./deployment/monitoring/grafana_dashboard.json:/var/lib/grafana/dashboards/rag_dashboard.json
"""
        
        docker_compose_file = self.deployment_dir / "docker-compose.prod.yml"
        with open(docker_compose_file, "w", encoding="utf-8") as f:
            f.write(docker_compose)
        print(f"  ✅ 创建Docker Compose配置: {docker_compose_file}")
        
        # Dockerfile
        dockerfile = """
FROM python:3.11-slim

# 安装系统依赖
RUN apt-get update && apt-get install -y \\
    build-essential \\
    curl \\
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 复制requirements文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建必要目录
RUN mkdir -p /app/data /app/logs

# 暴露端口
EXPOSE 8888

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8888"]
"""
        
        dockerfile_path = self.deployment_dir / "Dockerfile"
        with open(dockerfile_path, "w", encoding="utf-8") as f:
            f.write(dockerfile)
        print(f"  ✅ 创建Dockerfile: {dockerfile_path}")
    
    def create_deployment_summary(self):
        """创建部署总结"""
        print("📋 创建部署总结...")
        
        summary = {
            "deployment_info": {
                "version": "RAG Stage 5",
                "deployment_date": time.strftime("%Y-%m-%d %H:%M:%S"),
                "environment": "production",
                "project_root": str(self.project_root)
            },
            "services": {
                "vllm": {
                    "port": 8001,
                    "model": "DeepSeek-R1-0528-Qwen3-8B",
                    "status": "configured"
                },
                "embedding": {
                    "port": 8010,
                    "model": "Qwen3-Embedding-8B",
                    "status": "configured"
                },
                "reranking": {
                    "port": 8012,
                    "model": "Qwen3-Reranker-8B",
                    "status": "configured"
                },
                "chromadb": {
                    "port": 8005,
                    "status": "configured"
                },
                "backend": {
                    "port": 8888,
                    "status": "configured"
                }
            },
            "monitoring": {
                "prometheus": {
                    "port": 9090,
                    "status": "configured"
                },
                "grafana": {
                    "port": 3000,
                    "status": "configured"
                }
            },
            "scripts": {
                "start_production.sh": "启动所有服务",
                "stop_production.sh": "停止所有服务",
                "backup_data.sh": "数据备份",
                "restore_data.sh": "数据恢复",
                "health_check.sh": "健康检查"
            },
            "directories": {
                "configs": str(self.config_dir),
                "scripts": str(self.scripts_dir),
                "monitoring": str(self.monitoring_dir),
                "backup": str(self.backup_dir)
            }
        }
        
        summary_file = self.deployment_dir / "deployment_summary.json"
        with open(summary_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        print(f"  ✅ 创建部署总结: {summary_file}")
    
    def deploy(self):
        """执行完整部署"""
        print("🚀 开始RAG第五阶段生产环境部署...")
        print("=" * 60)
        
        start_time = time.time()
        
        # 执行部署步骤
        steps = [
            ("创建目录结构", self.create_directories),
            ("创建生产配置", self.create_production_config),
            ("创建启动脚本", self.create_startup_scripts),
            ("创建监控配置", self.create_monitoring_config),
            ("创建备份脚本", self.create_backup_scripts),
            ("创建健康检查", self.create_health_check_script),
            ("创建Docker配置", self.create_docker_config),
            ("创建部署总结", self.create_deployment_summary)
        ]
        
        for step_name, step_func in steps:
            print(f"\n📋 执行步骤: {step_name}")
            try:
                step_func()
                print(f"✅ {step_name} 完成")
            except Exception as e:
                print(f"❌ {step_name} 失败: {e}")
        
        end_time = time.time()
        total_time = end_time - start_time
        
        print("\n" + "=" * 60)
        print("🎉 RAG第五阶段生产环境部署完成！")
        print(f"⏱️ 总耗时: {total_time:.2f}秒")
        print(f"📁 部署目录: {self.deployment_dir}")
        print("\n📋 部署内容:")
        print("  ✅ 生产环境配置")
        print("  ✅ 服务启动/停止脚本")
        print("  ✅ 监控系统配置")
        print("  ✅ 数据备份/恢复脚本")
        print("  ✅ 健康检查脚本")
        print("  ✅ Docker容器化配置")
        print("\n🚀 使用方法:")
        print(f"  启动服务: {self.scripts_dir}/start_production.sh")
        print(f"  停止服务: {self.scripts_dir}/stop_production.sh")
        print(f"  健康检查: {self.scripts_dir}/health_check.sh")
        print(f"  数据备份: {self.scripts_dir}/backup_data.sh")
        print(f"  数据恢复: {self.scripts_dir}/restore_data.sh")

def main():
    """主函数"""
    deployer = RAGProductionDeployer()
    deployer.deploy()

if __name__ == "__main__":
    main()
