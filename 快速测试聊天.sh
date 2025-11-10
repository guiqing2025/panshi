#!/bin/bash
# 快速测试聊天功能

echo "=== 测试LLM服务 ==="
curl -s -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 123456" \
  -d '{"model":"vllm","messages":[{"role":"user","content":"你好"}],"max_tokens":50}' \
  | python3 -m json.tool | grep -A 5 "content" | head -3

echo -e "\n=== 测试后端根路径 ==="
timeout 3 curl -s http://localhost:8000/ 2>&1 | head -3

echo -e "\n=== 检查后端进程 ==="
ps aux | grep uvicorn | grep -v grep | head -2

echo -e "\n提示: 如果后端响应慢，可能需要重启后端服务"

