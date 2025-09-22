#!/usr/bin/env python3
"""
检查文档处理器状态
"""

import os
import sys
import asyncio

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.tasks.document_processor import document_processor

async def check_document_processor():
    """检查文档处理器状态"""
    
    print("🔍 检查文档处理器状态...")
    
    # 获取处理器状态
    status = document_processor.get_status()
    
    print(f"\n📊 文档处理器状态:")
    print(f"   运行状态: {status['running']}")
    print(f"   工作器数量: {status['workers']}")
    print(f"   队列大小: {status['queue_size']}")
    print(f"   活跃工作器: {status['active_workers']}")
    
    # 检查工作器任务
    print(f"\n👷 工作器任务状态:")
    for i, worker in enumerate(document_processor.workers):
        if worker.done():
            print(f"   工作器 {i}: 已完成")
            if worker.exception():
                print(f"     异常: {worker.exception()}")
        else:
            print(f"   工作器 {i}: 运行中")

if __name__ == "__main__":
    asyncio.run(check_document_processor())
