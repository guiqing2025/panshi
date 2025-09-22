"""
RAG优化服务 - 统一重排序功能集成
集成多级检索、重排序优化、监控和增强RAG链
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from app.core.config import settings
from app.services.multi_stage_retrieval import multi_stage_retrieval
from app.services.reranking_optimizer import reranking_optimizer
from app.services.reranking_monitor import reranking_monitor
from app.chains.enhanced_rag_chain import enhanced_rag_chain

logger = logging.getLogger(__name__)


class RAGOptimizationRequest(BaseModel):
    """RAG优化请求模型"""
    query: str
    mode: str = "standard"  # "quick", "standard", "detailed", "enhanced"
    use_reranking: bool = True
    adaptive_strategy: bool = True
    max_tokens: int = 1024


class RAGOptimizationResponse(BaseModel):
    """RAG优化响应模型"""
    query: str
    response: str
    mode: str
    used_rag: bool
    reranking_used: bool
    adaptive_strategy_used: bool
    confidence_score: float
    performance_metrics: Dict[str, Any]
    optimization_suggestions: List[str]


class RAGOptimizationService:
    """RAG优化服务 - 统一重排序功能集成"""
    
    def __init__(self):
        self.multi_stage_retrieval = multi_stage_retrieval
        self.reranking_optimizer = reranking_optimizer
        self.reranking_monitor = reranking_monitor
        self.enhanced_rag_chain = enhanced_rag_chain
        
        # 服务状态
        self.is_initialized = False
        self.monitoring_started = False
        
        # 性能统计
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "quick_mode_requests": 0,
            "standard_mode_requests": 0,
            "detailed_mode_requests": 0,
            "enhanced_mode_requests": 0,
            "adaptive_strategy_requests": 0,
            "total_time": 0.0,
            "avg_response_time": 0.0
        }
    
    async def initialize(self):
        """初始化服务"""
        if self.is_initialized:
            return
        
        try:
            # 启动监控服务
            if not self.monitoring_started:
                await self.reranking_monitor.start_monitoring()
                self.monitoring_started = True
                logger.info("重排序监控服务已启动")
            
            self.is_initialized = True
            logger.info("RAG优化服务初始化完成")
            
        except Exception as e:
            logger.error(f"RAG优化服务初始化失败: {e}")
            raise
    
    async def optimize_query(self, request: RAGOptimizationRequest) -> RAGOptimizationResponse:
        """
        优化查询处理
        
        Args:
            request: RAG优化请求
            
        Returns:
            RAGOptimizationResponse: RAG优化响应
        """
        if not self.is_initialized:
            await self.initialize()
        
        start_time = asyncio.get_event_loop().time()
        self.stats["total_requests"] += 1
        
        try:
            # 根据模式选择处理策略
            if request.mode == "quick":
                response = await self._handle_quick_mode(request)
                self.stats["quick_mode_requests"] += 1
            elif request.mode == "standard":
                response = await self._handle_standard_mode(request)
                self.stats["standard_mode_requests"] += 1
            elif request.mode == "detailed":
                response = await self._handle_detailed_mode(request)
                self.stats["detailed_mode_requests"] += 1
            elif request.mode == "enhanced":
                response = await self._handle_enhanced_mode(request)
                self.stats["enhanced_mode_requests"] += 1
            else:
                raise ValueError(f"不支持的模式: {request.mode}")
            
            # 记录性能指标
            total_time = (asyncio.get_event_loop().time() - start_time) * 1000
            
            await self.reranking_optimizer.record_performance(
                query=request.query,
                response_time_ms=total_time,
                config=self._get_current_config(request),
                accuracy_score=response.confidence_score,
                relevance_score=response.confidence_score
            )
            
            # 更新统计
            self.stats["successful_requests"] += 1
            self.stats["total_time"] += total_time
            self.stats["avg_response_time"] = (
                self.stats["total_time"] / self.stats["successful_requests"]
            )
            
            if request.adaptive_strategy:
                self.stats["adaptive_strategy_requests"] += 1
            
            # 生成优化建议
            optimization_suggestions = self._generate_optimization_suggestions(request, response)
            
            # 获取性能指标
            performance_metrics = self._get_performance_metrics()
            
            logger.info(f"RAG优化查询完成: 模式={request.mode}, 查询='{request.query[:50]}...', 时间={total_time:.2f}ms")
            
            return RAGOptimizationResponse(
                query=request.query,
                response=response.response,
                mode=request.mode,
                used_rag=response.used_rag,
                reranking_used=response.reranking_used,
                adaptive_strategy_used=request.adaptive_strategy,
                confidence_score=response.confidence_score,
                performance_metrics=performance_metrics,
                optimization_suggestions=optimization_suggestions
            )
            
        except Exception as e:
            logger.error(f"RAG优化查询失败: {e}")
            self.stats["failed_requests"] += 1
            
            total_time = (asyncio.get_event_loop().time() - start_time) * 1000
            
            return RAGOptimizationResponse(
                query=request.query,
                response=f"抱歉，处理您的请求时出现错误：{str(e)}",
                mode=request.mode,
                used_rag=False,
                reranking_used=False,
                adaptive_strategy_used=False,
                confidence_score=0.0,
                performance_metrics={},
                optimization_suggestions=["请检查系统配置或稍后重试"]
            )
    
    async def _handle_quick_mode(self, request: RAGOptimizationRequest) -> Any:
        """处理快速模式"""
        return await self.enhanced_rag_chain.quick_response(request.query)
    
    async def _handle_standard_mode(self, request: RAGOptimizationRequest) -> Any:
        """处理标准模式"""
        if request.adaptive_strategy:
            # 使用自适应策略
            return await self.multi_stage_retrieval.adaptive_retrieval(
                query=request.query,
                top_k=10
            )
        else:
            return await self.enhanced_rag_chain.standard_response(request.query)
    
    async def _handle_detailed_mode(self, request: RAGOptimizationRequest) -> Any:
        """处理详细模式"""
        return await self.enhanced_rag_chain.detailed_response(request.query)
    
    async def _handle_enhanced_mode(self, request: RAGOptimizationRequest) -> Any:
        """处理增强模式"""
        # 使用最优配置
        optimal_config = self.reranking_optimizer.get_optimal_config("complex")
        
        from app.chains.enhanced_rag_chain import EnhancedRAGRequest
        
        enhanced_request = EnhancedRAGRequest(
            query=request.query,
            use_reranking=request.use_reranking,
            top_k=optimal_config.top_k,
            rerank_top_k=optimal_config.rerank_top_k,
            similarity_threshold=optimal_config.similarity_threshold,
            response_type="detailed",
            max_tokens=request.max_tokens
        )
        
        return await self.enhanced_rag_chain.ainvoke(enhanced_request)
    
    def _get_current_config(self, request: RAGOptimizationRequest) -> Any:
        """获取当前配置"""
        from app.services.reranking_optimizer import OptimizationConfig
        
        if request.mode == "quick":
            return OptimizationConfig(top_k=5, similarity_threshold=0.8, rerank_top_k=3)
        elif request.mode == "standard":
            return OptimizationConfig(top_k=10, similarity_threshold=0.7, rerank_top_k=5)
        elif request.mode == "detailed":
            return OptimizationConfig(top_k=15, similarity_threshold=0.6, rerank_top_k=8)
        else:  # enhanced
            return self.reranking_optimizer.get_optimal_config("complex")
    
    def _generate_optimization_suggestions(
        self, 
        request: RAGOptimizationRequest, 
        response: Any
    ) -> List[str]:
        """生成优化建议"""
        suggestions = []
        
        # 基于响应时间建议
        if hasattr(response, 'total_time_ms') and response.total_time_ms > 5000:
            suggestions.append("响应时间较长，建议使用快速模式或减少检索文档数量")
        
        # 基于置信度建议
        if hasattr(response, 'confidence_score') and response.confidence_score < 0.7:
            suggestions.append("置信度较低，建议使用详细模式或启用自适应策略")
        
        # 基于重排序使用情况建议
        if request.use_reranking and not response.reranking_used:
            suggestions.append("重排序功能未启用，建议检查重排序服务状态")
        
        # 基于模式建议
        if request.mode == "quick" and hasattr(response, 'confidence_score') and response.confidence_score < 0.6:
            suggestions.append("快速模式置信度较低，建议使用标准模式")
        
        # 添加通用优化建议
        general_suggestions = self.reranking_optimizer.generate_optimization_recommendations()
        suggestions.extend(general_suggestions[:2])  # 限制建议数量
        
        return suggestions
    
    def _get_performance_metrics(self) -> Dict[str, Any]:
        """获取性能指标"""
        return {
            "rag_optimization_stats": self.stats,
            "multi_stage_retrieval_stats": self.multi_stage_retrieval.get_stats(),
            "reranking_optimizer_stats": self.reranking_optimizer.analyze_performance_trends(),
            "reranking_monitor_dashboard": self.reranking_monitor.get_monitoring_dashboard_data(),
            "enhanced_rag_chain_stats": self.enhanced_rag_chain.get_stats()
        }
    
    async def get_health_status(self) -> Dict[str, Any]:
        """获取健康状态"""
        health_status = self.reranking_monitor.get_health_status()
        alert_summary = self.reranking_monitor.get_alert_summary()
        
        return {
            "service_status": "healthy" if health_status and health_status.status == "healthy" else "unhealthy",
            "reranking_service_health": health_status.dict() if health_status else None,
            "active_alerts": alert_summary["active_alerts"],
            "monitoring_active": self.monitoring_started,
            "service_initialized": self.is_initialized
        }
    
    async def get_optimization_recommendations(self) -> Dict[str, Any]:
        """获取优化建议"""
        return {
            "performance_trends": self.reranking_optimizer.analyze_performance_trends(),
            "optimal_config": self.reranking_optimizer.get_optimal_config("general").dict(),
            "recommendations": self.reranking_optimizer.generate_optimization_recommendations(),
            "monitoring_alerts": self.reranking_monitor.get_active_alerts()
        }
    
    async def optimize_parameters(self, test_queries: List[str]) -> Dict[str, Any]:
        """优化参数"""
        result = await self.reranking_optimizer.optimize_parameters(test_queries)
        return {
            "best_config": result.best_config.dict(),
            "performance_improvement": result.performance_improvement,
            "recommendations": result.recommendations
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            **self.stats,
            "success_rate": (
                self.stats["successful_requests"] / max(1, self.stats["total_requests"])
            ) * 100,
            "mode_distribution": {
                "quick": self.stats["quick_mode_requests"],
                "standard": self.stats["standard_mode_requests"],
                "detailed": self.stats["detailed_mode_requests"],
                "enhanced": self.stats["enhanced_mode_requests"]
            },
            "adaptive_strategy_usage": (
                self.stats["adaptive_strategy_requests"] / max(1, self.stats["total_requests"])
            ) * 100
        }
    
    async def shutdown(self):
        """关闭服务"""
        if self.monitoring_started:
            await self.reranking_monitor.stop_monitoring()
            self.monitoring_started = False
        
        self.is_initialized = False
        logger.info("RAG优化服务已关闭")


# 全局RAG优化服务实例
rag_optimization_service = RAGOptimizationService()