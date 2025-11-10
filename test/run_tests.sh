#!/bin/bash
# 测试运行脚本

echo "=========================================="
echo "律所数据合规分析助手系统测试"
echo "=========================================="
echo ""

# 检查服务是否运行
echo "1. 检查服务状态..."
SERVICE_URL="http://localhost:8888"
if curl -s --max-time 2 "$SERVICE_URL/health" > /dev/null 2>&1; then
    echo "✅ 服务运行正常: $SERVICE_URL"
else
    echo "❌ 服务未运行，请先启动服务"
    echo "   启动命令: cd services/main-app && source venv/bin/activate && python -m uvicorn app.main:app --host 0.0.0.0 --port 8888"
    exit 1
fi

echo ""
echo "2. 运行测试..."
echo ""

# 运行所有测试
cd /home/qwkj/drass

# 运行新功能测试
echo "--- 运行新功能测试 ---"
pytest test/test_legal_compliance_system.py -v -s

echo ""
echo "--- 运行其他系统测试 ---"
# 运行其他测试（可选）
# pytest test/test_general_compliance.py -v
# pytest test/test_system_integration.py -v

echo ""
echo "=========================================="
echo "测试完成"
echo "=========================================="

