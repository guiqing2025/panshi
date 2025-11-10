# AWS上线问题清单

**生成时间**: 2025-10-28  
**AWS账户**: 596696216446  
**区域**: cn-north-1 (中国北京)  

---

## 🔴 严重问题（阻止服务运行）

### 1. 端口配置不一致 ⚠️ **最关键问题**

**问题描述**:
- **Dockerfile.prod**: 暴露和启动端口都是 `8888`
  ```dockerfile
  EXPOSE 8888
  CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8888", "--workers", "4"]
  ```

- **任务定义环境变量**: `PORT=8000`
  ```json
  "Environment": [
    {"name": "PORT", "value": "8000"},
    {"name": "HOST", "value": "0.0.0.0"}
  ]
  ```

- **目标组端口**: `8000`

**影响**:
- 应用在容器内监听8888端口，但目标组期望8000端口
- ALB健康检查访问8000端口，但应用不在8000端口监听
- 健康检查失败 → 流量无法转发

**修复方案**:
```bash
# 方案1: 修改Dockerfile，使用8000端口（推荐）
# 修改 Dockerfile.prod
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]

# 然后重新构建和推送镜像
docker build -f services/main-app/Dockerfile.prod -t drass-api:latest .
docker tag drass-api:latest 596696216446.dkr.ecr.cn-north-1.amazonaws.com.cn/drass-api:latest
docker push 596696216446.dkr.ecr.cn-north-1.amazonaws.com.cn/drass-api:latest

# 方案2: 修改任务定义，使用8888端口
# 修改环境变量 PORT=8888
# 修改目标组端口为8888
```

---

### 2. 端口映射丢失（运行时问题）

**问题描述**:
- 任务定义中配置了端口映射：`containerPort: 8000, hostPort: 8000`
- 但运行中的任务显示：`networkBindings: []` (空数组)
- 在awsvpc网络模式下，端口映射应该自动处理

**可能原因**:
1. 任务定义配置错误
2. 网络配置问题
3. ECS服务配置问题

**检查命令**:
```bash
# 检查任务定义
TASK_DEF=$(aws ecs describe-services --cluster drass-cluster --services drass-api --region cn-north-1 --query 'services[0].taskDefinition' --output text)
aws ecs describe-task-definition --task-definition $TASK_DEF --region cn-north-1 --query 'taskDefinition.containerDefinitions[0].portMappings'

# 检查运行中任务的网络绑定
TASK_ARN=$(aws ecs list-tasks --cluster drass-cluster --service-name drass-api --region cn-north-1 --query 'taskArns[0]' --output text)
aws ecs describe-tasks --cluster drass-cluster --tasks $TASK_ARN --region cn-north-1 --query 'tasks[0].containers[0].networkBindings'
```

**修复方案**:
- 确认任务定义中的网络模式为 `awsvpc`
- 确认端口映射配置正确
- 重新创建任务定义并更新服务

---

### 3. 应用启动日志不完整

**问题描述**:
- CloudWatch日志只显示: "DRASS API is running on AWS China ECR"
- 缺少FastAPI/Uvicorn的启动日志
- 无法确认应用是否成功启动并监听端口

**可能原因**:
1. 应用启动失败但容器继续运行
2. 日志输出被重定向或缓冲
3. 启动脚本执行失败

**检查命令**:
```bash
# 查看完整日志
aws logs tail /ecs/drass-api --since 2h --region cn-north-1 --follow

# 检查是否有错误
aws logs tail /ecs/drass-api --since 2h --region cn-north-1 | grep -i error
```

**修复方案**:
- 检查Docker镜像中的启动命令
- 确认PYTHONUNBUFFERED=1环境变量已设置
- 添加更多启动日志输出

---

### 4. 健康检查失败

**问题描述**:
- **API目标组**: 0/2 健康
  - 目标1: `10.0.2.96:8000` - Health checks failed
  - 目标2: `10.0.1.97:8000` - Draining (正在注销)
- **前端目标组**: 0/3 健康
  - 多个目标: Request timed out

**健康检查配置**:
- 协议: HTTP
- 端口: 8000 (traffic-port，即使用目标端口)
- 路径: `/health`
- 间隔: 30秒
- 超时: 5秒

**根本原因**:
- 应用不在8000端口监听（实际在8888）
- 或应用未启动成功
- 或安全组阻止访问

**修复方案**:
1. 修复端口不一致问题（见问题1）
2. 确认/health端点存在并返回200
3. 检查安全组规则

---

## 🟡 中等问题（影响功能）

### 5. 任务健康状态显示UNHEALTHY

**问题描述**:
- ECS任务状态: `RUNNING`
- 任务健康状态: `UNHEALTHY`
- 容器状态: `RUNNING`

**可能原因**:
- ECS容器健康检查失败
- 任务定义中可能配置了容器健康检查，但检查失败

**检查命令**:
```bash
aws ecs describe-tasks --cluster drass-cluster --tasks <TASK_ARN> --region cn-north-1 --query 'tasks[0].healthStatus'
```

**修复方案**:
- 检查任务定义中的健康检查配置
- 确认健康检查命令正确
- 或移除容器级别的健康检查，依赖ALB健康检查

---

### 6. 安全组配置可能不正确

**问题描述**:
- ALB无法访问ECS任务的端口
- 可能是安全组规则阻止了流量

**需要检查**:
- ALB安全组的出站规则是否允许访问ECS任务端口
- ECS任务安全组的入站规则是否允许来自ALB的流量

