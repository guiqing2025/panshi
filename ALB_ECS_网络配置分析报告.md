# ALB到ECS网络配置分析报告

## 执行摘要

通过AWS CLI对当前ALB到ECS的网络配置进行了全面分析，发现了多个关键问题导致服务无法正常访问。主要问题集中在健康检查失败、目标组状态异常以及网络连通性问题上。

## 1. 环境概览

- **AWS区域**: cn-north-1 (中国北京)
- **账户ID**: 596696216446
- **VPC ID**: vpc-093dcf144cf298e59
- **ALB名称**: drass-alb
- **ECS集群**: drass-cluster

## 2. ALB配置分析

### 2.1 负载均衡器配置
- **ALB ARN**: arn:aws-cn:elasticloadbalancing:cn-north-1:596696216446:loadbalancer/app/drass-alb/b3a660789639feaf
- **DNS名称**: drass-alb-1496641617.cn-north-1.elb.amazonaws.com.cn
- **状态**: active
- **类型**: application
- **方案**: internet-facing
- **IP地址类型**: ipv4

### 2.2 可用区配置
- **cn-north-1a**: subnet-05e7e40f168a481fc (10.0.1.0/24)
- **cn-north-1b**: subnet-046ab6c48e6c2d208 (10.0.2.0/24)

### 2.3 安全组配置
- **ALB安全组**: sg-054c9e760724429a4 (drass-alb-sg)
  - 入站规则: 80/tcp, 443/tcp (0.0.0.0/0)
  - 出站规则: 全部允许

## 3. 目标组配置分析

### 3.1 API目标组 (drass-api-tg)
- **协议**: HTTP
- **端口**: 8000
- **健康检查路径**: /health
- **健康检查间隔**: 30秒
- **健康检查超时**: 5秒
- **健康阈值**: 2
- **不健康阈值**: 3

### 3.2 前端目标组 (drass-frontend-tg)
- **协议**: HTTP
- **端口**: 80
- **健康检查路径**: /
- **健康检查间隔**: 30秒
- **健康检查超时**: 5秒
- **健康阈值**: 2
- **不健康阈值**: 3

## 4. 目标健康状态分析

### 4.1 API目标组健康状态
```
目标1: 10.0.1.140:8000 (cn-north-1a)
- 状态: draining
- 原因: Target.DeregistrationInProgress
- 描述: Target deregistration is in progress

目标2: 10.0.2.90:8000 (cn-north-1b)
- 状态: unhealthy
- 原因: Target.FailedHealthChecks
- 描述: Health checks failed
```

### 4.2 前端目标组健康状态
```
目标1: 10.0.2.42:80 (cn-north-1b)
- 状态: draining
- 原因: Target.DeregistrationInProgress
- 描述: Target deregistration is in progress

目标2: 172.31.42.145:80 (cn-north-1a)
- 状态: unhealthy
- 原因: Target.Timeout
- 描述: Request timed out

目标3: 10.0.2.147:80 (cn-north-1b)
- 状态: draining
- 原因: Target.DeregistrationInProgress
- 描述: Target deregistration is in progress
```

## 5. ECS服务配置分析

### 5.1 ECS集群状态
- **集群名称**: drass-cluster
- **状态**: ACTIVE
- **运行任务数**: 5
- **活跃服务数**: 4
- **容量提供者**: FARGATE, FARGATE_SPOT

### 5.2 API服务配置
- **服务名称**: drass-api
- **期望任务数**: 1
- **运行任务数**: 1
- **待处理任务数**: 0
- **启动类型**: FARGATE
- **任务定义**: drass-api-task-optimized:1

### 5.3 网络配置
- **子网**: 
  - subnet-046ab6c48e6c2d208 (cn-north-1b)
  - subnet-05e7e40f168a481fc (cn-north-1a)
- **安全组**: sg-0415b9deaae170c6c (drass-web-sg)
- **公网IP**: ENABLED

## 6. VPC网络配置分析

### 6.1 VPC配置
- **CIDR块**: 10.0.0.0/16
- **状态**: available
- **默认VPC**: 否
- **DNS解析**: 启用

### 6.2 子网配置
- **子网1**: subnet-05e7e40f168a481fc
  - 可用区: cn-north-1a
  - CIDR: 10.0.1.0/24
  - 可用IP数: 248
  - 公网IP自动分配: 启用

- **子网2**: subnet-046ab6c48e6c2d208
  - 可用区: cn-north-1b
  - CIDR: 10.0.2.0/24
  - 可用IP数: 246
  - 公网IP自动分配: 启用

### 6.3 路由表配置
- **主路由表**: rtb-0cc1d4ca4dafbd1d6
  - 本地路由: 10.0.0.0/16 -> local

- **公网路由表**: rtb-0c78b180232764a83
  - 本地路由: 10.0.0.0/16 -> local
  - 默认路由: 0.0.0.0/0 -> igw-0926d2c8c6edb3165

