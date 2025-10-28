#!/bin/bash
# AWS部署快速修复脚本

set -e

AWS_ACCOUNT_ID=596696216446
AWS_REGION=cn-north-1
PROJECT_NAME=drass

echo "🔧 AWS部署快速修复开始..."

# 1. 清理现有资源（可选）
echo "1️⃣ 清理现有资源..."
read -p "是否要清理现有资源？(y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🗑️  清理ECS服务..."
    aws ecs update-service --cluster $PROJECT_NAME-cluster --service $PROJECT_NAME-api --desired-count 0 --region $AWS_REGION || true
    aws ecs update-service --cluster $PROJECT_NAME-cluster --service $PROJECT_NAME-frontend --desired-count 0 --region $AWS_REGION || true
    
    echo "⏳ 等待服务停止..."
    sleep 30
    
    echo "🗑️  删除ECS服务..."
    aws ecs delete-service --cluster $PROJECT_NAME-cluster --service $PROJECT_NAME-api --region $AWS_REGION || true
    aws ecs delete-service --cluster $PROJECT_NAME-cluster --service $PROJECT_NAME-frontend --region $AWS_REGION || true
    
    echo "🗑️  删除CloudFormation堆栈..."
    aws cloudformation delete-stack --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION || true
    
    echo "⏳ 等待堆栈删除完成..."
    aws cloudformation wait stack-delete-complete --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION || true
fi

# 2. 使用修复的部署脚本
echo "2️⃣ 使用修复的部署脚本..."
if [ -f "/home/qwkj/drass/deploy-to-aws-fixed.sh" ]; then
    echo "✅ 找到修复的部署脚本"
    chmod +x /home/qwkj/drass/deploy-to-aws-fixed.sh
    /home/qwkj/drass/deploy-to-aws-fixed.sh
else
    echo "❌ 修复的部署脚本不存在"
    echo "   请确保 deploy-to-aws-fixed.sh 文件存在"
    exit 1
fi

# 3. 验证部署结果
echo "3️⃣ 验证部署结果..."
sleep 60  # 等待服务启动

echo "🔍 运行诊断脚本..."
if [ -f "/home/qwkj/drass/aws-diagnosis.sh" ]; then
    chmod +x /home/qwkj/drass/aws-diagnosis.sh
    /home/qwkj/drass/aws-diagnosis.sh
else
    echo "❌ 诊断脚本不存在"
fi

echo "✅ 快速修复完成！"
