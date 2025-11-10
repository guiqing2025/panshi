#!/bin/bash
# 测试后端连接脚本

echo "=== 测试后端服务连接 ==="
echo ""

BACKEND_URL="http://localhost:8888"

echo "1. 测试健康检查..."
curl -s "$BACKEND_URL/health" | jq '.' 2>/dev/null || curl -s "$BACKEND_URL/health"
echo ""
echo ""

echo "2. 测试API文档..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$BACKEND_URL/api/docs")
if [ "$HTTP_CODE" = "200" ]; then
    echo "✅ API文档可访问 (HTTP $HTTP_CODE)"
else
    echo "❌ API文档不可访问 (HTTP $HTTP_CODE)"
fi
echo ""

echo "3. 测试登录接口..."
LOGIN_RESPONSE=$(curl -s -X POST "$BACKEND_URL/api/v1/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=test@example.com&password=testpassword123")
echo "$LOGIN_RESPONSE" | jq '.' 2>/dev/null || echo "$LOGIN_RESPONSE"
echo ""

echo "4. 测试CORS配置..."
CORS_RESPONSE=$(curl -s -X OPTIONS "$BACKEND_URL/api/v1/documents/upload" \
    -H "Origin: http://localhost:5173" \
    -H "Access-Control-Request-Method: POST" \
    -v 2>&1 | grep -i "access-control")
if [ -n "$CORS_RESPONSE" ]; then
    echo "✅ CORS配置正常"
    echo "$CORS_RESPONSE"
else
    echo "⚠️  未检测到CORS响应头"
fi
echo ""

echo "5. 检查端口监听..."
if netstat -tlnp 2>/dev/null | grep -q ":8888" || ss -tlnp 2>/dev/null | grep -q ":8888"; then
    echo "✅ 端口8888正在监听"
    netstat -tlnp 2>/dev/null | grep ":8888" || ss -tlnp 2>/dev/null | grep ":8888"
else
    echo "❌ 端口8888未监听"
fi
echo ""

echo "=== 测试完成 ==="

