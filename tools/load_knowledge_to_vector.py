#!/usr/bin/env python3
"""
将知识库的MD文档加载到向量库
用于初始化或更新向量库
"""

import sys
import asyncio
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "services" / "main-app"))

from app.services.knowledge_vector_service import knowledge_vector_service
from app.core.logging import get_logger

logger = get_logger(__name__)

async def main():
    """主函数"""
    user_id = "test-user-id"
    base_id = "default"
    
    print("=" * 60)
    print(f"用户ID: {user_id}")
    print(f"知识库ID: {base_id}")
    print("=" * 60)
    print()
    
    print("开始加载知识库到向量库...")
    result = await knowledge_vector_service.load_knowledge_base_to_vector_store(
        user_id=user_id,
        base_id=base_id
    )
    
    print()
    print("=" * 60)
    if result["success"]:
        print("✅ 加载成功！")
        print(f"   文件数: {result.get('file_count', 0)}")
        print(f"   块数: {result.get('chunk_count', 0)}")
        print(f"   已加载: {result['loaded_count']} 个块")
    else:
        print("❌ 加载失败！")
        print(f"   错误: {result['message']}")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())


