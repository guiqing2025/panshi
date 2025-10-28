#!/bin/bash
# 磐石数据合规分析系统 AWS 自动部署脚本 - 修复版
# 账户信息: 596696216446, RockyAI, rocky@rockyai.cn

set -e

# 配置变量
AWS_ACCOUNT_ID=596696216446
AWS_REGION=cn-north-1
PROJECT_NAME=drass
DOMAIN=drass.rockyai.cn

echo "🚀 开始自动部署磐石数据合规分析系统到AWS..."
echo "📋 账户信息:"
echo "   - AWS账户ID: $AWS_ACCOUNT_ID"
echo "   - 用户名: RockyAI"
echo "   - 邮箱: rocky@rockyai.cn"
echo "   - 控制台: https://signin.amazonaws.cn/"
echo "   - 部署区域: $AWS_REGION"

# 检查必要工具
echo "🔍 检查部署环境..."

if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI未安装，正在安装..."
    curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
    unzip awscliv2.zip
    sudo ./aws/install
    rm -rf aws awscliv2.zip
fi

if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

# 验证AWS连接
echo "🔐 验证AWS连接..."
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS CLI未配置，请先运行: aws configure"
    echo "   需要创建IAM用户并获取访问密钥"
    echo "   登录: https://signin.amazonaws.cn/"
    exit 1
fi

echo "✅ AWS连接验证成功"

# 创建部署目录
echo "📁 创建部署目录..."
mkdir -p ~/drass-aws-deployment
cd ~/drass-aws-deployment

# 1. 使用修复的CloudFormation模板
echo "📝 复制修复的CloudFormation模板..."
cp /home/qwkj/drass/infrastructure-fixed.yaml ./infrastructure.yaml

# 2. 创建基础设施
echo "📦 创建AWS基础设施..."
if aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION &> /dev/null; then
    echo "⚠️  基础设施已存在，更新中..."
    aws cloudformation update-stack \
      --stack-name $PROJECT_NAME-infrastructure \
      --template-body file://infrastructure.yaml \
      --parameters ParameterKey=ProjectName,ParameterValue=$PROJECT_NAME ParameterKey=DatabasePassword,ParameterValue=DrassAdmin2024! \
      --capabilities CAPABILITY_IAM \
      --region $AWS_REGION
else
    echo "🆕 创建新基础设施..."
    aws cloudformation create-stack \
      --stack-name $PROJECT_NAME-infrastructure \
      --template-body file://infrastructure.yaml \
      --parameters ParameterKey=ProjectName,ParameterValue=$PROJECT_NAME ParameterKey=DatabasePassword,ParameterValue=DrassAdmin2024! \
      --capabilities CAPABILITY_IAM \
      --region $AWS_REGION
fi

echo "⏳ 等待基础设施创建/更新完成..."
aws cloudformation wait stack-create-complete \
  --stack-name $PROJECT_NAME-infrastructure \
  --region $AWS_REGION || \
aws cloudformation wait stack-update-complete \
  --stack-name $PROJECT_NAME-infrastructure \
  --region $AWS_REGION

# 3. 获取资源信息
echo "📋 获取资源信息..."
VPC_ID=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`VPCId`].OutputValue' --output text)
DB_ENDPOINT=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`DatabaseEndpoint`].OutputValue' --output text)
REDIS_ENDPOINT=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`RedisEndpoint`].OutputValue' --output text)
S3_BUCKET=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`DocumentsBucketName`].OutputValue' --output text)
ALB_DNS=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`ALBDNSName`].OutputValue' --output text)

# 4. 获取子网和安全组
echo "🔍 获取网络配置..."
PUBLIC_SUBNETS=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`PublicSubnetIds`].OutputValue' --output text)
PRIVATE_SUBNETS=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`PrivateSubnetIds`].OutputValue' --output text)
WEB_SG=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`WebSecurityGroupId`].OutputValue' --output text)
APP_SG=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`AppSecurityGroupId`].OutputValue' --output text)

