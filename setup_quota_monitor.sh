#!/bin/bash

# 设置ALB配额监控定时任务
# 每30分钟检查一次配额状态

SCRIPT_PATH="/home/qwkj/drass/monitor_quota.sh"
CRON_JOB="*/30 * * * * $SCRIPT_PATH >> /home/qwkj/drass/quota_monitor.log 2>&1"

echo "设置ALB配额监控定时任务..."

# 检查是否已存在相同的定时任务
if crontab -l 2>/dev/null | grep -q "monitor_quota.sh"; then
    echo "⚠️ 配额监控定时任务已存在"
    echo "当前定时任务："
    crontab -l | grep "monitor_quota.sh"
else
    # 添加新的定时任务
    (crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -
    echo "✅ 配额监控定时任务已设置"
    echo "定时任务：每30分钟检查一次配额状态"
fi

echo ""
echo "手动运行监控脚本："
echo "bash $SCRIPT_PATH"
echo ""
echo "查看监控日志："
echo "tail -f /home/qwkj/drass/quota_monitor.log"
echo ""
echo "停止监控（删除定时任务）："
echo "crontab -e"
