# 如何获取API Key

## 方式1：OpenAI API Key（推荐，质量最高）

### 步骤详解

1. **访问OpenAI官网**
   - 网址：https://platform.openai.com
   - 如果没有账号，点击右上角 "Sign up" 注册
   - 如果有账号，点击 "Log in" 登录

2. **进入API Keys页面**
   - 直接访问：https://platform.openai.com/api-keys
   - 或者：登录后 -> 点击右上角头像 -> 选择 "API keys"

3. **创建新的API Key**
   - 点击页面上的 **"Create new secret key"** 按钮
   - 输入一个名称（可选，例如：`drass-project`）
   - 点击 **"Create secret key"** 按钮
   - ⚠️ **重要提示**：
     - API Key只会显示一次！
     - 立即复制并保存好（格式：`sk-...`）
     - 关闭窗口后无法再次查看
     - 如果丢失，需要删除旧Key并创建新的

4. **查看使用量和余额**
   - 访问：https://platform.openai.com/usage
   - 可以查看API调用次数、费用、剩余余额等

### 费用说明

- OpenAI API按使用量付费
- GPT-4价格较高，但质量最好
- GPT-3.5 Turbo价格较低，性价比高
- 新用户通常有免费额度（$5-$18）
- 查看价格：https://openai.com/pricing

---

## 方式2：OpenRouter API Key（推荐，可访问多个模型）

### 步骤详解

1. **访问OpenRouter官网**
   - 网址：https://openrouter.ai
   - 点击右上角 "Sign In" 或 "Sign Up"

2. **注册/登录账号**
   - 可以使用 Google 或 GitHub 账号快速注册
   - 也可以使用邮箱注册

3. **进入Keys页面**
   - 直接访问：https://openrouter.ai/keys
   - 或者：登录后 -> 点击右上角头像 -> 选择 "Keys"

4. **创建新的API Key**
   - 点击 **"Create Key"** 按钮
   - 输入一个名称（可选）
   - 点击 **"Create"** 按钮
   - 复制API Key（格式：`sk-or-...`）

5. **查看使用量和余额**
   - 访问：https://openrouter.ai/activity
   - 可以查看API调用记录、费用等

### 优势

- 一个API Key可以访问多个模型（Claude、GPT-4、Llama等）
- 价格透明，按使用量付费
- 支持多种模型，可以灵活选择
- 查看所有可用模型：https://openrouter.ai/models

### 费用说明

- OpenRouter按使用量付费
- 不同模型价格不同
- 通常比直接使用OpenAI便宜
- 查看价格：https://openrouter.ai/models（每个模型页面都有价格）

---

## 方式3：其他OpenAI兼容服务

如果您使用其他OpenAI兼容的API服务，请查看该服务的文档：

- **LM Studio**：通常不需要API Key，使用本地模型
- **LocalAI**：自建服务，查看部署文档
- **其他服务**：查看对应服务的文档

---

## 常见问题

### Q: 我没有信用卡，可以使用吗？

A: 
- **OpenAI**：新用户通常有免费额度，但可能需要绑定支付方式
- **OpenRouter**：需要充值才能使用，但可以先充值少量金额测试

### Q: API Key安全吗？

A: 
- API Key就像密码，不要分享给他人
- 不要将API Key提交到Git仓库
- 如果泄露，立即删除并创建新的
- 系统会自动将API Key保存到 `.env` 文件（已加入 `.gitignore`）

### Q: 如何查看API使用情况？

A:
- **OpenAI**：https://platform.openai.com/usage
- **OpenRouter**：https://openrouter.ai/activity

### Q: 如何切换回本地vLLM？

A: 运行：
```bash
./quick-setup-llm.sh local
```

### Q: 可以同时配置多个LLM吗？

A: 系统支持配置主LLM和备用LLM，如果主LLM失败会自动切换到备用LLM。

---

## 下一步

获取API Key后，运行：

```bash
# 交互式配置
./setup-external-llm.sh

# 或快速配置
./quick-setup-llm.sh openai <your-api-key> gpt-4
# 或
./quick-setup-llm.sh openrouter <your-api-key> anthropic/claude-3-opus
```

然后重启后端服务即可使用！
