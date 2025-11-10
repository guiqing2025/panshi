#!/bin/bash

# 处理所有pending状态的文档

API_URL="http://localhost:8888"
LOGIN_URL="${API_URL}/api/v1/auth/login"
PROCESS_URL="${API_URL}/api/v1/documents/process-pending"

echo "=== 处理待处理文档 ==="

# 登录获取token
echo "1. 登录获取认证token..."
LOGIN_RESPONSE=$(curl -s -X POST "${LOGIN_URL}" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=test123456")

TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null)

if [ -z "$TOKEN" ]; then
  echo "❌ 登录失败"
  echo "Response: $LOGIN_RESPONSE"
  exit 1
fi

echo "✓ 登录成功"

# 处理pending文档
echo ""
echo "2. 处理待处理文档..."
PROCESS_RESPONSE=$(curl -s -X POST "${PROCESS_URL}" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json")

echo "$PROCESS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$PROCESS_RESPONSE"

echo ""
echo "=== 完成 ==="

