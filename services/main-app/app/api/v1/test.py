"""
Test endpoints for RAG functionality without authentication
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
import logging

from app.services.chat_service import chat_service
from app.services.vector_store import vector_store_service
from app.services.llm_service_enhanced import unified_llm_service
from app.services.embedding_service import embedding_service
from app.core.performance_config import performance_config

router = APIRouter()
logger = logging.getLogger(__name__)


class TestChatRequest(BaseModel):
    """Test chat request model"""
    message: str = Field(..., description="User message")
    context: Optional[str] = Field(None, description="Optional context")
    use_rag: bool = Field(default=True, description="Whether to use RAG")
    temperature: Optional[float] = Field(default=0.7, description="Temperature for generation")
    max_tokens: Optional[int] = Field(default=512, description="Maximum tokens to generate")
    response_type: Optional[str] = Field(default="standard", description="Response type: quick, standard, detailed, analysis")


class TestEmbeddingRequest(BaseModel):
    """Test embedding request model"""
    text: str = Field(..., description="Text to embed")


class TestDocumentRequest(BaseModel):
    """Test document request model"""
    content: str = Field(..., description="Document content")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Document metadata")


@router.post("/chat")
async def test_chat(request: TestChatRequest) -> Dict[str, Any]:
    """
    Test chat endpoint without authentication with performance optimization
    """
    import time
    start_time = time.time()
    
    try:
        logger.info(f"Test chat request: {request.message[:50]}...")
        
        # Get performance-optimized configuration
        perf_config = performance_config.get_config_for_type(request.response_type or "standard")
        
        # Calculate optimal parameters
        optimal_tokens = performance_config.get_optimal_tokens(
            len(request.message), 
            request.response_type or "standard"
        )
        optimal_timeout = performance_config.get_optimal_timeout(optimal_tokens)
        
        # Use provided max_tokens or calculated optimal tokens
        final_max_tokens = request.max_tokens or optimal_tokens
        
        logger.info(f"Performance config - Tokens: {final_max_tokens}, Timeout: {optimal_timeout}s, Type: {request.response_type}")
        
        if request.use_rag:
            # Use real RAG service for knowledge base retrieval
            from app.services.simple_rag_service import simple_rag_service
            
            # Initialize if needed
            if not simple_rag_service._initialized:
                await simple_rag_service.initialize()
            
            # Use real RAG query with knowledge base
            result = await simple_rag_service.ask_question(request.message)
            
            response = result.get("answer", "")
            optimization_info = {
                "response_time": result.get("response_time", 0.0),
                "docs_retrieved": result.get("docs_retrieved", 0),
                "method": "real_rag"
            }
        else:
            # Direct LLM call with optimized parameters
            response = await unified_llm_service.generate(
                messages=request.message,
                max_tokens=final_max_tokens,
                temperature=request.temperature or perf_config["temperature"]
            )
            optimization_info = {}
        
        end_time = time.time()
        response_time = end_time - start_time
        
        # Log slow requests
        if performance_config.LOG_SLOW_REQUESTS and response_time > performance_config.SLOW_REQUEST_THRESHOLD:
            logger.warning(f"Slow request detected: {response_time:.2f}s (threshold: {performance_config.SLOW_REQUEST_THRESHOLD}s)")
        
        return {
            "status": "success",
            "message": request.message,
            "response": response,
            "used_rag": request.use_rag,
            "performance": {
                "response_time": round(response_time, 2),
                "optimization": optimization_info,
                "max_tokens": final_max_tokens,
                "response_type": request.response_type,
                "timeout_configured": optimal_timeout
            }
        }
        
    except Exception as e:
        end_time = time.time()
        response_time = end_time - start_time
        logger.error(f"Test chat error after {response_time:.2f}s: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/embedding")
async def test_embedding(request: TestEmbeddingRequest) -> Dict[str, Any]:
    """
    Test embedding generation endpoint
    """
    try:
        logger.info(f"Test embedding request for text: {request.text[:50]}...")
        
        # Generate embedding
        embedding = await embedding_service.embed_query(request.text)
        
        return {
            "status": "success",
            "text": request.text,
            "embedding_size": len(embedding) if embedding else 0,
            "embedding_sample": embedding[:5] if embedding else None
        }
        
    except Exception as e:
        logger.error(f"Test embedding error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/add-document")
async def test_add_document(request: TestDocumentRequest) -> Dict[str, Any]:
    """
    Test adding document to vector store
    """
    try:
        logger.info("Test add document request")
        
        # Add document to vector store
        success = await vector_store_service.add_documents([{
            "content": request.content,
            "metadata": request.metadata
        }])
        
        return {
            "status": "success" if success else "failed",
            "message": "Document added to vector store" if success else "Failed to add document"
        }
        
    except Exception as e:
        logger.error(f"Test add document error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search")
async def test_search(query: str, k: int = 5) -> Dict[str, Any]:
    """
    Test vector store search
    """
    try:
        logger.info(f"Test search request: {query}")
        
        # Search in vector store
        results = await vector_store_service.search(
            query=query,
            k=k
        )
        
        return {
            "status": "success",
            "query": query,
            "num_results": len(results),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Test search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/services-status")
async def test_services_status() -> Dict[str, Any]:
    """
    Get status of all services
    """
    try:
        status = {
            "llm_service": await llm_service.health_check(),
            "embedding_service": await embedding_service.health_check(),
            "vector_store": await vector_store_service.health_check(),
            "chat_service": {
                "status": "healthy" if chat_service.rag_chain else "not_initialized"
            }
        }
        
        return {
            "status": "success",
            "services": status
        }
        
    except Exception as e:
        logger.error(f"Test services status error: {e}")
        return {
            "status": "error",
            "error": str(e)
        }


@router.post("/test-rag-pipeline")
async def test_rag_pipeline() -> Dict[str, Any]:
    """
    Test the complete RAG pipeline with sample data
    """
    try:
        logger.info("Testing complete RAG pipeline")
        
        # Step 1: Add test documents
        test_docs = [
            {
                "content": "LangChain is a framework for developing applications powered by language models.",
                "metadata": {"source": "test", "topic": "langchain"}
            },
            {
                "content": "RAG (Retrieval-Augmented Generation) combines retrieval with generation for better responses.",
                "metadata": {"source": "test", "topic": "rag"}
            },
            {
                "content": "Compliance management involves ensuring adherence to regulations and standards.",
                "metadata": {"source": "test", "topic": "compliance"}
            }
        ]
        
        add_result = await vector_store_service.add_documents(test_docs)
        
        # Step 2: Test retrieval
        search_results = await vector_store_service.search(
            query="What is RAG?",
            k=2
        )
        
        # Step 3: Test generation with context
        chat_result = await chat_service.process_message(
            message="Explain RAG in simple terms",
            session_id="test-pipeline"
        )
        chat_response = chat_result.get("response", "")
        
        return {
            "status": "success",
            "pipeline_test": {
                "documents_added": add_result,
                "retrieval_count": len(search_results),
                "retrieval_sample": search_results[0] if search_results else None,
                "generation_response": chat_response
            }
        }
        
    except Exception as e:
        logger.error(f"RAG pipeline test error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat-fast")
async def test_chat_fast(request: TestChatRequest) -> Dict[str, Any]:
    """
    快速测试聊天端点，使用简化的RAG处理
    """
    import time
    start_time = time.time()
    
    try:
        logger.info(f"Fast chat request: {request.message[:50]}...")
        
        if request.use_rag:
            # 使用简化的RAG处理
            from app.services.simple_rag_service import simple_rag_service
            
            # 初始化RAG服务
            if not simple_rag_service._initialized:
                await simple_rag_service.initialize()
            
            # 直接调用RAG服务
            result = await simple_rag_service.ask_question(request.message)
            
            response = result.get("answer", "")
            optimization_info = {
                "response_time": result.get("response_time", 0.0),
                "docs_retrieved": result.get("docs_retrieved", 0),
                "method": "fast_rag"
            }
        else:
            # 直接LLM调用
            response = await unified_llm_service.generate(
                messages=request.message,
                max_tokens=512,
                temperature=0.7
            )
            optimization_info = {"method": "direct_llm"}
        
        end_time = time.time()
        response_time = end_time - start_time
        
        return {
            "status": "success",
            "response": response,
            "response_time": response_time,
            "optimization_info": optimization_info
        }
        
    except Exception as e:
        logger.error(f"Fast chat error: {e}")
        return {
            "status": "error",
            "message": f"处理请求时出错: {str(e)}",
            "response_time": time.time() - start_time
        }

@router.post("/chat-simple")
async def test_chat_simple(request: TestChatRequest) -> Dict[str, Any]:
    """
    简单测试聊天端点，使用优化的RAG处理，支持任何文档
    """
    import time
    start_time = time.time()
    
    try:
        logger.info(f"Simple chat request: {request.message[:50]}...")
        
        if request.use_rag:
            # 使用优化的RAG服务
            from app.services.simple_rag_service import simple_rag_service
            
            # 初始化RAG服务
            if not simple_rag_service._initialized:
                await simple_rag_service.initialize()
            
            # 使用优化的参数调用RAG服务
            result = await simple_rag_service.ask_question(request.message)
            
            response = result.get("answer", "")
            docs_retrieved = result.get("docs_retrieved", 0)
            
            # 如果没有检索到文档，提供友好的提示
            if not response or docs_retrieved == 0:
                response = f"""根据您的问题"{request.message}"，我在当前文档库中没有找到相关的文档内容。

