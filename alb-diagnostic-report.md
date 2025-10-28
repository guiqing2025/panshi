# ALB转发问题诊断报告

## 🚨 问题描述
AWS Application Load Balancer (ALB) 无法正常转发请求到ECS Fargate任务，导致外部访问失败。

## 📊 系统配置信息

### 1. ALB配置
- **ALB名称**: drass-alb
- **ALB ARN**: arn:aws-cn:elasticloadbalancing:cn-north-1:596696216446:loadbalancer/app/drass-alb/b3a660789639feaf
- **DNS名称**: drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn
- **方案**: internet-facing
- **类型**: application
- **安全组**: sg-054c9e760724429a4

### 2. 监听器配置
- **端口**: 80
- **协议**: HTTP
- **默认动作**: forward
- **目标组**: arn:aws-cn:elasticloadbalancing:cn-north-1:596696216446:targetgroup/drass-frontend-tg/d117f5fdd04373da

### 3. 目标组配置
- **健康检查路径**: /
- **健康检查协议**: HTTP
- **健康检查端口**: traffic-port
- **健康检查间隔**: 30秒
- **健康检查超时**: 5秒
- **健康阈值**: 2
- **不健康阈值**: 3

### 4. ECS服务配置
- **集群**: drass-cluster
- **服务**: drass-frontend
- **任务定义**: drass-frontend-working:1
- **期望任务数**: 1
- **运行任务数**: 1
- **网络模式**: awsvpc
- **子网**: subnet-046ab6c48e6c2d208, subnet-05e7e40f168a481fc
- **安全组**: sg-0415b9deaae170c6c

## 🔍 问题现象

### 1. ALB连接测试
```bash
$ curl -v http://drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn/health
* Connected to drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn (198.18.0.48) port 80
> GET /health HTTP/1.1
> Host: drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn
> User-Agent: curl/7.81.0
> Accept: */*
# 请求超时，无响应
```

### 2. 目标组健康状态
```json
[
    {
        "Target": "10.0.2.42",
        "Port": 80,
        "Health": "healthy",
        "Reason": null,
        "Description": null
    },
    {
        "Target": "10.0.1.253",
        "Port": 80,
        "Health": "draining",
        "Reason": "Target.DeregistrationInProgress",
        "Description": "Target deregistration is in progress"
    },
    {
        "Target": "172.31.42.145",
        "Port": 80,
        "Health": "unhealthy",
        "Reason": "Target.Timeout",
        "Description": "Request timed out"
    }
]
```

### 3. ECS任务状态
```json
{
    "TaskDefinition": "arn:aws-cn:ecs:cn-north-1:596696216446:task-definition/drass-frontend-exec:10",
    "LastStatus": "RUNNING",
    "NetworkMode": null,
    "NetworkConfiguration": null,
    "Containers": {
        "Name": "drass-frontend",
        "LastStatus": "RUNNING",
        "NetworkBindings": []
    }
}
```

## 🚨 关键问题

### 1. 任务定义不匹配
- **服务配置使用**: drass-frontend-working:1
- **实际运行的是**: drass-frontend-exec:10
- **问题**: 服务没有使用正确的任务定义

### 2. 网络配置缺失
- **任务定义中**: "networkMode": "awsvpc"
- **实际任务中**: "NetworkMode": null
- **问题**: 任务没有使用awsvpc网络模式

### 3. 网络绑定缺失
- **容器网络绑定**: "NetworkBindings": []
- **问题**: 容器没有正确的网络端口绑定

### 4. ECS日志错误
```
/bin/sh: syntax error: unexpected "&&"
```
**问题**: Nginx配置命令语法错误

## 🔧 已尝试的解决方案

### 1. 更新ECS服务任务定义
```bash
aws ecs update-service --cluster drass-cluster --service drass-frontend --task-definition drass-frontend-working:1 --region cn-north-1
```

### 2. 强制重新部署
```bash
aws ecs update-service --cluster drass-cluster --service drass-frontend --force-new-deployment --region cn-north-1
```

### 3. 检查安全组配置
- ALB安全组: sg-054c9e760724429a4 (端口80,443开放)
- ECS安全组: sg-0415b9deaae170c6c (端口80,22,8000,3000,443开放)

## 📋 请求AWS支持的信息

### 1. 账户信息
- **AWS账户ID**: 596696216446
- **区域**: cn-north-1 (中国区域)
- **服务**: Application Load Balancer + ECS Fargate

### 2. 问题类型
- **问题**: ALB无法转发请求到ECS Fargate任务
- **影响**: 外部用户无法访问应用
- **持续时间**: 持续数小时

### 3. 技术细节
- **ALB DNS**: drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn
- **目标组**: drass-frontend-tg
- **ECS集群**: drass-cluster
- **ECS服务**: drass-frontend

### 4. 错误现象
- ALB连接成功但请求超时
- 目标组显示健康但ALB无法转发
- ECS任务运行正常但网络绑定缺失

## 🎯 请求帮助

请AWS内部工作人员协助检查：
1. ALB到ECS的网络连通性
2. 目标组健康检查配置
3. ECS任务网络配置
4. 是否存在AWS中国区域网络限制

## 📞 联系方式
- **问题ID**: ALB-ECS-Forwarding-Issue-2025-10-25
- **严重程度**: High
- **影响范围**: 生产环境
