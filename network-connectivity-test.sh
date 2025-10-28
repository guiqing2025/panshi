#!/bin/bash

# ALB网络连通性测试脚本
# 用于诊断ALB到ECS的网络问题

echo "=== ALB网络连通性诊断报告 ==="
echo "时间: $(date)"
echo "区域: cn-north-1"
echo ""

# 1. ALB基本信息
echo "=== 1. ALB基本信息 ==="
ALB_DNS="drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn"
echo "ALB DNS: $ALB_DNS"
echo "ALB IP: $(dig +short $ALB_DNS)"
echo ""

# 2. 测试ALB连接
echo "=== 2. ALB连接测试 ==="
echo "测试ALB端口80连接..."
timeout 10 telnet $ALB_DNS 80 << EOF
GET /health HTTP/1.1
Host: $ALB_DNS

EOF
echo ""

# 3. 测试ALB HTTP请求
echo "=== 3. ALB HTTP请求测试 ==="
echo "测试GET /health请求..."
timeout 10 curl -v -w "\n响应时间: %{time_total}s\nHTTP状态: %{http_code}\n" http://$ALB_DNS/health
echo ""

# 4. 测试域名访问
echo "=== 4. 域名访问测试 ==="
DOMAIN="drass.rockyai.cn"
echo "测试域名: $DOMAIN"
echo "域名IP: $(dig +short $DOMAIN)"
echo "测试域名HTTP请求..."
timeout 10 curl -v -w "\n响应时间: %{time_total}s\nHTTP状态: %{http_code}\n" http://$DOMAIN/health
echo ""

# 5. 检查目标组健康状态
echo "=== 5. 目标组健康状态 ==="
aws elbv2 describe-target-health \
  --target-group-arn arn:aws-cn:elasticloadbalancing:cn-north-1:596696216446:targetgroup/drass-frontend-tg/d117f5fdd04373da \
  --region cn-north-1 \
  --query 'TargetHealthDescriptions[*].{Target:Target.Id,Port:Target.Port,Health:TargetHealth.State,Reason:TargetHealth.Reason}' \
  --output table
echo ""

# 6. 检查ECS任务状态
echo "=== 6. ECS任务状态 ==="
TASK_ARN=$(aws ecs list-tasks --cluster drass-cluster --service-name drass-frontend --region cn-north-1 --query 'taskArns[0]' --output text)
echo "任务ARN: $TASK_ARN"
aws ecs describe-tasks \
  --cluster drass-cluster \
  --tasks $TASK_ARN \
  --region cn-north-1 \
  --query 'tasks[0].{TaskDefinition:taskDefinitionArn,LastStatus:lastStatus,NetworkMode:networkMode,Containers:containers[0].{Name:name,LastStatus:lastStatus,NetworkBindings:networkBindings}}' \
  --output json
echo ""

# 7. 检查安全组配置
echo "=== 7. 安全组配置 ==="
echo "ALB安全组 (sg-054c9e760724429a4):"
aws ec2 describe-security-groups \
  --group-ids sg-054c9e760724429a4 \
  --region cn-north-1 \
  --query 'SecurityGroups[0].IpPermissions[*].{Port:FromPort,Protocol:IpProtocol,Source:IpRanges[0].CidrIp}' \
  --output table
echo ""

echo "ECS安全组 (sg-0415b9deaae170c6c):"
aws ec2 describe-security-groups \
  --group-ids sg-0415b9deaae170c6c \
  --region cn-north-1 \
  --query 'SecurityGroups[0].IpPermissions[*].{Port:FromPort,Protocol:IpProtocol,Source:IpRanges[0].CidrIp}' \
  --output table
echo ""

# 8. 网络路由测试
echo "=== 8. 网络路由测试 ==="
echo "测试到ALB的路由..."
traceroute -m 10 $ALB_DNS
echo ""

echo "=== 诊断完成 ==="
echo "如果ALB连接成功但请求超时，可能是AWS中国区域网络限制问题"
echo "建议联系AWS支持团队检查ALB到ECS的网络连通性"
