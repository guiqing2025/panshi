#!/bin/bash

# 部署优化的DRASS应用程序到AWS ECS
echo "=== 部署优化的DRASS应用程序 ==="

# 设置变量
AWS_REGION="cn-north-1"
AWS_ACCOUNT_ID="596696216446"
CLUSTER_NAME="drass-cluster"
SERVICE_API="drass-api"
SERVICE_FRONTEND="drass-frontend-service"
TASK_DEFINITION_API="drass-api-task"
TASK_DEFINITION_FRONTEND="drass-frontend-task"

# 创建API任务定义
echo "创建API任务定义..."
cat > drass-api-task-optimized.json << EOF
{
    "family": "drass-api-task-optimized",
    "networkMode": "awsvpc",
    "requiresCompatibilities": ["FARGATE"],
    "cpu": "256",
    "memory": "512",
    "executionRoleArn": "arn:aws-cn:iam::596696216446:role/ecsTaskExecutionRole",
    "containerDefinitions": [
        {
            "name": "drass-api",
            "image": "596696216446.dkr.ecr.cn-north-1.amazonaws.com.cn/drass-api:latest",
            "portMappings": [
                {
                    "containerPort": 8000,
                    "protocol": "tcp"
                }
            ],
            "essential": true,
            "logConfiguration": {
                "logDriver": "awslogs",
                "options": {
                    "awslogs-group": "/ecs/drass-api",
                    "awslogs-region": "cn-north-1",
                    "awslogs-stream-prefix": "ecs"
                }
            },
            "environment": [
                {
                    "name": "PORT",
                    "value": "8000"
                },
                {
                    "name": "HOST",
                    "value": "0.0.0.0"
                }
            ],
            "healthCheck": {
                "command": [
                    "CMD-SHELL",
                    "curl -f http://localhost:8000/health || exit 1"
                ],
                "interval": 30,
                "timeout": 5,
                "retries": 3,
                "startPeriod": 60
            }
        }
    ]
}
EOF

# 创建前端任务定义
echo "创建前端任务定义..."
cat > drass-frontend-task-optimized.json << EOF
{
    "family": "drass-frontend-task-optimized",
    "networkMode": "awsvpc",
    "requiresCompatibilities": ["FARGATE"],
    "cpu": "256",
    "memory": "512",
    "executionRoleArn": "arn:aws-cn:iam::596696216446:role/ecsTaskExecutionRole",
    "containerDefinitions": [
        {
            "name": "drass-frontend",
            "image": "596696216446.dkr.ecr.cn-north-1.amazonaws.com.cn/drass-frontend:latest",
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
                    "awslogs-region": "cn-north-1",
                    "awslogs-stream-prefix": "ecs"
                }
            },
            "environment": [
                {
                    "name": "API_HOST",
                    "value": "localhost"
                },
                {
                    "name": "API_PORT",
                    "value": "8000"
                }
            ],
            "healthCheck": {
                "command": [
                    "CMD-SHELL",
                    "curl -f http://localhost:80/health || exit 1"
                ],
                "interval": 30,
                "timeout": 5,
                "retries": 3,
                "startPeriod": 60
            }
        }
    ]
}
EOF

# 注册任务定义
echo "注册API任务定义..."
aws ecs register-task-definition --cli-input-json file://drass-api-task-optimized.json --region $AWS_REGION

echo "注册前端任务定义..."
aws ecs register-task-definition --cli-input-json file://drass-frontend-task-optimized.json --region $AWS_REGION

# 更新API服务
echo "更新API服务..."
aws ecs update-service \
    --cluster $CLUSTER_NAME \
    --service $SERVICE_API \
    --task-definition drass-api-task-optimized \
    --region $AWS_REGION

# 更新前端服务
echo "更新前端服务..."
aws ecs update-service \
    --cluster $CLUSTER_NAME \
    --service $SERVICE_FRONTEND \
    --task-definition drass-frontend-task-optimized \
    --region $AWS_REGION

echo "=== 部署完成 ==="
echo "等待服务更新完成..."
echo "可以通过以下命令检查服务状态："
echo "aws ecs describe-services --cluster $CLUSTER_NAME --services $SERVICE_API $SERVICE_FRONTEND --region $AWS_REGION"
