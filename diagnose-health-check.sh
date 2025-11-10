#!/bin/bash
# ALB健康检查失败诊断脚本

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

# 2. 获取所有目标组
echo "2️⃣ 获取目标组信息..."
TARGET_GROUPS=$(aws elbv2 describe-target-groups --load-balancer-arn $ALB_ARN --region $AWS_REGION --query 'TargetGroups[].[TargetGroupName,TargetGroupArn]' --output text)

echo "找到的目标组:"
echo "$TARGET_GROUPS" | while read TG_NAME TG_ARN; do
    echo "  - $TG_NAME"
done
echo ""

# 3. 详细检查每个目标组
echo "$TARGET_GROUPS" | while read TG_NAME TG_ARN; do
    if [ -z "$TG_NAME" ] || [ -z "$TG_ARN" ]; then
        continue
    fi
    
    echo "=========================================="
    echo "📋 目标组: $TG_NAME"
    echo "=========================================="
    
    # 获取目标组配置
    echo "健康检查配置:"
    aws elbv2 describe-target-groups --target-group-arns $TG_ARN --region $AWS_REGION --query 'TargetGroups[0].{Protocol:HealthCheckProtocol,Port:HealthCheckPort,Path:HealthCheckPath,Interval:HealthCheckIntervalSeconds,Timeout:HealthCheckTimeoutSeconds,HealthyThreshold:HealthyThresholdCount,UnhealthyThreshold:UnhealthyThresholdCount}' --output table
    
    echo ""
    echo "目标组端口:"
    PORT=$(aws elbv2 describe-target-groups --target-group-arns $TG_ARN --region $AWS_REGION --query 'TargetGroups[0].Port' --output text)
    PROTOCOL=$(aws elbv2 describe-target-groups --target-group-arns $TG_ARN --region $AWS_REGION --query 'TargetGroups[0].Protocol' --output text)
    echo "  端口: $PORT"
    echo "  协议: $PROTOCOL"
    echo ""
    
    # 获取目标健康状态
    echo "目标健康状态:"
    TARGETS=$(aws elbv2 describe-target-health --target-group-arn $TG_ARN --region $AWS_REGION --query 'TargetHealthDescriptions[]' --output json)
    
    if [ "$TARGETS" = "[]" ] || [ -z "$TARGETS" ]; then
        echo "  ⚠️  没有注册的目标"
    else
        echo "$TARGETS" | jq -r '.[] | "  ID: \(.Target.Id)\n  端口: \(.Target.Port)\n  状态: \(.TargetHealth.State)\n  原因: \(.TargetHealth.Reason // "N/A")\n  描述: \(.TargetHealth.Description // "N/A")\n"'
        
        # 统计健康状态
        HEALTHY=$(echo "$TARGETS" | jq '[.[] | select(.TargetHealth.State=="healthy")] | length')
        UNHEALTHY=$(echo "$TARGETS" | jq '[.[] | select(.TargetHealth.State=="unhealthy")] | length')
        TOTAL=$(echo "$TARGETS" | jq 'length')
        
        echo "  统计: $HEALTHY/$TOTAL 健康, $UNHEALTHY/$TOTAL 不健康"
        
        # 获取ECS任务信息
        echo ""
        echo "关联的ECS任务:"
        for TARGET_ID in $(echo "$TARGETS" | jq -r '.[].Target.Id'); do
            echo "  检查目标: $TARGET_ID"
            
            # 尝试从目标ID找到ECS任务
            # 目标ID通常是私有IP地址
            TASK_IP=$TARGET_ID
            
            # 查找使用这个IP的任务
            ALL_TASKS=$(aws ecs list-tasks --cluster $CLUSTER_NAME --region $AWS_REGION --query 'taskArns[]' --output text)
            
            for TASK_ARN in $ALL_TASKS; do
                TASK_INFO=$(aws ecs describe-tasks --cluster $CLUSTER_NAME --tasks $TASK_ARN --region $AWS_REGION --query 'tasks[0]' --output json 2>/dev/null || echo "{}")
                TASK_IP_FROM_TASK=$(echo "$TASK_INFO" | jq -r '.attachments[0].details[] | select(.name=="privateIPv4Address") | .value' 2>/dev/null || echo "")
                
                if [ "$TASK_IP_FROM_TASK" = "$TASK_IP" ]; then
                    TASK_ID=$(echo $TASK_ARN | awk -F'/' '{print $NF}')
                    SERVICE_NAME=$(echo "$TASK_INFO" | jq -r '.group' | sed 's/service:\(.*\)/\1/')
                    LAST_STATUS=$(echo "$TASK_INFO" | jq -r '.lastStatus')
                    HEALTH_STATUS=$(echo "$TASK_INFO" | jq -r '.healthStatus // "unknown"')
                    
                    echo "    ✅ 找到任务: $TASK_ID"
                    echo "       服务: $SERVICE_NAME"
                    echo "       状态: $LAST_STATUS"
                    echo "       健康: $HEALTH_STATUS"
                    
                    # 获取任务的最新日志
                    echo "       最新日志 (最后5行):"
                    CONTAINER_NAME=$(echo "$TASK_INFO" | jq -r '.containers[0].name // "unknown"')
                    LOG_GROUP=$(echo "$TASK_INFO" | jq -r '.containers[0].logConfiguration.options."awslogs-group" // ""')
                    
                    if [ ! -z "$LOG_GROUP" ] && [ "$LOG_GROUP" != "null" ]; then
                        LATEST_STREAM=$(aws logs describe-log-streams --log-group-name "$LOG_GROUP" --region $AWS_REGION --order-by LastEventTime --descending --max-items 1 --query 'logStreams[0].logStreamName' --output text 2>/dev/null || echo "")
                        if [ ! -z "$LATEST_STREAM" ] && [ "$LATEST_STREAM" != "None" ]; then
                            aws logs get-log-events --log-group-name "$LOG_GROUP" --log-stream-name "$LATEST_STREAM" --region $AWS_REGION --limit 5 --query 'events[*].message' --output text 2>/dev/null | head -5 | sed 's/^/         /' || echo "        无法获取日志"
                        fi
                    fi
                    break
                fi
            done
        done
    fi
    echo ""
