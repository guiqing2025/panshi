#!/bin/bash
# AWS部署问题诊断脚本

set -e

AWS_ACCOUNT_ID=596696216446
AWS_REGION=cn-north-1
PROJECT_NAME=drass

echo "🔍 AWS部署问题诊断开始..."
echo "📋 账户信息:"
echo "   - AWS账户ID: $AWS_ACCOUNT_ID"
echo "   - 部署区域: $AWS_REGION"
echo "   - 项目名称: $PROJECT_NAME"

# 1. 检查AWS CLI配置
echo ""
echo "1️⃣ 检查AWS CLI配置..."
if aws sts get-caller-identity &> /dev/null; then
    echo "✅ AWS CLI配置正常"
    aws sts get-caller-identity
else
    echo "❌ AWS CLI未配置或凭据无效"
    echo "   请运行: aws configure"
    echo "   或检查访问密钥是否正确"
    exit 1
fi

# 2. 检查CloudFormation堆栈状态
echo ""
echo "2️⃣ 检查CloudFormation堆栈状态..."
if aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION &> /dev/null; then
    echo "✅ CloudFormation堆栈存在"
    STACK_STATUS=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].StackStatus' --output text)
    echo "   堆栈状态: $STACK_STATUS"
    
    if [ "$STACK_STATUS" != "CREATE_COMPLETE" ] && [ "$STACK_STATUS" != "UPDATE_COMPLETE" ]; then
        echo "⚠️  堆栈状态异常，检查事件..."
        aws cloudformation describe-stack-events --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'StackEvents[0:5].{Time:Timestamp,Status:ResourceStatus,Reason:ResourceStatusReason}' --output table
    fi
else
    echo "❌ CloudFormation堆栈不存在"
    echo "   需要先运行部署脚本创建基础设施"
fi

# 3. 检查ECS集群状态
echo ""
echo "3️⃣ 检查ECS集群状态..."
if aws ecs describe-clusters --clusters $PROJECT_NAME-cluster --region $AWS_REGION &> /dev/null; then
    echo "✅ ECS集群存在"
    CLUSTER_STATUS=$(aws ecs describe-clusters --clusters $PROJECT_NAME-cluster --region $AWS_REGION --query 'clusters[0].status' --output text)
    echo "   集群状态: $CLUSTER_STATUS"
    
    # 检查服务状态
    echo "   检查服务状态..."
    aws ecs describe-services --cluster $PROJECT_NAME-cluster --services $PROJECT_NAME-api $PROJECT_NAME-frontend --region $AWS_REGION --query 'services[*].{ServiceName:serviceName,Status:status,RunningCount:runningCount,DesiredCount:desiredCount}' --output table
else
    echo "❌ ECS集群不存在"
fi

# 4. 检查RDS数据库状态
echo ""
echo "4️⃣ 检查RDS数据库状态..."
if aws rds describe-db-instances --db-instance-identifier $PROJECT_NAME-db --region $AWS_REGION &> /dev/null; then
    echo "✅ RDS数据库存在"
    DB_STATUS=$(aws rds describe-db-instances --db-instance-identifier $PROJECT_NAME-db --region $AWS_REGION --query 'DBInstances[0].DBInstanceStatus' --output text)
    echo "   数据库状态: $DB_STATUS"
else
    echo "❌ RDS数据库不存在"
fi

# 5. 检查ElastiCache Redis状态
echo ""
echo "5️⃣ 检查ElastiCache Redis状态..."
if aws elasticache describe-replication-groups --replication-group-id $PROJECT_NAME-redis --region $AWS_REGION &> /dev/null; then
    echo "✅ ElastiCache Redis存在"
    REDIS_STATUS=$(aws elasticache describe-replication-groups --replication-group-id $PROJECT_NAME-redis --region $AWS_REGION --query 'ReplicationGroups[0].Status' --output text)
    echo "   Redis状态: $REDIS_STATUS"
else
    echo "❌ ElastiCache Redis不存在"
fi

# 6. 检查S3存储桶
echo ""
echo "6️⃣ 检查S3存储桶..."
BUCKET_NAME="$PROJECT_NAME-documents-$AWS_ACCOUNT_ID"
if aws s3 ls s3://$BUCKET_NAME --region $AWS_REGION &> /dev/null; then
    echo "✅ S3存储桶存在: $BUCKET_NAME"
else
    echo "❌ S3存储桶不存在: $BUCKET_NAME"
fi

