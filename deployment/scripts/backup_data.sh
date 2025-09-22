#!/bin/bash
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
