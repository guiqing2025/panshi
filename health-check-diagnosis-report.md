# ALB健康检查失败诊断报告

**生成时间**: 2025-10-28  
**AWS账户**: 596696216446  
**区域**: cn-north-1  

## 🔍 问题摘要

ALB目标组中的所有目标都显示为不健康，导致无法将流量转发到ECS任务。

### 目标组状态

#### drass-api-tg (API服务)
- **健康检查配置**:
  - 协议: HTTP
  - 端口: 8000 (traffic-port)
  - 路径: `/health`
  - 间隔: 30秒
  - 超时: 5秒
  - 健康阈值: 2次
  - 不健康阈值: 3次

- **目标状态**:
  - 目标1: `10.0.2.96:8000` - **UNHEALTHY** (Health checks failed)
  - 目标2: `10.0.1.97:8000` - **DRAINING** (正在注销)

#### drass-frontend-tg (前端服务)
- **健康检查配置**:
  - 协议: HTTP
  - 端口: 80 (traffic-port)
  - 路径: `/` (默认)
  - 间隔: 30秒
  - 超时: 5秒

- **目标状态**:
  - 目标1: `10.0.1.132:80` - **DRAINING** (正在注销)
  - 目标2: `10.0.2.206:80` - **DRAINING** (正在注销)
  - 目标3: `172.31.40.202:80` - **UNHEALTHY** (Request timed out)

## 📊 ECS任务状态

### drass-api 服务
- **任务状态**: RUNNING
- **健康状态**: UNHEALTHY ⚠️
- **容器状态**: RUNNING
- **私有IP**: 10.0.2.96
- **端口映射**: ⚠️ **空数组 []** (关键问题！)

任务定义中有端口映射配置：
```json
{
  "containerPort": 8000,
  "hostPort": 8000,
  "protocol": "tcp"
}
```

但运行中的任务显示 `networkBindings` 为空数组，这表明：
- 端口没有正确映射
- ALB无法连接到容器端口

## 🔎 根本原因分析

### 1. 端口映射问题（最可能）
- 任务定义有端口映射配置
- 但运行中的任务没有端口绑定
- 在awsvpc网络模式下，这可能导致健康检查失败

### 2. 应用启动问题
- 日志显示："DRASS API is running on AWS China ECR"
- 但缺少应用启动的完整日志（如FastAPI启动信息）
- 应用可能没有正确监听8000端口

### 3. 健康检查路径问题
- 健康检查路径：`/health`
- 需要确认应用是否实现了这个端点

### 4. 安全组配置
- 需要确认ALB安全组是否允许出站到ECS任务
- 需要确认ECS任务安全组是否允许来自ALB的入站流量

## 🛠️ 修复建议

### 修复步骤1: 检查应用日志
```bash
# 查看完整的应用启动日志
aws logs tail /ecs/drass-api --since 2h --region cn-north-1 --follow
```

**确认事项**:
- 应用是否成功启动？
- 是否在8000端口监听？
- 是否有错误信息？

### 修复步骤2: 验证端口映射
```bash
# 检查任务定义
TASK_DEF=$(aws ecs describe-services --cluster drass-cluster --services drass-api --region cn-north-1 --query 'services[0].taskDefinition' --output text)
aws ecs describe-task-definition --task-definition $TASK_DEF --region cn-north-1 --query 'taskDefinition.containerDefinitions[0].portMappings'

# 检查运行中的任务
TASK_ARN=$(aws ecs list-tasks --cluster drass-cluster --service-name drass-api --region cn-north-1 --query 'taskArns[0]' --output text)
aws ecs describe-tasks --cluster drass-cluster --tasks $TASK_ARN --region cn-north-1 --query 'tasks[0].containers[0].networkBindings'
```

**如果端口映射为空**:
- 检查任务定义中的网络模式配置
- 确认awsvpc配置正确
- 可能需要重新创建任务定义

### 修复步骤3: 测试健康检查端点
```bash
# 从ECS任务内部测试（需要通过SSH或exec）
# 或者查看应用代码，确认/health端点存在

# 检查应用代码中的健康检查端点
grep -r "/health" /path/to/app/code
```

### 修复步骤4: 检查安全组规则
```bash
# 获取ALB安全组
ALB_SG=$(aws elbv2 describe-load-balancers --region cn-north-1 --query "LoadBalancers[?DNSName=='drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn'].SecurityGroups[0]" --output text)

# 获取ECS任务安全组
SERVICE_INFO=$(aws ecs describe-services --cluster drass-cluster --services drass-api --region cn-north-1 --output json)
ECS_SG=$(echo "$SERVICE_INFO" | jq -r '.services[0].networkConfiguration.awsvpcConfiguration.securityGroups[0]')

# 检查ALB安全组出站规则（应该允许到ECS任务的流量）
aws ec2 describe-security-groups --group-ids $ALB_SG --region cn-north-1 --query 'SecurityGroups[0].IpPermissionsEgress'

# 检查ECS安全组入站规则（应该允许来自ALB的流量）
aws ec2 describe-security-groups --group-ids $ECS_SG --region cn-north-1 --query 'SecurityGroups[0].IpPermissions'
```

**需要确认**:
- ALB安全组出站规则允许访问ECS任务端口（8000）
- ECS任务安全组入站规则允许来自ALB安全组的流量

### 修复步骤5: 强制重新部署
```bash
# 强制重新部署服务，使用新的任务定义
aws ecs update-service \
  --cluster drass-cluster \
  --service drass-api \
  --force-new-deployment \
  --region cn-north-1
```

### 修复步骤6: 临时解决方案 - 使用简单健康检查
如果应用没有`/health`端点，可以：
1. 修改健康检查路径为`/`
2. 或者在应用中添加`/health`端点

## 📝 检查清单

- [ ] 应用是否在8000端口监听？
- [ ] `/health`端点是否存在并返回200？
- [ ] 端口映射是否正确配置？
- [ ] 安全组规则是否允许ALB→ECS流量？
- [ ] 应用启动日志是否有错误？
- [ ] 任务定义网络模式是否正确（awsvpc）？
- [ ] 服务是否使用正确的任务定义？

## 🔗 相关资源

- **检查脚本**: `./check-aws-status.sh`
- **诊断脚本**: `./diagnose-health-check-simple.sh`
- **状态摘要**: `aws-status-summary.md`

## ⚠️ 紧急修复建议

如果服务完全无法访问，建议：

1. **检查应用镜像**: 确认镜像中包含应用代码并且可以正常启动
2. **简化健康检查**: 临时将健康检查路径改为`/`，端口改为应用实际端口
3. **查看完整日志**: 获取应用启动的完整日志，确认是否有错误
4. **测试任务**: 创建一个测试任务，手动验证应用是否正常

---

**下一步**: 运行诊断命令，获取详细的日志和配置信息，然后根据发现的问题进行修复。

