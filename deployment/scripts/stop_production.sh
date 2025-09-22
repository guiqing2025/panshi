#!/bin/bash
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
