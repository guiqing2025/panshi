#!/bin/bash
# ALB健康检查失败诊断脚本（简化版）

set -e

AWS_REGION="cn-north-1"
CLUSTER_NAME="drass-cluster"
ALB_DNS="drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn"

echo "=========================================="
echo "🔍 ALB健康检查失败诊断"
echo "=========================================="
echo ""

# 1. 获取ALB信息
echo "1️⃣ 获取ALB信息..."
ALB_ARN=$(aws elbv2 describe-load-balancers --region $AWS_REGION --query "LoadBalancers[?DNSName=='$ALB_DNS'].LoadBalancerArn" --output text)

if [ -z "$ALB_ARN" ]; then
    echo "❌ 未找到ALB"
    exit 1
fi

echo "✅ ALB ARN: $ALB_ARN"
echo ""

# 2. 获取所有目标组ARN
echo "2️⃣ 获取目标组信息..."
TG_ARNS=$(aws elbv2 describe-target-groups --load-balancer-arn $ALB_ARN --region $AWS_REGION --query 'TargetGroups[].TargetGroupArn' --output text)

echo "找到的目标组:"
for TG_ARN in $TG_ARNS; do
    TG_NAME=$(aws elbv2 describe-target-groups --target-group-arns $TG_ARN --region $AWS_REGION --query 'TargetGroups[0].TargetGroupName' --output text)
    echo "  - $TG_NAME ($TG_ARN)"
done
echo ""

# 3. 详细检查每个目标组
for TG_ARN in $TG_ARNS; do
    TG_NAME=$(aws elbv2 describe-target-groups --target-group-arns $TG_ARN --region $AWS_REGION --query 'TargetGroups[0].TargetGroupName' --output text)
    
    echo "=========================================="
    echo "📋 目标组: $TG_NAME"
    echo "=========================================="
    
    # 获取目标组配置
    echo "健康检查配置:"
    aws elbv2 describe-target-groups --target-group-arns $TG_ARN --region $AWS_REGION \
        --query 'TargetGroups[0].{
            Protocol:HealthCheckProtocol,
            Port:HealthCheckPort,
            Path:HealthCheckPath,
            Interval:HealthCheckIntervalSeconds,
            Timeout:HealthCheckTimeoutSeconds,
            HealthyThreshold:HealthyThresholdCount,
            UnhealthyThreshold:UnhealthyThresholdCount,
            TargetPort:Port,
            TargetProtocol:Protocol
        }' --output table
    
    PORT=$(aws elbv2 describe-target-groups --target-group-arns $TG_ARN --region $AWS_REGION --query 'TargetGroups[0].Port' --output text)
    HEALTH_PORT=$(aws elbv2 describe-target-groups --target-group-arns $TG_ARN --region $AWS_REGION --query 'TargetGroups[0].HealthCheckPort' --output text)
    HEALTH_PATH=$(aws elbv2 describe-target-groups --target-group-arns $TG_ARN --region $AWS_REGION --query 'TargetGroups[0].HealthCheckPath' --output text)
    
    echo ""
    echo "目标端口: $PORT"
    echo "健康检查端口: $HEALTH_PORT"
    echo "健康检查路径: $HEALTH_PATH"
    echo ""
    
    # 获取目标健康状态
    echo "目标健康状态:"
    TARGET_HEALTH=$(aws elbv2 describe-target-health --target-group-arn $TG_ARN --region $AWS_REGION --output json)
    
    TARGET_COUNT=$(echo "$TARGET_HEALTH" | jq '.TargetHealthDescriptions | length')
    
    if [ "$TARGET_COUNT" = "0" ]; then
        echo "  ⚠️  没有注册的目标"
    else
        echo "$TARGET_HEALTH" | jq -r '.TargetHealthDescriptions[] | "  • 目标ID: \(.Target.Id)\n    端口: \(.Target.Port)\n    状态: \(.TargetHealth.State)\n    原因: \(.TargetHealth.Reason // "N/A")\n    描述: \(.TargetHealth.Description // "N/A")\n"'
        
        # 统计
        HEALTHY_COUNT=$(echo "$TARGET_HEALTH" | jq '[.TargetHealthDescriptions[] | select(.TargetHealth.State=="healthy")] | length')
        UNHEALTHY_COUNT=$(echo "$TARGET_HEALTH" | jq '[.TargetHealthDescriptions[] | select(.TargetHealth.State=="unhealthy")] | length')
        
        echo ""
        echo "  统计: $HEALTHY_COUNT/$TARGET_COUNT 健康, $UNHEALTHY_COUNT/$TARGET_COUNT 不健康"
        
        # 分析不健康的原因
        echo ""
        echo "不健康原因分析:"
        echo "$TARGET_HEALTH" | jq -r '.TargetHealthDescriptions[] | select(.TargetHealth.State=="unhealthy") | "  • \(.Target.Id): \(.TargetHealth.Reason) - \(.TargetHealth.Description)"' | sort | uniq -c
    fi
    echo ""
done

# 4. 检查ECS任务状态
echo "=========================================="
echo "📦 ECS任务状态"
echo "=========================================="

SERVICES=$(aws ecs list-services --cluster $CLUSTER_NAME --region $AWS_REGION --query 'serviceArns[]' --output text)

