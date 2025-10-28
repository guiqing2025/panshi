# AWS CLI 配置指导

## 当前状态
✅ AWS CLI 已安装成功 (版本 2.31.11) - 系统路径  
✅ 部署脚本已准备就绪  
✅ Docker 配置文件已优化  
✅ 所有准备工作已完成  

## 下一步：配置AWS CLI

### ⚠️ 重要：AWS账户凭据问题诊断

**当前问题**: 认证失败，凭据无效或账户区域问题

### 🔍 问题排查步骤

1. **验证AWS账户状态**
   - 确认账户ID: 596696216446 是否正确
   - 确认用户名: RockyAI 是否正确
   - 确认密码: RockyAI@202508 是否正确

2. **尝试不同的登录方式**
   - **根账户登录**: https://signin.amazonaws.cn/
   - **IAM用户登录**: https://596696216446.signin.amazonaws.cn/
   - **控制台直接访问**: https://console.amazonaws.cn/

3. **检查账户状态**
   - 账户是否被暂停或限制
   - 是否在正确的AWS区域
   - 是否有MFA（多因素认证）要求

### 方法一：使用AWS控制台创建访问密钥

1. **登录AWS中国控制台**
   - 访问: https://signin.amazonaws.cn/
   - 账户ID: 596696216446
   - 用户名: RockyAI
   - 密码: RockyAI@202508

2. **创建IAM用户**
   - 进入IAM服务
   - 点击"用户" → "创建用户"
   - 用户名: `drass-deployment-user`
   - 访问类型: 选择"编程访问"

3. **设置权限**
   - 附加策略: `AdministratorAccess` (临时使用，生产环境建议最小权限)

4. **创建访问密钥**
   - 下载CSV文件保存密钥
   - 记录 Access Key ID 和 Secret Access Key

### 🔧 替代解决方案

如果无法通过控制台登录，可以尝试以下方法：

#### 方法A：使用AWS CLI直接配置（如果已有访问密钥）

如果您之前已经创建过AWS访问密钥，可以直接配置：

```bash
aws configure
```

输入以下信息：
- AWS Access Key ID: [您的访问密钥ID]
- AWS Secret Access Key: [您的秘密访问密钥]
- Default region name: cn-north-1
- Default output format: json

#### 方法B：联系AWS支持

如果账户凭据确实有问题，建议：

1. **联系AWS中国支持**
   - 访问: https://console.amazonaws.cn/support/
   - 账户ID: 596696216446
   - 说明: 无法登录AWS中国控制台，需要重置凭据

2. **检查账户状态**
   - 确认账户是否活跃
   - 确认是否有未付费用
   - 确认账户是否被限制

#### 方法C：创建新的AWS账户

如果当前账户无法恢复，可以考虑：

1. **创建新的AWS账户**
   - 使用不同的邮箱地址
   - 确保账户信息正确
   - 完成账户验证流程

2. **更新部署配置**
   - 修改 `deploy-to-aws.sh` 中的账户信息
   - 更新所有相关文档

### 验证配置

```bash
aws sts get-caller-identity
```

如果配置成功，会显示您的AWS账户信息。

## 开始自动部署

配置完成后，运行自动部署脚本：

```bash
cd /home/qwkj/drass
./deploy-to-aws.sh
```

## 部署过程说明

脚本将自动完成以下步骤：

1. ✅ 创建AWS基础设施 (VPC, 子网, 安全组)
2. ✅ 创建RDS PostgreSQL数据库
3. ✅ 创建S3存储桶
4. ✅ 创建ECS集群和ECR仓库
5. ✅ 构建和推送Docker镜像
6. ✅ 部署ECS服务
7. ✅ 配置监控和日志

## 预期结果

部署完成后，您将获得：

- **前端访问地址**: https://drass.rockyai.cn
- **API访问地址**: https://api.drass.rockyai.cn
- **AWS中国控制台**: https://signin.amazonaws.cn/
- **ECS控制台**: https://console.aws.amazon.com/ecs/home?region=cn-north-1#/clusters/drass-cluster

## 技术支持

如有问题，请联系：
- 项目负责人: RockyAI
- 邮箱: rocky@rockyai.cn
- AWS账户: 596696216446
