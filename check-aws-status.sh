#!/bin/bash
# AWS运行状态检查脚本

set -e

# AWS配置
AWS_ACCOUNT_ID="596696216446"
AWS_REGION="cn-north-1"
CLUSTER_NAME="drass-cluster"
ALB_DNS="drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn"

echo "=========================================="
echo "🔍 AWS运行状态检查"
echo "=========================================="
echo "AWS账户ID: $AWS_ACCOUNT_ID"
echo "AWS区域: $AWS_REGION"
echo "集群名称: $CLUSTER_NAME"
echo "=========================================="
echo ""

# 检查AWS CLI
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI未安装"
    exit 1
fi

# 验证AWS连接
echo "📡 验证AWS连接..."
if ! aws sts get-caller-identity --region $AWS_REGION &> /dev/null; then
    echo "❌ AWS CLI未配置，请运行: aws configure"
    exit 1
fi

ACCOUNT_INFO=$(aws sts get-caller-identity --region $AWS_REGION)
echo "✅ AWS连接成功"
echo "   账户信息: $ACCOUNT_INFO"
echo ""

# 1. 检查ECS集群状态
echo "=========================================="
echo "📦 ECS集群状态"
echo "=========================================="
if aws ecs describe-clusters --clusters $CLUSTER_NAME --region $AWS_REGION &> /dev/null; then
    CLUSTER_STATUS=$(aws ecs describe-clusters --clusters $CLUSTER_NAME --region $AWS_REGION --query 'clusters[0].status' --output text)
    CLUSTER_RUNNING=$(aws ecs describe-clusters --clusters $CLUSTER_NAME --region $AWS_REGION --query 'clusters[0].runningTasksCount' --output text)
    CLUSTER_PENDING=$(aws ecs describe-clusters --clusters $CLUSTER_NAME --region $AWS_REGION --query 'clusters[0].pendingTasksCount' --output text)
    
    echo "✅ 集群状态: $CLUSTER_STATUS"
    echo "   运行中任务: $CLUSTER_RUNNING"
    echo "   待执行任务: $CLUSTER_PENDING"
else
    echo "❌ 集群 '$CLUSTER_NAME' 不存在或无法访问"
fi
echo ""

# 2. 检查ECS服务状态
echo "=========================================="
echo "🚀 ECS服务状态"
echo "=========================================="
SERVICES=$(aws ecs list-services --cluster $CLUSTER_NAME --region $AWS_REGION --query 'serviceArns[]' --output text 2>/dev/null || echo "")

if [ -z "$SERVICES" ]; then
    echo "⚠️  没有找到运行中的服务"
else
    for SERVICE_ARN in $SERVICES; do
        SERVICE_NAME=$(echo $SERVICE_ARN | awk -F'/' '{print $NF}')
        STATUS=$(aws ecs describe-services --cluster $CLUSTER_NAME --services $SERVICE_NAME --region $AWS_REGION --query 'services[0].status' --output text 2>/dev/null || echo "unknown")
        DESIRED=$(aws ecs describe-services --cluster $CLUSTER_NAME --services $SERVICE_NAME --region $AWS_REGION --query 'services[0].desiredCount' --output text 2>/dev/null || echo "0")
        RUNNING=$(aws ecs describe-services --cluster $CLUSTER_NAME --services $SERVICE_NAME --region $AWS_REGION --query 'services[0].runningCount' --output text 2>/dev/null || echo "0")
        
        echo "📋 服务: $SERVICE_NAME"
        echo "   状态: $STATUS"
        echo "   期望副本数: $DESIRED"
        echo "   运行中副本数: $RUNNING"
        
        if [ "$DESIRED" != "$RUNNING" ] && [ "$DESIRED" != "0" ]; then
            echo "   ⚠️  副本数不匹配！期望 $DESIRED 但只有 $RUNNING 个在运行"
        elif [ "$DESIRED" = "0" ]; then
            echo "   ⚠️  服务已停止（期望副本数为0）"
        fi
        echo ""
    done
fi
echo ""

# 3. 检查ALB状态
echo "=========================================="
echo "⚖️  Application Load Balancer状态"
echo "=========================================="
ALB_ARN=$(aws elbv2 describe-load-balancers --region $AWS_REGION --query "LoadBalancers[?DNSName=='$ALB_DNS'].LoadBalancerArn" --output text 2>/dev/null || echo "")

if [ -z "$ALB_ARN" ]; then
    echo "⚠️  未找到ALB: $ALB_DNS"
    echo "   尝试查找所有ALB..."
    ALBS=$(aws elbv2 describe-load-balancers --region $AWS_REGION --query 'LoadBalancers[].{Name:LoadBalancerName,DNS:DNSName,State:State.Code}' --output table 2>/dev/null || echo "")
    if [ ! -z "$ALBS" ]; then
        echo "$ALBS"
    fi
