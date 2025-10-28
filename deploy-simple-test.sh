#!/bin/bash
set -e

echo "=== 部署简化测试应用 ==="

AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query "Account" --output text)
AWS_REGION="cn-north-1"
ECS_CLUSTER_NAME="drass-cluster"
SERVICE_NAME="drass-test-service"
TASK_FAMILY="drass-test-simple"
TARGET_GROUP_ARN="arn:aws-cn:elasticloadbalancing:cn-north-1:596696216446:targetgroup/drass-test-tg/a41340e1de6dd1f5"

# 创建测试服务
echo "创建测试服务..."
aws ecs create-service \
    --cluster $ECS_CLUSTER_NAME \
    --service-name $SERVICE_NAME \
    --task-definition $TASK_FAMILY \
    --desired-count 1 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[subnet-0e76571c155603be5,subnet-0227e1082d816a167],securityGroups=[sg-087a259e5111eeb1b],assignPublicIp=ENABLED}" \
    --load-balancers "targetGroupArn=$TARGET_GROUP_ARN,containerName=drass-test,containerPort=80" \
    --region $AWS_REGION

echo "=== 部署完成 ==="
echo "等待服务启动..."
