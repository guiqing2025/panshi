#!/bin/bash
# 磐石数据合规分析系统 AWS 自动部署脚本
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

# 1. 创建CloudFormation模板
echo "📝 创建CloudFormation模板..."
cat > infrastructure.yaml << 'EOF'
AWSTemplateFormatVersion: '2010-09-09'
Description: '磐石数据合规分析系统基础设施'

Parameters:
  ProjectName:
    Type: String
    Default: drass
    Description: 项目名称

Resources:
  # VPC配置
  VPC:
    Type: AWS::EC2::VPC
    Properties:
      CidrBlock: 10.0.0.0/16
      EnableDnsHostnames: true
      EnableDnsSupport: true
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-vpc'

  # 公共子网
  PublicSubnet1:
    Type: AWS::EC2::Subnet
    Properties:
      VpcId: !Ref VPC
      CidrBlock: 10.0.1.0/24
      AvailabilityZone: !Select [0, !GetAZs '']
      MapPublicIpOnLaunch: true
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-public-subnet-1'

  PublicSubnet2:
    Type: AWS::EC2::Subnet
    Properties:
      VpcId: !Ref VPC
      CidrBlock: 10.0.2.0/24
      AvailabilityZone: !Select [1, !GetAZs '']
      MapPublicIpOnLaunch: true
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-public-subnet-2'

  # 私有子网
  PrivateSubnet1:
    Type: AWS::EC2::Subnet
    Properties:
      VpcId: !Ref VPC
      CidrBlock: 10.0.10.0/24
      AvailabilityZone: !Select [0, !GetAZs '']
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-private-subnet-1'

  PrivateSubnet2:
    Type: AWS::EC2::Subnet
    Properties:
      VpcId: !Ref VPC
      CidrBlock: 10.0.11.0/24
      AvailabilityZone: !Select [1, !GetAZs '']
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-private-subnet-2'

  # 数据库子网
  DatabaseSubnet1:
    Type: AWS::EC2::Subnet
    Properties:
      VpcId: !Ref VPC
      CidrBlock: 10.0.20.0/24
      AvailabilityZone: !Select [0, !GetAZs '']
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-database-subnet-1'

  DatabaseSubnet2:
    Type: AWS::EC2::Subnet
    Properties:
      VpcId: !Ref VPC
      CidrBlock: 10.0.21.0/24
      AvailabilityZone: !Select [1, !GetAZs '']
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-database-subnet-2'

  # 数据库子网组
  DatabaseSubnetGroup:
    Type: AWS::RDS::DBSubnetGroup
    Properties:
      DBSubnetGroupDescription: !Sub '${ProjectName} database subnet group'
      SubnetIds:
        - !Ref DatabaseSubnet1
        - !Ref DatabaseSubnet2
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-db-subnet-group'

  # 安全组
  WebSecurityGroup:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupDescription: !Sub '${ProjectName} web security group'
      VpcId: !Ref VPC
      SecurityGroupIngress:
        - IpProtocol: tcp
          FromPort: 80
          ToPort: 80
          CidrIp: 0.0.0.0/0
        - IpProtocol: tcp
          FromPort: 443
          ToPort: 443
          CidrIp: 0.0.0.0/0
        - IpProtocol: tcp
          FromPort: 8000
          ToPort: 8000
          CidrIp: 0.0.0.0/0
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-web-sg'

  DatabaseSecurityGroup:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupDescription: !Sub '${ProjectName} database security group'
      VpcId: !Ref VPC
      SecurityGroupIngress:
        - IpProtocol: tcp
          FromPort: 5432
          ToPort: 5432
          SourceSecurityGroupId: !Ref WebSecurityGroup
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-db-sg'

  # RDS PostgreSQL数据库
  Database:
    Type: AWS::RDS::DBInstance
    Properties:
      DBInstanceIdentifier: !Sub '${ProjectName}-db'
      DBName: drass_production
      DBInstanceClass: db.t3.medium
      Engine: postgres
      EngineVersion: '15.7'
      MasterUsername: drass_admin
      MasterUserPassword: 'DrassAdmin2024!'
      AllocatedStorage: 100
      StorageType: gp2
      VPCSecurityGroups:
        - !Ref DatabaseSecurityGroup
      DBSubnetGroupName: !Ref DatabaseSubnetGroup
      BackupRetentionPeriod: 7
      MultiAZ: false
      PubliclyAccessible: false
      StorageEncrypted: true
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-database'

  # S3存储桶
  DocumentsBucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: !Sub '${ProjectName}-documents-${AWS::AccountId}'
      VersioningConfiguration:
        Status: Enabled
      BucketEncryption:
        ServerSideEncryptionConfiguration:
          - ServerSideEncryptionByDefault:
              SSEAlgorithm: AES256
      PublicAccessBlockConfiguration:
        BlockPublicAcls: true
        BlockPublicPolicy: true
        IgnorePublicAcls: true
        RestrictPublicBuckets: true
      Tags:
        - Key: Name
          Value: !Sub '${ProjectName}-documents'

  # ECS集群
  ECSCluster:
    Type: AWS::ECS::Cluster
    Properties:
      ClusterName: !Sub '${ProjectName}-cluster'
      CapacityProviders:
        - FARGATE
        - FARGATE_SPOT
      DefaultCapacityProviderStrategy:
        - CapacityProvider: FARGATE
          Weight: 1
        - CapacityProvider: FARGATE_SPOT
          Weight: 1

  # ECR仓库
  APIRepository:
    Type: AWS::ECR::Repository
    Properties:
      RepositoryName: !Sub '${ProjectName}/api'
      ImageTagMutability: MUTABLE
      ImageScanningConfiguration:
        ScanOnPush: true

  FrontendRepository:
    Type: AWS::ECR::Repository
    Properties:
      RepositoryName: !Sub '${ProjectName}/frontend'
      ImageTagMutability: MUTABLE
      ImageScanningConfiguration:
        ScanOnPush: true

