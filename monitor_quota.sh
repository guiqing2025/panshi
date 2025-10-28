#!/bin/bash

# ALB配额监控脚本
# 用于监控ALB配额提升请求状态

REQUEST_ID="d475358b4b144c8dae2366029b052ac0kf18LaNP"
QUOTA_CODE="L-8A66D0E6"
LOG_FILE="/home/qwkj/drass/quota_monitor.log"

echo "=== ALB配额监控脚本 ==="
echo "请求ID: $REQUEST_ID"
echo "配额代码: $QUOTA_CODE"
echo "开始时间: $(date)"
echo "================================"

# 检查请求状态
echo "检查配额提升请求状态..."
REQUEST_STATUS=$(aws service-quotas get-requested-service-quota-change --request-id $REQUEST_ID --query 'RequestedQuota.Status' --output text 2>/dev/null)

if [ $? -eq 0 ]; then
    echo "请求状态: $REQUEST_STATUS"
    
    if [ "$REQUEST_STATUS" = "APPROVED" ]; then
        echo "✅ 配额提升请求已批准！"
        
        # 检查当前配额值
        CURRENT_QUOTA=$(aws service-quotas get-service-quota --service-code elasticloadbalancing --quota-code $QUOTA_CODE --query 'Quota.Value' --output text 2>/dev/null)
        echo "当前配额值: $CURRENT_QUOTA"
        
        if [ "$CURRENT_QUOTA" != "0" ]; then
            echo "🎉 ALB配额已生效！可以开始创建ALB了。"
            echo "下一步：创建ALB、配置目标组、配置监听器"
        else
            echo "⚠️ 配额值仍为0，可能需要等待配额同步"
        fi
        
    elif [ "$REQUEST_STATUS" = "DENIED" ]; then
        echo "❌ 配额提升请求被拒绝"
        echo "建议：立即实施EC2代理方案"
        
    elif [ "$REQUEST_STATUS" = "PENDING" ]; then
        echo "⏳ 请求仍在处理中，请继续等待..."
        
    elif [ "$REQUEST_STATUS" = "CASE_OPENED" ]; then
        echo "📋 案例已打开，AWS支持团队正在处理..."
        echo "这通常意味着请求正在人工审核中"
        
    else
        echo "❓ 未知状态: $REQUEST_STATUS"
    fi
    
else
    echo "❌ 无法获取请求状态，请检查AWS CLI配置"
fi

echo "检查时间: $(date)"
echo "================================"