# 7. 检查ECR仓库
echo ""
echo "7️⃣ 检查ECR仓库..."
if aws ecr describe-repositories --repository-names $PROJECT_NAME/api --region $AWS_REGION &> /dev/null; then
    echo "✅ ECR API仓库存在"
else
    echo "❌ ECR API仓库不存在"
fi

if aws ecr describe-repositories --repository-names $PROJECT_NAME/frontend --region $AWS_REGION &> /dev/null; then
    echo "✅ ECR前端仓库存在"
else
    echo "❌ ECR前端仓库不存在"
fi

# 8. 检查ALB状态
echo ""
echo "8️⃣ 检查Application Load Balancer状态..."
if aws elbv2 describe-load-balancers --names $PROJECT_NAME-alb --region $AWS_REGION &> /dev/null; then
    echo "✅ ALB存在"
    ALB_DNS=$(aws elbv2 describe-load-balancers --names $PROJECT_NAME-alb --region $AWS_REGION --query 'LoadBalancers[0].DNSName' --output text)
    echo "   ALB DNS: $ALB_DNS"
    
    # 检查目标组健康状态
    echo "   检查目标组健康状态..."
    aws elbv2 describe-target-groups --names $PROJECT_NAME-api-tg $PROJECT_NAME-frontend-tg --region $AWS_REGION --query 'TargetGroups[*].{Name:TargetGroupName,HealthCheckPath:HealthCheckPath,HealthCheckProtocol:HealthCheckProtocol}' --output table
else
    echo "❌ ALB不存在"
fi

# 9. 检查安全组
echo ""
echo "9️⃣ 检查安全组..."
aws ec2 describe-security-groups --filters "Name=group-name,Values=$PROJECT_NAME-*" --region $AWS_REGION --query 'SecurityGroups[*].{Name:GroupName,Description:Description,InboundRules:length(IpPermissions)}' --output table

# 10. 检查子网
echo ""
echo "🔟 检查子网配置..."
VPC_ID=$(aws cloudformation describe-stacks --stack-name $PROJECT_NAME-infrastructure --region $AWS_REGION --query 'Stacks[0].Outputs[?OutputKey==`VPCId`].OutputValue' --output text 2>/dev/null || echo "N/A")
if [ "$VPC_ID" != "N/A" ] && [ "$VPC_ID" != "None" ]; then
    echo "   VPC ID: $VPC_ID"
    aws ec2 describe-subnets --filters "Name=vpc-id,Values=$VPC_ID" --region $AWS_REGION --query 'Subnets[*].{SubnetId:SubnetId,AvailabilityZone:AvailabilityZone,CidrBlock:CidrBlock,MapPublicIpOnLaunch:MapPublicIpOnLaunch}' --output table
else
    echo "❌ 无法获取VPC信息"
fi

# 11. 检查CloudWatch日志
echo ""
echo "1️⃣1️⃣ 检查CloudWatch日志..."
aws logs describe-log-groups --log-group-name-prefix "/ecs/$PROJECT_NAME" --region $AWS_REGION --query 'logGroups[*].{LogGroupName:logGroupName,CreationTime:creationTime}' --output table

# 12. 网络连接测试
echo ""
echo "1️⃣2️⃣ 网络连接测试..."
if [ "$ALB_DNS" != "None" ] && [ "$ALB_DNS" != "" ]; then
    echo "   测试ALB连接: http://$ALB_DNS"
    if curl -s --connect-timeout 10 "http://$ALB_DNS" &> /dev/null; then
        echo "✅ ALB连接正常"
    else
        echo "❌ ALB连接失败"
    fi
    
    echo "   测试API健康检查: http://$ALB_DNS/api/health"
    if curl -s --connect-timeout 10 "http://$ALB_DNS/api/health" &> /dev/null; then
        echo "✅ API健康检查正常"
    else
        echo "❌ API健康检查失败"
    fi
else
    echo "❌ 无法获取ALB DNS，跳过连接测试"
fi

echo ""
echo "🎯 诊断完成！"
echo "📋 问题总结："
echo "   - 如果看到❌，表示该组件有问题"
echo "   - 如果看到✅，表示该组件正常"
echo "   - 如果看到⚠️，表示该组件状态异常"
echo ""
echo "🔧 建议操作："
echo "   1. 对于❌的组件，需要重新创建或修复"
echo "   2. 对于⚠️的组件，需要检查具体错误信息"
echo "   3. 对于✅的组件，可以正常使用"
echo ""
echo "📞 如需帮助，请联系："
echo "   - 项目负责人: RockyAI"
echo "   - 邮箱: rocky@rockyai.cn"
echo "   - AWS账户: $AWS_ACCOUNT_ID"
