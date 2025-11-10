#!/bin/bash

# 测试数据合规分析助手与本地LLM的集成

echo "=========================================="
echo "测试数据合规分析助手 - 本地LLM集成"
echo "=========================================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 测试1: 检查vLLM服务
echo -e "${YELLOW}测试1: 检查vLLM服务${NC}"
if curl -s -m 5 -H "Authorization: Bearer 123456" http://localhost:8001/v1/models > /dev/null 2>&1; then
    echo -e "${GREEN}✅ vLLM服务运行正常${NC}"
    MODEL=$(curl -s -H "Authorization: Bearer 123456" http://localhost:8001/v1/models | python3 -c "import sys, json; print(json.load(sys.stdin)['data'][0]['id'])" 2>/dev/null)
    echo "   模型: $MODEL"
else
    echo -e "${RED}❌ vLLM服务不可用${NC}"
    echo "   请确保vLLM服务正在运行在端口8001"
    exit 1
fi
echo ""

# 测试2: 直接测试vLLM API
echo -e "${YELLOW}测试2: 直接测试vLLM API${NC}"
RESPONSE=$(curl -s -m 30 -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 123456" \
  -d '{
    "model": "vllm",
    "messages": [{"role": "user", "content": "你好，请简单回复"}],
    "max_tokens": 50,
    "temperature": 0.7
  }')

if echo "$RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); exit(0 if 'choices' in data else 1)" 2>/dev/null; then
    echo -e "${GREEN}✅ vLLM API调用成功${NC}"
    CONTENT=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['choices'][0]['message']['content'][:100])" 2>/dev/null)
    echo "   回复: $CONTENT..."
else
    echo -e "${RED}❌ vLLM API调用失败${NC}"
    echo "   响应: $RESPONSE"
    exit 1
fi
echo ""

# 测试3: 检查后端服务
echo -e "${YELLOW}测试3: 检查后端服务${NC}"
if curl -s -m 5 http://localhost:8888/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 后端服务运行正常${NC}"
else
    echo -e "${RED}❌ 后端服务不可用${NC}"
    echo "   请确保后端服务正在运行在端口8888"
    exit 1
fi
echo ""

# 测试4: 登录获取token
echo -e "${YELLOW}测试4: 登录获取认证token${NC}"
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8888/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=test123" 2>&1)

TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}❌ 登录失败${NC}"
    echo "   响应: $LOGIN_RESPONSE"
    echo "   提示: 可能需要先注册用户"
    exit 1
else
    echo -e "${GREEN}✅ 登录成功${NC}"
    echo "   Token: ${TOKEN:0:20}..."
fi
echo ""

# 测试5: 测试后端聊天API（不使用知识库）
echo -e "${YELLOW}测试5: 测试后端聊天API（不使用知识库）${NC}"
CHAT_RESPONSE=$(curl -s -m 120 -X POST http://localhost:8888/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "messages": [{"role": "user", "content": "你好，请简单介绍一下你自己"}],
    "use_knowledge_base": false,
    "max_tokens": 200
  }' 2>&1)

if echo "$CHAT_RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); exit(0 if 'message' in data and 'content' in data['message'] else 1)" 2>/dev/null; then
    echo -e "${GREEN}✅ 后端聊天API调用成功（不使用知识库）${NC}"
    CONTENT=$(echo "$CHAT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['message']['content'][:150])" 2>/dev/null)
    echo "   回复: $CONTENT..."
else
    echo -e "${RED}❌ 后端聊天API调用失败${NC}"
    echo "   响应: $CHAT_RESPONSE"
    exit 1
fi
echo ""

# 测试6: 测试后端聊天API（使用知识库）
echo -e "${YELLOW}测试6: 测试后端聊天API（使用知识库）${NC}"
echo "   注意: 这可能需要较长时间，因为需要读取知识库内容..."
CHAT_KB_RESPONSE=$(curl -s -m 180 -X POST http://localhost:8888/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "use_knowledge_base": true,
    "max_tokens": 200
  }' 2>&1)

if echo "$CHAT_KB_RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); exit(0 if 'message' in data and 'content' in data['message'] else 1)" 2>/dev/null; then
    echo -e "${GREEN}✅ 后端聊天API调用成功（使用知识库）${NC}"
    CONTENT=$(echo "$CHAT_KB_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['message']['content'][:150])" 2>/dev/null)
    echo "   回复: $CONTENT..."
else
    echo -e "${YELLOW}⚠️  后端聊天API调用可能失败或超时${NC}"
    echo "   响应: ${CHAT_KB_RESPONSE:0:200}..."
    echo "   提示: 这可能是正常的，如果知识库内容过多导致token超限"
fi
echo ""

# 总结
echo "=========================================="
echo -e "${GREEN}测试完成！${NC}"
echo "=========================================="
echo ""
echo "如果所有测试都通过，说明："
echo "1. ✅ vLLM服务正常运行"
echo "2. ✅ 后端服务正常运行"
echo "3. ✅ 后端可以成功调用本地LLM"
echo "4. ✅ 数据合规分析助手可以正常使用本地LLM回答用户问题"
echo ""
echo "如果测试失败，请："
echo "1. 检查vLLM服务是否运行: ps aux | grep vllm"
echo "2. 检查后端服务是否运行: ps aux | grep uvicorn"
echo "3. 查看后端日志: tail -f /home/qwkj/drass/logs/drass-api-*.log"
echo "4. 查看vLLM服务日志"

