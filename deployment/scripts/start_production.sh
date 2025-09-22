#!/bin/bash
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
nohup python -m vllm.entrypoints.openai.api_server \
    --model /home/qwkj/.cache/modelscope/hub/models/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B \
    --port 8001 --dtype float16 --tensor-parallel-size 2 \
    --block-size 32 --max-num-seqs 64 --max-model-len 12288 \
    --gpu_memory_utilization=0.45 --api_key 123456 \
    --served-model-name vllm > "$LOG_DIR/vllm.log" 2>&1 &
echo $! > "$PID_DIR/vllm.pid"

# 启动嵌入服务
echo "启动嵌入服务..."
nohup python -m vllm.entrypoints.openai.api_server \
    --model /home/qwkj/.cache/modelscope/hub/models/Qwen/Qwen3-Embedding-8B \
    --tensor-parallel-size 2 --max-model-len 8096 \
    --gpu-memory-utilization 0.3 --port 8010 --host 0.0.0.0 \
    --served-model-name Qwen3-Embedding-8B --task embed \
    --api-key 123456 > "$LOG_DIR/embedding.log" 2>&1 &
echo $! > "$PID_DIR/embedding.pid"

# 启动重排序服务
echo "启动重排序服务..."
nohup python -m vllm.entrypoints.openai.api_server \
    --model /home/qwkj/Qwen3-Reranker-8B --tensor-parallel-size 2 \
    --max_model_len=8096 --gpu_memory_utilization=0.3 \
    --port 8012 --host 0.0.0.0 --served-model-name Qwen3-Reranker-8B \
    --task embed --api_key 123456 > "$LOG_DIR/reranking.log" 2>&1 &
echo $! > "$PID_DIR/reranking.pid"

# 启动ChromaDB服务
echo "启动ChromaDB服务..."
nohup chroma run --path /home/qwkj/drass/data/chromadb \
    --port 8005 --host 0.0.0.0 > "$LOG_DIR/chromadb.log" 2>&1 &
echo $! > "$PID_DIR/chromadb.pid"

# 等待服务启动
echo "等待服务启动..."
sleep 10

# 启动后端API服务
echo "启动后端API服务..."
cd "$PROJECT_ROOT/services/main-app"
nohup uvicorn app.main:app --host 0.0.0.0 --port 8888 \
    --workers 4 > "$LOG_DIR/backend.log" 2>&1 &
echo $! > "$PID_DIR/backend.pid"

# 启动监控服务
echo "启动监控服务..."
cd "$PROJECT_ROOT"
nohup python deployment/scripts/monitoring_service.py \
    --config "$CONFIG_FILE" > "$LOG_DIR/monitoring.log" 2>&1 &
echo $! > "$PID_DIR/monitoring.pid"

echo "所有服务启动完成！"
echo "VLLM服务: http://localhost:8001"
echo "嵌入服务: http://localhost:8010"
echo "重排序服务: http://localhost:8012"
echo "ChromaDB服务: http://localhost:8005"
echo "后端API: http://localhost:8888"