done

# 4. 检查安全组配置
echo "=========================================="
echo "🛡️  安全组配置检查"
echo "=========================================="

# 获取ALB安全组
ALB_SG=$(aws elbv2 describe-load-balancers --load-balancer-arns $ALB_ARN --region $AWS_REGION --query 'LoadBalancers[0].SecurityGroups[]' --output text)

echo "ALB安全组: $ALB_SG"
echo "ALB安全组规则:"
aws ec2 describe-security-groups --group-ids $ALB_SG --region $AWS_REGION --query 'SecurityGroups[0].{Inbound:IpPermissions,Outbound:IpPermissionsEgress}' --output json | jq '.'
echo ""

# 获取ECS任务的安全组（从服务配置获取）
SERVICES=$(aws ecs list-services --cluster $CLUSTER_NAME --region $AWS_REGION --query 'serviceArns[]' --output text)

for SERVICE_ARN in $SERVICES; do
    SERVICE_NAME=$(echo $SERVICE_ARN | awk -F'/' '{print $NF}')
    SERVICE_INFO=$(aws ecs describe-services --cluster $CLUSTER_NAME --services $SERVICE_NAME --region $AWS_REGION --query 'services[0]' --output json)
    
    TASK_DEF=$(echo "$SERVICE_INFO" | jq -r '.taskDefinition')
    NETWORK_CONFIG=$(echo "$SERVICE_INFO" | jq -r '.networkConfiguration.awsvpcConfiguration')
    
    if [ "$NETWORK_CONFIG" != "null" ]; then
        SG=$(echo "$NETWORK_CONFIG" | jq -r '.securityGroups[]')
        SUBNETS=$(echo "$NETWORK_CONFIG" | jq -r '.subnets[]')
        
        echo "服务: $SERVICE_NAME"
        echo "  安全组: $SG"
        echo "  子网: $SUBNETS"
        
        if [ ! -z "$SG" ]; then
            echo "  安全组规则:"
            aws ec2 describe-security-groups --group-ids $SG --region $AWS_REGION --query 'SecurityGroups[0].{Inbound:IpPermissions,Outbound:IpPermissionsEgress}' --output json | jq '.' || echo "    无法获取安全组信息"
        fi
        echo ""
    fi
done

# 5. 健康检查路径测试建议
echo "=========================================="
echo "💡 诊断建议"
echo "=========================================="
echo ""
echo "常见健康检查失败原因:"
echo "1. 应用未在健康检查端口监听"
echo "2. 健康检查路径返回非200状态码"
echo "3. 安全组阻止ALB访问ECS任务"
echo "4. 应用启动时间过长，超时"
echo "5. 健康检查间隔/超时配置不当"
echo ""
echo "建议检查:"
echo "- 确认应用是否在目标端口运行"
echo "- 确认健康检查路径是否正确响应"
echo "- 检查安全组是否允许ALB → ECS的流量"
echo "- 查看ECS任务日志是否有错误"
echo ""

