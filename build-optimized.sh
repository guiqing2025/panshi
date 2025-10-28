#!/bin/bash

# 构建优化的DRASS应用程序
echo "=== 构建优化的DRASS应用程序 ==="

# 设置变量
AWS_REGION="cn-north-1"
AWS_ACCOUNT_ID="596696216446"
ECR_REPOSITORY_API="drass-api"
ECR_REPOSITORY_FRONTEND="drass-frontend"

# 获取AWS CLI配置
echo "检查AWS CLI配置..."
aws sts get-caller-identity --region $AWS_REGION

# 登录ECR
echo "登录ECR..."
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn

# 构建API镜像
echo "构建API镜像..."
docker build -f Dockerfile.api-optimized -t $ECR_REPOSITORY_API:latest .
docker tag $ECR_REPOSITORY_API:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$ECR_REPOSITORY_API:latest

# 推送API镜像
echo "推送API镜像到ECR..."
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$ECR_REPOSITORY_API:latest

# 创建前端构建目录
echo "准备前端文件..."
mkdir -p dist
cp frontend_optimized.html dist/index.html

# 构建前端镜像
echo "构建前端镜像..."
docker build -f Dockerfile.frontend-optimized -t $ECR_REPOSITORY_FRONTEND:latest .
docker tag $ECR_REPOSITORY_FRONTEND:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$ECR_REPOSITORY_FRONTEND:latest

# 推送前端镜像
echo "推送前端镜像到ECR..."
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$ECR_REPOSITORY_FRONTEND:latest

echo "=== 构建完成 ==="
echo "API镜像: $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$ECR_REPOSITORY_API:latest"
echo "前端镜像: $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$ECR_REPOSITORY_FRONTEND:latest"
