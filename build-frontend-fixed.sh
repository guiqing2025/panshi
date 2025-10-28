#!/bin/bash

# DRASS前端修复构建脚本
set -e

echo "🚀 开始构建修复后的前端镜像..."

# 设置变量
AWS_ACCOUNT_ID="596696216446"
AWS_REGION="cn-north-1"
ECR_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com.cn"

echo "📦 构建前端镜像（使用国内镜像源）..."
docker build -f Dockerfile.frontend-fixed -t drass-frontend-fixed:latest .

echo "🏷️ 标记镜像..."
docker tag drass-frontend-fixed:latest ${ECR_URI}/drass-frontend:latest

echo "🔐 登录ECR..."
aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ECR_URI}

echo "📤 推送镜像到ECR..."
docker push ${ECR_URI}/drass-frontend:latest

echo "📝 创建新的任务定义..."
cat > drass-frontend-fixed-task-definition.json << EOF
{
  "family": "drass-frontend-fixed",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws-cn:iam::${AWS_ACCOUNT_ID}:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "drass-frontend",
      "image": "${ECR_URI}/drass-frontend:latest",
      "portMappings": [
        {
          "containerPort": 80,
          "protocol": "tcp"
        }
      ],
      "essential": true,
      "environment": [
        {
          "name": "FRONTEND_DEBUG",
          "value": "true"
        },
        {
          "name": "API_BASE_URL",
          "value": "http://43.196.123.35:8000"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/drass-frontend",
          "awslogs-region": "${AWS_REGION}",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
EOF

echo "🔄 注册新的任务定义..."
aws ecs register-task-definition --cli-input-json file://drass-frontend-fixed-task-definition.json --region ${AWS_REGION}

echo "🚀 更新ECS服务..."
aws ecs update-service \
    --cluster drass-cluster \
    --service drass-frontend \
    --task-definition drass-frontend-fixed:1 \
    --region ${AWS_REGION}

echo "✅ 前端服务修复完成！"
echo "📋 检查服务状态："
echo "aws ecs describe-services --cluster drass-cluster --services drass-frontend --region ${AWS_REGION}"
echo ""
echo "📋 查看日志："
echo "aws logs describe-log-streams --log-group-name '/ecs/drass-frontend' --region ${AWS_REGION} --order-by LastEventTime --descending --max-items 1"
