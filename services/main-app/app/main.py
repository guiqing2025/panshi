from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
import logging
from typing import Dict, Any

from app.api.v1 import chat, knowledge, documents, auth, settings, test, audit, audit_websocket, monitoring, security_enhancement, security_testing, rag_optimization, simple_chat, reranking, multi_stage_retrieval, reranking_optimization, reranking_monitoring, rag_stage4_integration, rag_stage4_performance, compliance, report_generation, real_time_monitoring, access_control, enhanced_audit, skill_format
from app.core.config import settings as app_settings
from app.core.logging import setup_logging
from app.middleware.error_handler import error_handler_middleware
from app.middleware.request_id import RequestIDMiddleware
from app.middleware.rate_limit import RateLimitMiddleware

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle events
    """
    # Startup
    logger.info("Starting LangChain Compliance Assistant API...")
    logger.info(f"Environment: {app_settings.ENVIRONMENT}")
    logger.info(f"Debug mode: {app_settings.DEBUG}")
    
    # Initialize connections
    try:
        # Initialize vector store connection
        try:
            from app.services.vector_store import vector_store_service
            await vector_store_service.initialize()
            logger.info("Vector store connection initialized")
        except Exception as e:
            logger.warning(f"Vector store initialization failed, continuing: {e}")
        
        # Initialize unified LLM service
        try:
            from app.services.llm_service_enhanced import unified_llm_service
            await unified_llm_service.initialize()
            logger.info("Unified LLM service initialized with multiple providers")
        except Exception as e:
            logger.warning(f"LLM service initialization failed, continuing: {e}")
        
        # Initialize embedding service
        try:
            from app.services.embedding_service import embedding_service
            await embedding_service.initialize()
            logger.info("Embedding service initialized")
        except Exception as e:
            logger.warning(f"Embedding service initialization failed, continuing: {e}")
        
        # Initialize document service
        try:
            from app.services.document_service import document_service
            await document_service.initialize()
            logger.info("Document service initialized")
        except Exception as e:
            logger.warning(f"Document service initialization failed, continuing: {e}")
        
        # Start document processor workers (non-blocking)
        try:
            from app.tasks.document_processor import document_processor
            await document_processor.start()
            logger.info("Document processor workers started")
        except Exception as e:
            logger.warning(f"Document processor start failed, continuing: {e}")
        
        # Initialize RAG optimization service (optional)
        try:
            from app.services.rag_optimization_service import rag_optimization_service
            await rag_optimization_service.initialize()
            logger.info("RAG optimization service initialized")
        except Exception as e:
            logger.warning(f"RAG optimization service initialization failed, continuing: {e}")
        
        # Initialize simple RAG service (optional)
        try:
            from app.services.simple_rag_service import simple_rag_service
            await simple_rag_service.initialize()
            logger.info("Simple RAG service initialized")
        except Exception as e:
            logger.warning(f"Simple RAG service initialization failed, continuing: {e}")
        
        # Initialize unified RAG service (recommended)
        try:
            from app.services.unified_rag_service import unified_rag_service
            await unified_rag_service.initialize()
            logger.info("Unified RAG service initialized")
        except Exception as e:
            logger.warning(f"Unified RAG service initialization failed, continuing: {e}")
        
        # Initialize multi-stage retrieval service
        from app.services.multi_stage_retrieval import multi_stage_retrieval
        multi_stage_retrieval.vector_store = vector_store_service
        logger.info("Multi-stage retrieval service initialized")
        
        # Initialize reranking monitoring service
        from app.services.reranking_monitor import reranking_monitor
        await reranking_monitor.start_monitoring()
        logger.info("Reranking monitoring service initialized")
        
        # Initialize RAG optimization service
        from app.services.rag_optimization_service import rag_optimization_service
        await rag_optimization_service.initialize()
        logger.info("RAG optimization service initialized")
        
        # Initialize simple RAG service
        from app.services.simple_rag_service import simple_rag_service
        await simple_rag_service.initialize()
        logger.info("Simple RAG service initialized")
        
        # Initialize multi-stage retrieval service
        from app.services.multi_stage_retrieval import multi_stage_retrieval
        multi_stage_retrieval.vector_store = vector_store_service
        logger.info("Multi-stage retrieval service initialized")
        
        # Initialize reranking monitoring service
        from app.services.reranking_monitor import reranking_monitor
        await reranking_monitor.start_monitoring()
        logger.info("Reranking monitoring service initialized")
        
        # Initialize WebSocket message broker (only if Redis is enabled)
        if getattr(app_settings, 'REDIS_ENABLED', True):
            try:
                from app.api.v1.message_queue import message_broker
                await message_broker.initialize()
                logger.info("WebSocket message broker initialized")
            except Exception as e:
                logger.warning(f"WebSocket message broker initialization failed (Redis may be disabled): {e}")
        else:
            logger.info("WebSocket message broker skipped (Redis disabled)")
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down LangChain Compliance Assistant API...")
    
    # Cleanup connections
    try:
        # Stop document processor workers
        from app.tasks.document_processor import document_processor
        await document_processor.stop()
        
        # Close services
        from app.services.document_service import document_service
        from app.services.storage_service import storage_service
        await storage_service.close()
        
        await vector_store_service.close()
        await unified_llm_service.close()
        await embedding_service.close()
        
        # Stop reranking monitoring service
        from app.services.reranking_monitor import reranking_monitor
        await reranking_monitor.stop_monitoring()
        if getattr(app_settings, 'REDIS_ENABLED', True):
            try:
                from app.api.v1.message_queue import message_broker
                await message_broker.shutdown()
            except Exception as e:
                logger.warning(f"Error shutting down message broker: {e}")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


# Create FastAPI app instance
app = FastAPI(
    title="LangChain Compliance Assistant API",
    description="Intelligent compliance assistance powered by LangChain and RAG",
    version="1.0.0",
    docs_url="/api/docs" if app_settings.ENABLE_DOCS else None,
    redoc_url="/api/redoc" if app_settings.ENABLE_DOCS else None,
    openapi_url="/api/openapi.json" if app_settings.ENABLE_DOCS else None,
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=app_settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(RateLimitMiddleware, requests_per_minute=app_settings.RATE_LIMIT_PER_MINUTE)
app.middleware("http")(error_handler_middleware)

# Include API routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(knowledge.router, prefix="/api/v1/knowledge", tags=["knowledge"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["documents"])
app.include_router(settings.router, prefix="/api/v1/settings", tags=["settings"])
app.include_router(test.router, prefix="/api/v1/test", tags=["test"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])
# app.include_router(audit_enhanced.router, prefix="/api/v1", tags=["audit-enhanced"])
app.include_router(audit_websocket.router, prefix="/api/v1", tags=["audit-websocket"])
app.include_router(monitoring.router, prefix="/api/v1", tags=["monitoring"])
app.include_router(security_enhancement.router, prefix="/api/v1", tags=["security-enhancement"])
app.include_router(security_testing.router, prefix="/api/v1", tags=["security-testing"])
app.include_router(rag_optimization.router, tags=["rag-optimization"])
app.include_router(simple_chat.router, prefix="/api/v1", tags=["simple-chat"])
app.include_router(reranking.router, prefix="/api/v1", tags=["reranking"])
app.include_router(multi_stage_retrieval.router, prefix="/api/v1", tags=["multi-stage-retrieval"])
app.include_router(reranking_optimization.router, prefix="/api/v1", tags=["reranking-optimization"])
app.include_router(reranking_monitoring.router, prefix="/api/v1", tags=["reranking-monitoring"])
app.include_router(rag_stage4_integration.router, tags=["rag-stage4-integration"])
app.include_router(rag_stage4_performance.router, tags=["rag-stage4-performance"])
app.include_router(compliance.router, prefix="/api/v1", tags=["compliance"])
app.include_router(report_generation.router, prefix="/api/v1", tags=["report-generation"])
app.include_router(real_time_monitoring.router, prefix="/api/v1", tags=["real-time-monitoring"])

app.include_router(access_control.router, tags=["access-control"])
app.include_router(enhanced_audit.router, tags=["enhanced-audit"])
app.include_router(skill_format.router, tags=["skill-format"])
<<<<<<< HEAD
=======

# Include unified RAG router
from app.api.v1 import unified_rag
app.include_router(unified_rag.router, tags=["unified-rag"])
>>>>>>> archive

# Include WebSocket routers
from app.api.v1 import websocket
app.include_router(websocket.router, prefix="/api/v1", tags=["websocket"])

# Root endpoint
@app.get("/", tags=["root"])
async def root() -> Dict[str, Any]:
    """
    Root endpoint returning API information
    """
    return {
        "name": "LangChain Compliance Assistant API",
        "version": "1.0.0",
        "status": "healthy",
        "environment": app_settings.ENVIRONMENT,
        "docs": "/api/docs" if app_settings.ENABLE_DOCS else None
    }

# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check() -> Dict[str, Any]:
    """
    Health check endpoint for monitoring
    """
    health_status = {
        "status": "healthy",
        "services": {}
    }
    
    try:
        # Check vector store
        from app.services.vector_store import vector_store_service
        health_status["services"]["vector_store"] = await vector_store_service.health_check()
    except Exception as e:
        health_status["services"]["vector_store"] = {"status": "unhealthy", "error": str(e)}
        health_status["status"] = "degraded"
    
    try:
        # Check LLM service (using unified service)
        from app.services.llm_service_enhanced import unified_llm_service
        health_status["services"]["llm"] = await unified_llm_service.health_check()
    except Exception as e:
        health_status["services"]["llm"] = {"status": "unhealthy", "error": str(e)}
        health_status["status"] = "degraded"
    
    try:
        # Check embedding service
        from app.services.embedding_service import embedding_service
        health_status["services"]["embedding"] = await embedding_service.health_check()
    except Exception as e:
        health_status["services"]["embedding"] = {"status": "unhealthy", "error": str(e)}
        health_status["status"] = "degraded"
    
    return health_status

# Metrics endpoint
@app.get("/metrics", tags=["monitoring"])
async def metrics() -> Dict[str, Any]:
    """
    Metrics endpoint for monitoring
    """
    from app.core.metrics import get_metrics
    return await get_metrics()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=app_settings.HOST,
        port=app_settings.PORT,
        reload=app_settings.DEBUG,
        log_level=app_settings.LOG_LEVEL.lower()
    )