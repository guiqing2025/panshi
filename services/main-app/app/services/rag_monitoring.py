"""
RAG系统监控服务
提供性能监控、错误追踪和使用统计
"""

import logging
import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


class RAGMonitoringService:
    """RAG系统监控服务"""
    
    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        
        # 性能指标
        self.metrics = {
            "queries": deque(maxlen=max_history),
            "errors": deque(maxlen=max_history),
            "stage_times": defaultdict(list),
            "document_counts": deque(maxlen=max_history)
        }
        
        # 服务健康状态
        self.health_status = {
            "embedding": {"status": "unknown", "last_check": None},
            "reranking": {"status": "unknown", "last_check": None},
            "llm": {"status": "unknown", "last_check": None}
        }
    
    def record_query(
        self,
        query: str,
        response_time: float,
        stages_completed: List[str],
        documents_retrieved: int,
        documents_used: int,
        success: bool = True,
        error: Optional[str] = None
    ):
        """记录查询指标"""
        record = {
            "timestamp": datetime.now(),
            "query": query[:100],  # 只保存前100个字符
            "response_time": response_time,
            "stages_completed": stages_completed,
            "documents_retrieved": documents_retrieved,
            "documents_used": documents_used,
            "success": success,
            "error": error
        }
        
        self.metrics["queries"].append(record)
        
        if not success:
            self.metrics["errors"].append(record)
    
    def record_stage_time(self, stage: str, time_ms: float):
        """记录阶段耗时"""
        self.metrics["stage_times"][stage].append(time_ms)
        # 只保留最近的数据
        if len(self.metrics["stage_times"][stage]) > self.max_history:
            self.metrics["stage_times"][stage] = self.metrics["stage_times"][stage][-self.max_history:]
    
    def update_health_status(self, service: str, status: str):
        """更新服务健康状态"""
        if service in self.health_status:
            self.health_status[service]["status"] = status
            self.health_status[service]["last_check"] = datetime.now()
    
    def get_performance_summary(self, hours: int = 24) -> Dict[str, Any]:
        """获取性能摘要"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        recent_queries = [
            q for q in self.metrics["queries"]
            if q["timestamp"] >= cutoff_time
        ]
        
        if not recent_queries:
            return {
                "period_hours": hours,
                "total_queries": 0,
                "successful_queries": 0,
                "failed_queries": 0,
                "avg_response_time": 0.0,
                "p95_response_time": 0.0,
                "p99_response_time": 0.0
            }
        
        successful = [q for q in recent_queries if q["success"]]
        failed = [q for q in recent_queries if not q["success"]]
        
        response_times = [q["response_time"] for q in successful]
        response_times.sort()
        
        total = len(recent_queries)
        success_count = len(successful)
        
        avg_time = sum(response_times) / len(response_times) if response_times else 0.0
        p95_time = response_times[int(len(response_times) * 0.95)] if response_times else 0.0
        p99_time = response_times[int(len(response_times) * 0.99)] if response_times else 0.0
        
        return {
            "period_hours": hours,
            "total_queries": total,
            "successful_queries": success_count,
            "failed_queries": len(failed),
            "success_rate": success_count / total if total > 0 else 0.0,
            "avg_response_time": avg_time,
            "p95_response_time": p95_time,
            "p99_response_time": p99_time,
            "avg_documents_retrieved": sum(q["documents_retrieved"] for q in successful) / success_count if success_count > 0 else 0,
            "avg_documents_used": sum(q["documents_used"] for q in successful) / success_count if success_count > 0 else 0
        }
    
    def get_stage_performance(self) -> Dict[str, Any]:
        """获取各阶段性能"""
        stage_perf = {}
        
        for stage, times in self.metrics["stage_times"].items():
            if times:
                stage_perf[stage] = {
                    "count": len(times),
                    "avg_time_ms": sum(times) / len(times),
                    "min_time_ms": min(times),
                    "max_time_ms": max(times),
                    "p95_time_ms": sorted(times)[int(len(times) * 0.95)] if times else 0.0
                }
        
        return stage_perf
    
    def get_health_status(self) -> Dict[str, Any]:
        """获取健康状态"""
        return {
            "services": self.health_status,
            "overall": "healthy" if all(
                s["status"] == "healthy" for s in self.health_status.values()
            ) else "degraded"
        }
    
    def get_error_summary(self, hours: int = 24) -> Dict[str, Any]:
        """获取错误摘要"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        recent_errors = [
            e for e in self.metrics["errors"]
            if e["timestamp"] >= cutoff_time
        ]
        
        error_types = defaultdict(int)
        for error in recent_errors:
            error_msg = error.get("error", "unknown")
            error_types[error_msg] += 1
        
        return {
            "period_hours": hours,
            "total_errors": len(recent_errors),
            "error_types": dict(error_types),
            "recent_errors": [
                {
                    "timestamp": str(e["timestamp"]),
                    "query": e["query"],
                    "error": e.get("error", "unknown")
                }
                for e in recent_errors[-10:]  # 最近10个错误
            ]
        }
    
    def clear_old_data(self, days: int = 7):
        """清理旧数据"""
        cutoff_time = datetime.now() - timedelta(days=days)
        
        # 清理查询记录
        self.metrics["queries"] = deque(
            [q for q in self.metrics["queries"] if q["timestamp"] >= cutoff_time],
            maxlen=self.max_history
        )
        
        # 清理错误记录
        self.metrics["errors"] = deque(
            [e for e in self.metrics["errors"] if e["timestamp"] >= cutoff_time],
            maxlen=self.max_history
        )
        
        logger.info(f"清理了 {days} 天前的监控数据")


# 全局实例
rag_monitoring = RAGMonitoringService()