**检查命令**:
```bash
# 获取ALB安全组
ALB_SG=$(aws elbv2 describe-load-balancers --region cn-north-1 --query "LoadBalancers[?DNSName=='drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn'].SecurityGroups[0]" --output text)

# 获取ECS任务安全组
SERVICE_INFO=$(aws ecs describe-services --cluster drass-cluster --services drass-api --region cn-north-1 --output json)
ECS_SG=$(echo "$SERVICE_INFO" | jq -r '.services[0].networkConfiguration.awsvpcConfiguration.securityGroups[0]')

# 检查规则
aws ec2 describe-security-groups --group-ids $ALB_SG --region cn-north-1
aws ec2 describe-security-groups --group-ids $ECS_SG --region cn-north-1
```

**修复方案**:
- ALB安全组出站规则：允许到ECS安全组的流量，端口8000
- ECS安全组入站规则：允许来自ALB安全组的流量，端口8000

---

### 7. 前端服务副本数不匹配

**问题描述**:
- `drass-frontend` 服务期望1个副本，但实际0个在运行
- 服务状态: ACTIVE，但运行中副本数: 0

**检查命令**:
```bash
aws ecs describe-services --cluster drass-cluster --services drass-frontend --region cn-north-1 --query 'services[0].{Desired:desiredCount,Running:runningCount,Events:events[0:3]}'
```

**修复方案**:
- 检查服务事件，查看为什么任务无法启动
- 检查任务定义是否正确
- 检查资源限制（CPU/内存）
- 强制重新部署服务

---

## 🟢 轻微问题（优化项）

### 8. 镜像标签缺失

**问题描述**:
- ECR镜像没有标签（Tags: null）
- 只有latest标签，不利于版本管理

**修复方案**:
```bash
# 推送时添加版本标签
docker tag drass-api:latest 596696216446.dkr.ecr.cn-north-1.amazonaws.com.cn/drass-api:v1.0.0
docker push 596696216446.dkr.ecr.cn-north-1.amazonaws.com.cn/drass-api:v1.0.0
```

---

### 9. 外部网络访问失败

**问题描述**:
- ALB无法从外部访问（HTTP 000 - 连接超时）
- 根据之前的技术支持报告，可能是AWS中国区域的网络限制

**可能原因**:
1. AWS中国区域网络策略限制
2. 安全组规则不允许外部访问
3. ALB未配置公网访问

**修复方案**:
- 联系AWS技术支持
- 检查ALB配置（公网/内网）
- 检查VPC和路由表配置

---

## 📋 修复优先级和顺序

### 立即修复（阻塞上线）:
1. ✅ **问题1: 端口配置不一致** - 最高优先级
2. ✅ **问题2: 端口映射丢失** - 高优先级
3. ✅ **问题3: 应用启动问题** - 高优先级
4. ✅ **问题4: 健康检查失败** - 高优先级

### 随后修复（影响稳定性）:
5. ✅ **问题5: 任务健康状态** - 中优先级
6. ✅ **问题6: 安全组配置** - 中优先级
7. ✅ **问题7: 前端服务问题** - 中优先级

### 优化项（不影响功能）:
8. ✅ **问题8: 镜像标签管理** - 低优先级
9. ✅ **问题9: 外部网络访问** - 低优先级（可能需要AWS支持）

---

## 🔧 快速修复脚本

### 步骤1: 修复端口问题（最重要）

```bash
# 1. 修改Dockerfile.prod，将端口改为8000
cd /home/qwkj/drass/services/main-app
sed -i 's/--port 8888/--port 8000/g' Dockerfile.prod
sed -i 's/EXPOSE 8888/EXPOSE 8000/g' Dockerfile.prod
sed -i 's/localhost:8888/localhost:8000/g' Dockerfile.prod

# 2. 重新构建镜像
docker build -f Dockerfile.prod -t drass-api:latest .

# 3. 登录ECR并推送
aws ecr get-login-password --region cn-north-1 | docker login --username AWS --password-stdin 596696216446.dkr.ecr.cn-north-1.amazonaws.com.cn
docker tag drass-api:latest 596696216446.dkr.ecr.cn-north-1.amazonaws.com.cn/drass-api:latest
docker push 596696216446.dkr.ecr.cn-north-1.amazonaws.com.cn/drass-api:latest

# 4. 强制重新部署服务
aws ecs update-service \
  --cluster drass-cluster \
  --service drass-api \
  --force-new-deployment \
  --region cn-north-1
```

### 步骤2: 验证修复

```bash
# 等待服务稳定后，检查健康状态
aws elbv2 describe-target-health \
  --target-group-arn $(aws elbv2 describe-target-groups --region cn-north-1 --query "TargetGroups[?TargetGroupName=='drass-api-tg'].TargetGroupArn" --output text) \
  --region cn-north-1
```

---

## 📊 问题统计

- 🔴 **严重问题**: 4个（阻塞上线）
- 🟡 **中等问题**: 3个（影响稳定性）
- 🟢 **轻微问题**: 2个（优化项）

**总计**: 9个问题

---

## 📞 需要AWS技术支持的问题

以下问题可能需要联系AWS技术支持：

1. **外部网络访问失败** - 可能是AWS中国区域网络限制
2. **端口映射丢失** - 如果是AWS平台问题

---

## 📝 检查清单

修复后请验证：

- [ ] 端口配置一致（Dockerfile、任务定义、目标组都是8000）
- [ ] 应用成功启动并监听8000端口
- [ ] 健康检查通过（目标组显示健康）
- [ ] ECS任务健康状态为HEALTHY
- [ ] 安全组规则正确配置
- [ ] 前端服务正常运行
- [ ] 可以从ALB访问应用
- [ ] 日志输出正常

---

**下一步**: 按照优先级顺序修复问题，特别是端口配置不一致的问题。
