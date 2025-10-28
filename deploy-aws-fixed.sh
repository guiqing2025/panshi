#!/bin/bash

# AWS部署脚本 - 修复版
set -e

echo "🚀 开始部署修复后的系统到AWS..."

# 设置变量
REGION="cn-north-1"
ACCOUNT_ID="596696216446"
ECR_URI="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com.cn"
CLUSTER_NAME="drass-cluster"

echo "📦 构建API镜像..."
docker build -f Dockerfile.api-fixed -t drass-api-fixed:latest .

echo "🏷️ 标记镜像..."
docker tag drass-api-fixed:latest ${ECR_URI}/drass-api:latest

echo "🔐 登录ECR..."
aws ecr get-login-password --region ${REGION} | docker login --username AWS --password-stdin ${ECR_URI}

echo "📤 推送API镜像..."
docker push ${ECR_URI}/drass-api:latest

echo "📝 创建新的任务定义..."
cat > ecs-task-definition-updated.json << EOF
{
    "family": "drass-api-task",
    "executionRoleArn": "arn:aws-cn:iam::${ACCOUNT_ID}:role/drass-ecs-task-execution-role",
    "networkMode": "awsvpc",
    "cpu": "256",
    "memory": "512",
    "requiresCompatibilities": [
        "FARGATE"
    ],
    "containerDefinitions": [
        {
            "name": "drass-api",
            "image": "${ECR_URI}/drass-api:latest",
            "portMappings": [
                {
                    "containerPort": 8000,
                    "hostPort": 8000,
                    "protocol": "tcp"
                }
            ],
            "environment": [
                {
                    "name": "PORT",
                    "value": "8000"
                }
            ],
            "logConfiguration": {
                "logDriver": "awslogs",
                "options": {
                    "awslogs-group": "/ecs/drass-api",
                    "awslogs-region": "${REGION}",
                    "awslogs-stream-prefix": "ecs"
                }
            }
        }
    ]
}
EOF

echo "📋 注册新的任务定义..."
aws ecs register-task-definition --cli-input-json file://ecs-task-definition-updated.json --region ${REGION}

echo "🔄 更新API服务..."
aws ecs update-service \
    --cluster ${CLUSTER_NAME} \
    --service drass-api \
    --task-definition drass-api-task \
    --region ${REGION} \
    --query 'service.{ServiceName:serviceName,Status:status,RunningCount:runningCount,DesiredCount:desiredCount}' \
    --output table

echo "⏳ 等待服务更新..."
aws ecs wait services-stable --cluster ${CLUSTER_NAME} --services drass-api --region ${REGION}

echo "🔍 获取API服务IP地址..."
TASK_ARN=$(aws ecs list-tasks --cluster ${CLUSTER_NAME} --service-name drass-api --region ${REGION} --query 'taskArns[0]' --output text)
if [ "$TASK_ARN" != "None" ] && [ "$TASK_ARN" != "" ]; then
    ENI_ID=$(aws ecs describe-tasks --cluster ${CLUSTER_NAME} --tasks ${TASK_ARN} --region ${REGION} --query 'tasks[0].attachments[0].details[?name==`networkInterfaceId`].value' --output text)
    if [ "$ENI_ID" != "None" ] && [ "$ENI_ID" != "" ]; then
        API_IP=$(aws ec2 describe-network-interfaces --network-interface-ids ${ENI_ID} --region ${REGION} --query 'NetworkInterfaces[0].Association.PublicIp' --output text)
        if [ "$API_IP" != "None" ] && [ "$API_IP" != "" ]; then
            echo "✅ API服务已部署到: http://${API_IP}:8000"
            echo "🏥 健康检查: http://${API_IP}:8000/health"
            echo "📄 文档API: http://${API_IP}:8000/api/documents"
        else
            echo "⚠️ 无法获取API公网IP，请检查安全组配置"
        fi
    else
        echo "⚠️ 无法获取网络接口ID"
    fi
else
    echo "⚠️ 无法获取任务ARN"
fi

echo "🎉 部署完成！"
