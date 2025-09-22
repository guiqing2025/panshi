#!/bin/bash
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