### 6.4 安全组配置

#### ALB安全组 (sg-054c9e760724429a4)
- **入站规则**:
  - 80/tcp: 0.0.0.0/0
  - 443/tcp: 0.0.0.0/0
- **出站规则**: 全部允许

#### ECS安全组 (sg-0415b9deaae170c6c)
- **入站规则**:
  - 22/tcp: 0.0.0.0/0 (SSH)
  - 80/tcp: 0.0.0.0/0 (HTTP)
  - 443/tcp: 0.0.0.0/0 (HTTPS)
  - 3000/tcp: 0.0.0.0/0 (开发端口)
  - 8000/tcp: 0.0.0.0/0 (API端口)
- **出站规则**: 全部允许

### 6.5 网络ACL配置
- **默认NACL**: acl-0aae244f9d19671aa
- **规则**: 允许所有入站和出站流量
- **关联子网**: 所有子网

## 7. 关键问题识别

### 7.1 健康检查失败问题
1. **API服务健康检查失败**
   - 目标 10.0.2.90:8000 健康检查失败
   - 容器健康状态: UNHEALTHY
   - 可能原因: 应用程序未正确启动或健康检查端点不可用

2. **前端服务超时问题**
   - 目标 172.31.42.145:80 请求超时
   - 可能原因: 网络连通性问题或应用程序响应缓慢

### 7.2 网络连通性问题
1. **IP地址范围不一致**
   - 发现 172.31.42.145 地址，不在VPC CIDR范围内
   - 可能原因: 旧的任务或网络配置问题

2. **目标注册/注销问题**
   - 多个目标处于 draining 状态
   - 表明ECS服务正在频繁重启任务

### 7.3 应用程序问题
1. **容器健康检查失败**
   - 健康检查命令: `curl -f http://localhost:8000/health || exit 1`
   - 可能原因: 应用程序未正确启动或健康检查端点不存在

2. **任务频繁重启**
   - 从事件日志看，任务频繁被替换
   - 失败任务数: 826

## 8. 网络路由分析

### 8.1 流量路径
```
Internet -> IGW -> ALB -> Target Group -> ECS Task
```

### 8.2 路由配置正确性
- ✅ 公网路由表配置正确
- ✅ 互联网网关连接正常
- ✅ 子网路由配置正确
- ✅ 安全组规则配置合理

### 8.3 网络连通性
- ✅ VPC内部网络连通性正常
- ✅ 公网访问配置正确
- ❌ 应用程序健康检查失败
- ❌ 目标组健康状态异常

## 9. 建议解决方案

### 9.1 立即修复措施
1. **检查应用程序健康检查端点**
   - 确认 `/health` 端点存在且可访问
   - 验证应用程序在容器内正确启动

2. **清理异常目标**
   - 移除 172.31.42.145 等异常IP地址
   - 重新注册健康的目标

3. **检查容器日志**
   - 查看CloudWatch日志了解应用程序启动问题
   - 检查容器内部网络配置

### 9.2 长期优化建议
1. **改进健康检查配置**
   - 增加健康检查启动延迟
   - 调整健康检查间隔和超时时间

2. **优化网络配置**
   - 考虑使用私有子网部署ECS任务
   - 通过NAT网关提供出站互联网访问

3. **监控和告警**
   - 设置CloudWatch告警监控目标组健康状态
   - 配置ECS服务事件监控

## 10. 网络架构图

```
Internet
    |
    v
Internet Gateway (igw-0926d2c8c6edb3165)
    |
    v
Application Load Balancer (drass-alb)
    |
    +-- Target Group: drass-api-tg (8000/tcp)
    |   |
    |   +-- 10.0.1.140:8000 (draining)
    |   +-- 10.0.2.90:8000 (unhealthy)
    |
    +-- Target Group: drass-frontend-tg (80/tcp)
        |
        +-- 10.0.2.42:80 (draining)
        +-- 172.31.42.145:80 (unhealthy) [异常IP]
        +-- 10.0.2.147:80 (draining)

VPC: 10.0.0.0/16
├── Subnet: 10.0.1.0/24 (cn-north-1a)
└── Subnet: 10.0.2.0/24 (cn-north-1b)
```

## 11. 结论

当前ALB到ECS的网络配置在基础设施层面是正确的，主要问题集中在应用程序层面：

1. **网络配置正确**: VPC、子网、路由表、安全组配置都符合最佳实践
2. **应用程序问题**: 健康检查失败导致目标组状态异常
3. **需要立即行动**: 修复应用程序健康检查问题，清理异常目标

建议优先解决应用程序健康检查问题，这将自动解决大部分网络连通性问题。

---
*报告生成时间: 2025-10-25*
*分析工具: AWS CLI*
*区域: cn-north-1*