for SERVICE_ARN in $SERVICES; do
    SERVICE_NAME=$(echo $SERVICE_ARN | awk -F'/' '{print $NF}')
    
    echo "服务: $SERVICE_NAME"
    
    # 获取任务
    TASKS=$(aws ecs list-tasks --cluster $CLUSTER_NAME --service-name $SERVICE_NAME --region $AWS_REGION --query 'taskArns[]' --output text)
    
    if [ -z "$TASKS" ]; then
        echo "  ⚠️  没有运行中的任务"
    else
        for TASK_ARN in $TASKS; do
            TASK_ID=$(echo $TASK_ARN | awk -F'/' '{print $NF}')
            
            # 获取任务详情
            TASK_INFO=$(aws ecs describe-tasks --cluster $CLUSTER_NAME --tasks $TASK_ARN --region $AWS_REGION --query 'tasks[0]' --output json)
            
            LAST_STATUS=$(echo "$TASK_INFO" | jq -r '.lastStatus // "unknown"')
            HEALTH_STATUS=$(echo "$TASK_INFO" | jq -r '.healthStatus // "unknown"')
            TASK_IP=$(echo "$TASK_INFO" | jq -r '.attachments[0].details[] | select(.name=="privateIPv4Address") | .value' | head -1)
            
            # 获取容器端口映射
            CONTAINER_PORT=$(echo "$TASK_INFO" | jq -r '.containers[0].networkBindings[0].containerPort // "unknown"')
            HOST_PORT=$(echo "$TASK_INFO" | jq -r '.containers[0].networkBindings[0].hostPort // "unknown"')
            
            echo "  任务ID: $TASK_ID"
            echo "    状态: $LAST_STATUS"
            echo "    健康状态: $HEALTH_STATUS"
            echo "    私有IP: $TASK_IP"
            echo "    容器端口: $CONTAINER_PORT"
            echo "    主机端口: $HOST_PORT"
            
            # 获取最新日志
            LOG_GROUP=$(echo "$TASK_INFO" | jq -r '.containers[0].logConfiguration.options."awslogs-group" // empty')
            
            if [ ! -z "$LOG_GROUP" ] && [ "$LOG_GROUP" != "null" ]; then
                echo "    日志组: $LOG_GROUP"
                LATEST_STREAM=$(aws logs describe-log-streams \
                    --log-group-name "$LOG_GROUP" \
                    --region $AWS_REGION \
                    --order-by LastEventTime \
                    --descending \
                    --max-items 1 \
                    --query 'logStreams[0].logStreamName' \
                    --output text 2>/dev/null || echo "")
                
                if [ ! -z "$LATEST_STREAM" ] && [ "$LATEST_STREAM" != "None" ] && [ "$LATEST_STREAM" != "null" ]; then
                    echo "    最新日志 (最后3行):"
                    aws logs get-log-events \
                        --log-group-name "$LOG_GROUP" \
                        --log-stream-name "$LATEST_STREAM" \
                        --region $AWS_REGION \
                        --limit 3 \
                        --query 'events[*].message' \
                        --output text 2>/dev/null | \
                        tail -3 | sed 's/^/       /' || echo "      无法获取日志"
                fi
            fi
            echo ""
        done
    fi
done

# 5. 检查安全组
echo "=========================================="
echo "🛡️  安全组配置"
echo "=========================================="

ALB_SG=$(aws elbv2 describe-load-balancers --load-balancer-arns $ALB_ARN --region $AWS_REGION --query 'LoadBalancers[0].SecurityGroups[0]' --output text)

echo "ALB安全组: $ALB_SG"
echo ""
echo "ALB安全组入站规则:"
aws ec2 describe-security-groups --group-ids $ALB_SG --region $AWS_REGION \
    --query 'SecurityGroups[0].IpPermissions[*].{Port:FromPort,Protocol:IpProtocol,Source:IpRanges[*].CidrIp}' \
    --output table

echo ""
echo "ALB安全组出站规则:"
aws ec2 describe-security-groups --group-ids $ALB_SG --region $AWS_REGION \
    --query 'SecurityGroups[0].IpPermissionsEgress[*].{Port:FromPort,Protocol:IpProtocol,Destination:IpRanges[*].CidrIp}' \
    --output table

echo ""

# 获取ECS服务的安全组
echo "ECS服务安全组配置:"
for SERVICE_ARN in $SERVICES; do
    SERVICE_NAME=$(echo $SERVICE_ARN | awk -F'/' '{print $NF}')
    SERVICE_INFO=$(aws ecs describe-services --cluster $CLUSTER_NAME --services $SERVICE_NAME --region $AWS_REGION --output json)
    
    SG_IDS=$(echo "$SERVICE_INFO" | jq -r '.services[0].networkConfiguration.awsvpcConfiguration.securityGroups[]? // empty')
    
    if [ ! -z "$SG_IDS" ]; then
        echo ""
        echo "服务: $SERVICE_NAME"
        for SG_ID in $SG_IDS; do
            echo "  安全组: $SG_ID"
            echo "  入站规则:"
            aws ec2 describe-security-groups --group-ids $SG_ID --region $AWS_REGION \
                --query 'SecurityGroups[0].IpPermissions[*].{Port:FromPort,Protocol:IpProtocol,Source:IpRanges[*].CidrIp}' \
                --output table 2>/dev/null || echo "    无法获取"
        done
    fi
done

echo ""
echo "=========================================="
echo "💡 诊断建议"
echo "=========================================="
echo ""
echo "根据检查结果，常见问题包括:"
echo "1. 健康检查路径不匹配 - 确认应用是否在 /health 路径响应"
echo "2. 端口不匹配 - 确认目标组端口和容器端口一致"
echo "3. 安全组规则 - 确认ALB可以访问ECS任务端口"
echo "4. 应用启动问题 - 检查任务日志是否有错误"
echo "5. 网络连通性 - 确认VPC和子网配置正确"
echo ""