Outputs:
  VPCId:
    Description: VPC ID
    Value: !Ref VPC
    Export:
      Name: !Sub '${ProjectName}-VPC-ID'

  DatabaseEndpoint:
    Description: RDS PostgreSQL endpoint
    Value: !GetAtt Database.Endpoint.Address
    Export:
      Name: !Sub '${ProjectName}-Database-Endpoint'

  DocumentsBucketName:
    Description: S3 Documents bucket name
    Value: !Ref DocumentsBucket
    Export:
      Name: !Sub '${ProjectName}-Documents-Bucket'

  ECSClusterName:
    Description: ECS Cluster name
    Value: !Ref ECSCluster
    Export:
      Name: !Sub '${ProjectName}-ECS-Cluster'

  WebSecurityGroupId:
    Description: Web Security Group ID
    Value: !Ref WebSecurityGroup
    Export:
      Name: !Sub '${ProjectName}-Web-SG-ID'
EOF

# 2. 创建基础设施
echo "📦 创建AWS基础设施..."
if aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION &> /dev/null; then
    echo "⚠️  基础设施已存在，更新中..."
    aws cloudformation update-stack \
      --stack-name $PROJECT_NAME-infrastructure \
      --template-body file://infrastructure.yaml \
      --parameters ParameterKey=ProjectName,ParameterValue=$PROJECT_NAME \
      --capabilities CAPABILITY_IAM \
      --region $AWS_REGION
else
    echo "🆕 创建新基础设施..."
    aws cloudformation create-stack \
      --stack-name $PROJECT_NAME-infrastructure \
      --template-body file://infrastructure.yaml \
      --parameters ParameterKey=ProjectName,ParameterValue=$PROJECT_NAME \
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
S3_BUCKET=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`DocumentsBucketName`].OutputValue' --output text)
SECURITY_GROUP=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`WebSecurityGroupId`].OutputValue' --output text)

echo "✅ 基础设施信息:"
echo "   - VPC ID: $VPC_ID"
echo "   - 数据库端点: $DB_ENDPOINT"
echo "   - S3存储桶: $S3_BUCKET"
echo "   - 安全组: $SECURITY_GROUP"

# 4. 获取子网信息
SUBNETS=$(aws ec2 describe-subnets --filters "Name=vpc-id,Values=$VPC_ID" --query 'Subnets[].SubnetId' --output text | tr '\t' ',')

# 5. 构建和推送Docker镜像
echo "🐳 构建和推送Docker镜像..."

# 登录ECR
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn

# 构建API镜像
echo "🔨 构建API镜像..."
cd /home/qwkj/drass/services/main-app
docker build -t $PROJECT_NAME/api .
docker tag $PROJECT_NAME/api:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$PROJECT_NAME/api:latest
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$PROJECT_NAME/api:latest

# 构建前端镜像
echo "🔨 构建前端镜像..."
cd /home/qwkj/drass/frontend
docker build -t $PROJECT_NAME/frontend .
docker tag $PROJECT_NAME/frontend:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$PROJECT_NAME/frontend:latest
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$PROJECT_NAME/frontend:latest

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
  "executionRoleArn": "arn:aws:iam::$AWS_ACCOUNT_ID:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "$PROJECT_NAME-api",
      "image": "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$PROJECT_NAME/api:latest",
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
          "name": "AWS_REGION",
          "value": "$AWS_REGION"
        },
        {
          "name": "S3_BUCKET",
          "value": "$S3_BUCKET"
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
  "executionRoleArn": "arn:aws:iam::$AWS_ACCOUNT_ID:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "$PROJECT_NAME-frontend",
      "image": "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com.cn/$PROJECT_NAME/frontend:latest",
      "portMappings": [
        {
          "containerPort": 80,
          "protocol": "tcp"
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
      --network-configuration "awsvpcConfiguration={subnets=[$SUBNETS],securityGroups=[$SECURITY_GROUP],assignPublicIp=ENABLED}" \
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
      --network-configuration "awsvpcConfiguration={subnets=[$SUBNETS],securityGroups=[$SECURITY_GROUP],assignPublicIp=ENABLED}" \
      --region $AWS_REGION
fi

echo "✅ 部署完成！"
echo "🌐 系统正在启动，请等待几分钟后访问："
echo "   - 前端: https://$DOMAIN"
echo "   - API: https://api.$DOMAIN"
echo "   - 健康检查: https://api.$DOMAIN/health"
echo ""
echo "📊 监控地址："
echo "   - AWS主控制台: https://596696216446.signin.aws.amazon.com/console"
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

echo ""
echo "🎉 自动部署完成！系统将在几分钟内启动运行。"

