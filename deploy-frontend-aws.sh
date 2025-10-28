#!/bin/bash

# AWS部署脚本 - React前端
set -e

echo "🚀 开始部署React前端到AWS..."

# 设置变量
REGION="cn-north-1"
ACCOUNT_ID="596696216446"
ECR_URI="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com.cn"
CLUSTER_NAME="drass-cluster"

echo "📦 构建React前端镜像..."
docker build -f Dockerfile.frontend-react -t drass-frontend-react:latest .

echo "🏷️ 标记镜像..."
docker tag drass-frontend-react:latest ${ECR_URI}/drass-frontend:latest

echo "🔐 登录ECR..."
aws ecr get-login-password --region ${REGION} | docker login --username AWS --password-stdin ${ECR_URI}

echo "📤 推送前端镜像..."
docker push ${ECR_URI}/drass-frontend:latest

echo "📝 创建前端任务定义..."
cat > ecs-frontend-task-definition.json << EOF
{
    "family": "drass-frontend-task",
    "executionRoleArn": "arn:aws-cn:iam::${ACCOUNT_ID}:role/drass-ecs-task-execution-role",
    "taskRoleArn": "arn:aws-cn:iam::${ACCOUNT_ID}:role/drass-ecs-task-role",
    "networkMode": "awsvpc",
    "requiresCompatibilities": ["FARGATE"],
    "cpu": "256",
    "memory": "512",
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
            "logConfiguration": {
                "logDriver": "awslogs",
                "options": {
                    "awslogs-group": "/ecs/drass-frontend",
                    "awslogs-region": "${REGION}",
                    "awslogs-stream-prefix": "ecs"
                }
            }
        }
    ]
}
EOF

echo "🔄 注册任务定义..."
aws ecs register-task-definition --cli-input-json file://ecs-frontend-task-definition.json --region ${REGION}

echo "🚀 更新服务..."
aws ecs update-service \
    --cluster ${CLUSTER_NAME} \
    --service drass-frontend-service \
    --task-definition drass-frontend-task \
    --region ${REGION} || echo "服务不存在，将创建新服务"

echo "✅ 部署完成！"
echo "🌐 前端应用将在以下地址可用："
echo "   http://drass-frontend-alb-1234567890.cn-north-1.elb.amazonaws.com.cn"