# 5. 构建和推送Docker镜像
echo "🐳 构建和推送Docker镜像..."

# 登录ECR
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

# 构建API镜像
echo "🔨 构建API镜像..."
cd /home/qwkj/drass/services/main-app
docker build -t $PROJECT_NAME/api .
docker tag $PROJECT_NAME/api:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$PROJECT_NAME/api:latest
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$PROJECT_NAME/api:latest

# 构建前端镜像
echo "🔨 构建前端镜像..."
cd /home/qwkj/drass/frontend
docker build -t $PROJECT_NAME/frontend .
docker tag $PROJECT_NAME/frontend:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$PROJECT_NAME/frontend:latest
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$PROJECT_NAME/frontend:latest

# 返回部署目录
cd ~/drass-aws-deployment

# 6. 创建CloudWatch日志组
echo "📊 创建CloudWatch日志组..."
aws logs create-log-group --log-group-name /ecs/$PROJECT_NAME-api --region $AWS_REGION || true
aws logs create-log-group --log-group-name /ecs/$PROJECT_NAME-frontend --region $AWS_REGION || true

# 7. 创建ECS任务定义
echo "📝 创建ECS任务定义..."

# API任务定义
cat > $PROJECT_NAME-api-task-definition.json << EOF
{
  "family": "$PROJECT_NAME-api",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "2048",
  "memory": "4096",
  "executionRoleArn": "arn:aws:iam::$AWS_ACCOUNT_ID:role/$PROJECT_NAME-ecs-task-execution-role",
  "taskRoleArn": "arn:aws:iam::$AWS_ACCOUNT_ID:role/$PROJECT_NAME-ecs-task-execution-role",
  "containerDefinitions": [
    {
      "name": "$PROJECT_NAME-api",
      "image": "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$PROJECT_NAME/api:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "DATABASE_URL",
          "value": "postgresql://drass_admin:DrassAdmin2024!@$DB_ENDPOINT:5432/drass_production"
        },
        {
          "name": "REDIS_URL",
          "value": "redis://$REDIS_ENDPOINT:6379"
        },
        {
          "name": "AWS_REGION",
          "value": "$AWS_REGION"
        },
        {
          "name": "S3_BUCKET",
          "value": "$S3_BUCKET"
        },
        {
          "name": "OPENROUTER_API_KEY",
          "value": "sk-or-v1-1234567890abcdef"
        },
        {
          "name": "JWT_SECRET",
          "value": "your-jwt-secret-key-here"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/$PROJECT_NAME-api",
          "awslogs-region": "$AWS_REGION",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
EOF

# 前端任务定义
cat > $PROJECT_NAME-frontend-task-definition.json << EOF
{
  "family": "$PROJECT_NAME-frontend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "executionRoleArn": "arn:aws:iam::$AWS_ACCOUNT_ID:role/$PROJECT_NAME-ecs-task-execution-role",
  "containerDefinitions": [
    {
      "name": "$PROJECT_NAME-frontend",
      "image": "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$PROJECT_NAME/frontend:latest",
      "portMappings": [
        {
          "containerPort": 80,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "VITE_API_URL",
          "value": "http://$ALB_DNS"
        },
        {
          "name": "VITE_WS_URL",
          "value": "ws://$ALB_DNS"
        },
        {
          "name": "NODE_ENV",
          "value": "production"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/$PROJECT_NAME-frontend",
          "awslogs-region": "$AWS_REGION",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
EOF

# 注册任务定义
aws ecs register-task-definition --cli-input-json file://$PROJECT_NAME-api-task-definition.json --region $AWS_REGION
aws ecs register-task-definition --cli-input-json file://$PROJECT_NAME-frontend-task-definition.json --region $AWS_REGION

# 8. 创建ECS服务
echo "🚀 创建ECS服务..."

# 检查服务是否已存在
if aws ecs describe-services --cluster $PROJECT_NAME-cluster --services $PROJECT_NAME-api --region $AWS_REGION &> /dev/null; then
    echo "⚠️  API服务已存在，更新中..."
    aws ecs update-service \
      --cluster $PROJECT_NAME-cluster \
      --service $PROJECT_NAME-api \
      --task-definition $PROJECT_NAME-api:latest \
      --region $AWS_REGION
else
    echo "🆕 创建API服务..."
    aws ecs create-service \
      --cluster $PROJECT_NAME-cluster \
      --service-name $PROJECT_NAME-api \
      --task-definition $PROJECT_NAME-api:1 \
      --desired-count 2 \
      --launch-type FARGATE \
      --network-configuration "awsvpcConfiguration={subnets=[$PRIVATE_SUBNETS],securityGroups=[$APP_SG],assignPublicIp=DISABLED}" \
      --load-balancers "targetGroupArn=$(aws elbv2 describe-target-groups --names $PROJECT_NAME-api-tg --region $AWS_REGION --query 'TargetGroups[0].TargetGroupArn' --output text),containerName=$PROJECT_NAME-api,containerPort=8000" \
      --region $AWS_REGION
fi

if aws ecs describe-services --cluster $PROJECT_NAME-cluster --services $PROJECT_NAME-frontend --region $AWS_REGION &> /dev/null; then
    echo "⚠️  前端服务已存在，更新中..."
    aws ecs update-service \
      --cluster $PROJECT_NAME-cluster \
      --service $PROJECT_NAME-frontend \
      --task-definition $PROJECT_NAME-frontend:latest \
      --region $AWS_REGION
else
    echo "🆕 创建前端服务..."
    aws ecs create-service \
      --cluster $PROJECT_NAME-cluster \
      --service-name $PROJECT_NAME-frontend \
      --task-definition $PROJECT_NAME-frontend:1 \
      --desired-count 2 \
      --launch-type FARGATE \
      --network-configuration "awsvpcConfiguration={subnets=[$PRIVATE_SUBNETS],securityGroups=[$APP_SG],assignPublicIp=DISABLED}" \
      --load-balancers "targetGroupArn=$(aws elbv2 describe-target-groups --names $PROJECT_NAME-frontend-tg --region $AWS_REGION --query 'TargetGroups[0].TargetGroupArn' --output text),containerName=$PROJECT_NAME-frontend,containerPort=80" \
      --region $AWS_REGION
fi

echo "✅ 部署完成！"
echo "🌐 系统正在启动，请等待几分钟后访问："
echo "   - 前端: http://$ALB_DNS"
echo "   - API: http://$ALB_DNS/api"
echo "   - 健康检查: http://$ALB_DNS/api/health"
echo ""
echo "📊 监控地址："
echo "   - AWS中国主控制台: https://signin.amazonaws.cn/"
echo "   - ECS控制台: https://console.aws.amazon.com/ecs/home?region=$AWS_REGION#/clusters/$PROJECT_NAME-cluster"
echo "   - CloudWatch: https://console.aws.amazon.com/cloudwatch/home?region=$AWS_REGION"
echo ""
echo "🔧 管理命令："
echo "   - 查看服务状态: aws ecs describe-services --cluster $PROJECT_NAME-cluster --services $PROJECT_NAME-api $PROJECT_NAME-frontend --region $AWS_REGION"
echo "   - 查看任务: aws ecs list-tasks --cluster $PROJECT_NAME-cluster --region $AWS_REGION"
echo "   - 查看日志: aws logs tail /ecs/$PROJECT_NAME-api --follow --region $AWS_REGION"
echo ""
echo "📞 技术支持："
echo "   - 项目负责人: RockyAI"
echo "   - 邮箱: rocky@rockyai.cn"
echo "   - AWS账户: $AWS_ACCOUNT_ID"