else
    ALB_STATE=$(aws elbv2 describe-load-balancers --load-balancer-arns $ALB_ARN --region $AWS_REGION --query 'LoadBalancers[0].State.Code' --output text 2>/dev/null || echo "unknown")
    echo "✅ ALB状态: $ALB_STATE"
    echo "   DNS: $ALB_DNS"
    echo "   ARN: $ALB_ARN"
    
    # 检查目标组
    TARGET_GROUPS=$(aws elbv2 describe-target-groups --load-balancer-arn $ALB_ARN --region $AWS_REGION --query 'TargetGroups[].TargetGroupName' --output text 2>/dev/null || echo "")
    if [ ! -z "$TARGET_GROUPS" ]; then
        echo "   目标组:"
        for TG_NAME in $TARGET_GROUPS; do
            TG_ARN=$(aws elbv2 describe-target-groups --load-balancer-arn $ALB_ARN --region $AWS_REGION --query "TargetGroups[?TargetGroupName=='$TG_NAME'].TargetGroupArn" --output text 2>/dev/null)
            HEALTH=$(aws elbv2 describe-target-health --target-group-arn $TG_ARN --region $AWS_REGION --query 'TargetHealthDescriptions[]' 2>/dev/null || echo "[]")
            HEALTHY_COUNT=$(aws elbv2 describe-target-health --target-group-arn $TG_ARN --region $AWS_REGION --query 'TargetHealthDescriptions[?TargetHealth.State==`healthy`] | length(@)' --output text 2>/dev/null || echo "0")
            TOTAL_COUNT=$(aws elbv2 describe-target-health --target-group-arn $TG_ARN --region $AWS_REGION --query 'TargetHealthDescriptions | length(@)' --output text 2>/dev/null || echo "0")
            echo "     - $TG_NAME: $HEALTHY_COUNT/$TOTAL_COUNT 健康"
        done
    fi
fi
echo ""

# 4. 检查ECR仓库
echo "=========================================="
echo "📦 ECR镜像仓库状态"
echo "=========================================="
REPOS=$(aws ecr describe-repositories --region $AWS_REGION --query 'repositories[].repositoryName' --output text 2>/dev/null || echo "")

if [ -z "$REPOS" ]; then
    echo "⚠️  没有找到ECR仓库"
else
    echo "✅ 找到 $(echo $REPOS | wc -w) 个仓库:"
    for REPO in $REPOS; do
        IMAGES=$(aws ecr list-images --repository-name $REPO --region $AWS_REGION --query 'imageIds[].imageTag' --output text 2>/dev/null || echo "")
        IMAGE_COUNT=$(echo $IMAGES | wc -w)
        LATEST=$(aws ecr describe-images --repository-name $REPO --region $AWS_REGION --query 'sort_by(imageDetails,&imagePushedAt)[-1].imageTags[0]' --output text 2>/dev/null || echo "none")
        echo "   📦 $REPO: $IMAGE_COUNT 个镜像 (最新: $LATEST)"
    done
fi
echo ""

# 5. 测试ALB连接
echo "=========================================="
echo "🌐 网络连接测试"
echo "=========================================="
if [ ! -z "$ALB_DNS" ]; then
    echo "测试ALB连接: $ALB_DNS"
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 5 http://$ALB_DNS/health 2>/dev/null || echo "000")
    
    if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "301" ] || [ "$HTTP_CODE" = "302" ]; then
        echo "✅ ALB响应正常 (HTTP $HTTP_CODE)"
    elif [ "$HTTP_CODE" = "000" ]; then
        echo "❌ ALB无法连接 (连接超时或拒绝)"
    else
        echo "⚠️  ALB响应异常 (HTTP $HTTP_CODE)"
    fi
else
    echo "⚠️  未配置ALB DNS，跳过连接测试"
fi
echo ""

# 6. 检查CloudWatch日志组
echo "=========================================="
echo "📊 CloudWatch日志组"
echo "=========================================="
LOG_GROUPS=$(aws logs describe-log-groups --region $AWS_REGION --log-group-name-prefix "/ecs/drass" --query 'logGroups[].logGroupName' --output text 2>/dev/null || echo "")

if [ -z "$LOG_GROUPS" ]; then
    echo "⚠️  没有找到日志组"
else
    echo "✅ 找到 $(echo $LOG_GROUPS | wc -w) 个日志组:"
    for LOG_GROUP in $LOG_GROUPS; do
        STREAM_COUNT=$(aws logs describe-log-streams --log-group-name "$LOG_GROUP" --region $AWS_REGION --query 'logStreams | length(@)' --output text 2>/dev/null || echo "0")
        echo "   📝 $LOG_GROUP: $STREAM_COUNT 个日志流"
    done
fi
echo ""

# 7. 检查任务状态（如果有服务）
if [ ! -z "$SERVICES" ]; then
    echo "=========================================="
    echo "🔍 任务详细状态"
    echo "=========================================="
    for SERVICE_ARN in $SERVICES; do
        SERVICE_NAME=$(echo $SERVICE_ARN | awk -F'/' '{print $NF}')
        TASKS=$(aws ecs list-tasks --cluster $CLUSTER_NAME --service-name $SERVICE_NAME --region $AWS_REGION --query 'taskArns[]' --output text 2>/dev/null || echo "")
        
        if [ ! -z "$TASKS" ]; then
            echo "服务: $SERVICE_NAME"
            for TASK_ARN in $TASKS; do
                TASK_ID=$(echo $TASK_ARN | awk -F'/' '{print $NF}')
                TASK_STATUS=$(aws ecs describe-tasks --cluster $CLUSTER_NAME --tasks $TASK_ARN --region $AWS_REGION --query 'tasks[0].lastStatus' --output text 2>/dev/null || echo "unknown")
                TASK_HEALTH=$(aws ecs describe-tasks --cluster $CLUSTER_NAME --tasks $TASK_ARN --region $AWS_REGION --query 'tasks[0].healthStatus' --output text 2>/dev/null || echo "unknown")
                echo "   任务 $TASK_ID: $TASK_STATUS (健康: $TASK_HEALTH)"
            done
            echo ""
        fi
    done
fi

echo "=========================================="
echo "✅ 检查完成"
echo "=========================================="
