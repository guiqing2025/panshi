#!/bin/bash
# 磐石数据合规分析系统部署验证脚本

echo "🔍 验证AWS部署状态..."
echo "================================"

# 检查ECS服务状态
echo "📊 ECS服务状态:"
aws ecs describe-services --cluster drass-cluster --services drass-api --region cn-north-1 --query 'services[0].{Status:status,RunningCount:runningCount,DesiredCount:desiredCount}' --output table

echo ""
echo "📋 任务列表:"
aws ecs list-tasks --cluster drass-cluster --service-name drass-api --region cn-north-1 --output table

echo ""
echo "🔧 任务详情:"
TASK_ARN=$(aws ecs list-tasks --cluster drass-cluster --service-name drass-api --region cn-north-1 --query 'taskArns[0]' --output text)
if [ "$TASK_ARN" != "None" ] && [ "$TASK_ARN" != "" ]; then
    aws ecs describe-tasks --cluster drass-cluster --tasks $TASK_ARN --region cn-north-1 --query 'tasks[0].{LastStatus:lastStatus,DesiredStatus:desiredStatus,HealthStatus:healthStatus}' --output table
else
    echo "没有运行中的任务"
fi

echo ""
echo "📈 基础设施状态:"
echo "VPC ID: $(aws cloudformation describe-stacks --stack-name drass-infrastructure --region cn-north-1 --query 'Stacks[0].Outputs[?OutputKey==`VPCId`].OutputValue' --output text)"
echo "数据库端点: $(aws cloudformation describe-stacks --stack-name drass-infrastructure --region cn-north-1 --query 'Stacks[0].Outputs[?OutputKey==`DatabaseEndpoint`].OutputValue' --output text)"
echo "S3存储桶: $(aws cloudformation describe-stacks --stack-name drass-infrastructure --region cn-north-1 --query 'Stacks[0].Outputs[?OutputKey==`DocumentsBucketName`].OutputValue' --output text)"

echo ""
echo "🌐 访问地址:"
echo "AWS中国控制台: https://signin.amazonaws.cn/"
echo "ECS控制台: https://console.amazonaws.cn/ecs/home?region=cn-north-1#/clusters/drass-cluster"
