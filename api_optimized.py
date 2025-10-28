#!/usr/bin/env python3
"""
优化的DRASS API服务器
"""

import os
import sys
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from datetime import datetime
from typing import Dict, Any

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="DRASS API",
    version="1.0.0",
    description="DRASS Document Management API"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 启动日志
@app.on_event("startup")
async def startup_event():
    logger.info("DRASS API starting up...")
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
    logger.info(f"Port: {os.getenv('PORT', '8000')}")

@app.get("/health")
async def health_check():
    """健康检查端点"""
    logger.info("Health check requested")
    return {
        "status": "healthy",
        "service": "DRASS API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/")
async def root():
    """根端点"""
    logger.info("Root endpoint requested")
    return {
        "message": "DRASS API is running",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "/health",
            "/",
            "/api/documents",
            "/api/status"
        ]
    }

@app.get("/api/documents")
async def get_documents():
    """获取文档列表"""
    logger.info("Documents endpoint requested")
    return {
        "documents": [],
        "message": "API is working",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/status")
async def get_status():
    """获取服务状态"""
    logger.info("Status endpoint requested")
    return {
        "status": "running",
        "service": "DRASS API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "/health",
            "/",
            "/api/documents",
            "/api/status"
        ]
    }

@app.get("/api/info")
async def get_info():
    """获取API信息"""
    logger.info("Info endpoint requested")
    return {
        "name": "DRASS API",
        "version": "1.0.0",
        "description": "DRASS Document Management API",
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    logger.info(f"Starting DRASS API on {host}:{port}")
    print(f"Starting DRASS API on {host}:{port}")
    sys.stdout.flush()
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info",
        access_log=True
    )