**可能的原因：**
1. 文档库中还没有上传相关文档
2. 问题关键词与文档内容不匹配
3. 文档还在处理中，尚未完成向量化

**建议：**
1. 请先上传相关文档到文档库
2. 尝试使用不同的关键词提问
3. 检查文档是否已成功处理并添加到向量存储中

**当前文档库状态：**
- 已检索文档数量：{docs_retrieved}
- 请确保相关文档已正确上传和处理"""
            
            optimization_info = {
                "response_time": result.get("response_time", 0.0),
                "docs_retrieved": docs_retrieved,
                "method": "optimized_rag"
            }
        else:
            # 直接LLM调用
            response = await unified_llm_service.generate(
                messages=request.message,
                max_tokens=1000,
                temperature=0.7
            )
            optimization_info = {"method": "direct_llm"}
        
        end_time = time.time()
        response_time = end_time - start_time
        
        return {
            "status": "success",
            "response": response,
            "response_time": response_time,
            "optimization_info": optimization_info
        }
        
    except Exception as e:
        logger.error(f"Simple chat error: {e}")
        return {
            "status": "error",
            "message": f"处理请求时出错: {str(e)}",
            "response_time": time.time() - start_time
        }

@router.post("/chat-quick")
async def test_chat_quick(request: TestChatRequest) -> Dict[str, Any]:
    """
    快速测试聊天端点，立即返回响应
    """
    import time
    start_time = time.time()
    
    try:
        logger.info(f"Quick chat request: {request.message[:50]}...")
        
        # 立即返回一个测试响应
        response = f"""# 测试响应

您的问题：{request.message}

这是一个快速测试响应，用于验证API连接是否正常。

**系统状态：**
- 后端服务：正常运行
- API端点：响应正常
- 时间戳：{time.strftime('%Y-%m-%d %H:%M:%S')}

**说明：**
这是一个测试端点，用于验证前后端连接。如果您需要基于文档库的真实回答，请使用其他端点。

**建议：**
1. 确保文档库中有相关文档
2. 使用正确的关键词提问
3. 检查文档是否已成功处理"""
        
        end_time = time.time()
        response_time = end_time - start_time
        
        return {
            "status": "success",
            "response": response,
            "response_time": response_time,
            "optimization_info": {
                "method": "quick_test",
                "docs_retrieved": 0
            }
        }
        
    except Exception as e:
        logger.error(f"Quick chat error: {e}")
        return {
            "status": "error",
            "message": f"处理请求时出错: {str(e)}",
            "response_time": time.time() - start_time
        }