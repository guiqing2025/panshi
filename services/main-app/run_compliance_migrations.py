#!/usr/bin/env python3
"""
运行合规数据库迁移脚本
"""

import sys
import os
import logging
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.database.migration_manager import MigrationManager
from app.core.config import settings

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """主函数"""
    try:
        logger.info("开始运行合规数据库迁移")
        
        # 使用SQLite数据库
        database_url = "sqlite:///./data/compliance.db"
        migration_manager = MigrationManager(database_url)
        
        # 检查迁移状态
        status = migration_manager.get_migration_status()
        logger.info(f"当前迁移状态: {status}")
        
        # 运行迁移
        success = migration_manager.migrate()
        
        if success:
            logger.info("合规数据库迁移完成")
            
            # 显示最终状态
            final_status = migration_manager.get_migration_status()
            logger.info(f"最终迁移状态: {final_status}")
        else:
            logger.error("合规数据库迁移失败")
            return 1
            
    except Exception as e:
        logger.error(f"迁移过程中发生错误: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
