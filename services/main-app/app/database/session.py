"""
数据库会话管理
"""

import logging
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base

from app.core.config import settings

logger = logging.getLogger(__name__)

# 创建数据库引擎
engine = None
SessionLocal = None
Base = declarative_base()

try:
    # 检查DATABASE_URL是否存在
    if hasattr(settings, 'DATABASE_URL') and settings.DATABASE_URL:
        # 如果使用SQLite
        if "sqlite" in settings.DATABASE_URL.lower():
            engine = create_engine(
                settings.DATABASE_URL,
                connect_args={"check_same_thread": False},
                echo=getattr(settings, 'DEBUG', False)
            )
        else:
            # PostgreSQL或其他数据库 - 尝试导入psycopg2
            try:
                import psycopg2
                engine = create_engine(
                    settings.DATABASE_URL,
                    pool_size=getattr(settings, 'DATABASE_POOL_SIZE', 20),
                    echo=getattr(settings, 'DEBUG', False)
                )
            except ImportError:
                # 如果没有psycopg2，使用SQLite作为后备
                logger.warning("PostgreSQL驱动未安装，使用SQLite作为后备")
                engine = create_engine(
                    "sqlite:///./data/compliance.db",
                    connect_args={"check_same_thread": False},
                    echo=getattr(settings, 'DEBUG', False)
                )
        
        # 创建会话工厂
        if engine:
            SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
            logger.info("数据库会话管理器初始化成功")
    
except Exception as e:
    logger.warning(f"数据库会话管理器初始化失败: {e}，将在需要时使用SQLite")
    # 使用SQLite作为后备
    try:
        engine = create_engine(
            "sqlite:///./data/compliance.db",
            connect_args={"check_same_thread": False},
            echo=False
        )
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        logger.info("使用SQLite数据库作为后备")
    except Exception as e2:
        logger.error(f"无法创建SQLite数据库: {e2}")
        engine = None
        SessionLocal = None


def get_db() -> Generator[Session, None, None]:
    """
    获取数据库会话
    用于FastAPI依赖注入
    """
    if SessionLocal is None:
        raise RuntimeError("数据库会话未初始化")
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session() -> Session:
    """
    直接获取数据库会话（不使用生成器）
    """
    if SessionLocal is None:
        raise RuntimeError("数据库会话未初始化")
    
    return SessionLocal()

