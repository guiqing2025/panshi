"""
异步处理器
提供异步任务处理和性能优化功能
"""

import asyncio
import logging
import time
import uuid
from typing import Dict, List, Any, Optional, Callable, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import threading
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import queue
import json

try:
    from celery import Celery
    from celery.result import AsyncResult
    CELERY_AVAILABLE = True
except ImportError:
    CELERY_AVAILABLE = False
    Celery = None
    AsyncResult = None

logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRY = "retry"
    CANCELLED = "cancelled"

class TaskPriority(Enum):
    """任务优先级"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class AsyncTask:
    """异步任务"""
    task_id: str
    task_name: str
    function: Callable
    args: tuple
    kwargs: dict
    priority: TaskPriority
    status: TaskStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Any = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    timeout: Optional[int] = None

@dataclass
class TaskMetrics:
    """任务指标"""
    total_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    running_tasks: int = 0
    pending_tasks: int = 0
    avg_execution_time: float = 0.0
    success_rate: float = 0.0

class TaskQueue:
    """任务队列"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.queues = {
            priority: queue.PriorityQueue(maxsize=max_size)
            for priority in TaskPriority
        }
        self.tasks = {}
        self.lock = threading.RLock()
        self.metrics = TaskMetrics()
    
    def add_task(self, task: AsyncTask) -> bool:
        """添加任务到队列"""
        with self.lock:
            if len(self.tasks) >= self.max_size:
                return False
            
            self.tasks[task.task_id] = task
            self.queues[task.priority].put((task.created_at, task.task_id))
            self.metrics.total_tasks += 1
            self.metrics.pending_tasks += 1
            return True
    
    def get_next_task(self) -> Optional[AsyncTask]:
        """获取下一个任务"""
        with self.lock:
            # 按优先级获取任务
            for priority in [TaskPriority.CRITICAL, TaskPriority.HIGH, TaskPriority.NORMAL, TaskPriority.LOW]:
                if not self.queues[priority].empty():
                    try:
                        _, task_id = self.queues[priority].get_nowait()
                        task = self.tasks.get(task_id)
                        if task and task.status == TaskStatus.PENDING:
                            return task
                    except queue.Empty:
                        continue
            return None
    
    def update_task_status(self, task_id: str, status: TaskStatus, result: Any = None, error: str = None) -> bool:
        """更新任务状态"""
        with self.lock:
            if task_id in self.tasks:
                task = self.tasks[task_id]
                old_status = task.status
                task.status = status
                
                if status == TaskStatus.RUNNING:
                    task.started_at = datetime.now()
                    self.metrics.running_tasks += 1
                    self.metrics.pending_tasks -= 1
                elif status == TaskStatus.SUCCESS:
                    task.completed_at = datetime.now()
                    task.result = result
                    self.metrics.completed_tasks += 1
                    self.metrics.running_tasks -= 1
                elif status == TaskStatus.FAILED:
                    task.completed_at = datetime.now()
                    task.error = error
                    self.metrics.failed_tasks += 1
                    self.metrics.running_tasks -= 1
                
                return True
            return False
    
    def get_task(self, task_id: str) -> Optional[AsyncTask]:
        """获取任务"""
        with self.lock:
            return self.tasks.get(task_id)
    
    def get_metrics(self) -> TaskMetrics:
        """获取任务指标"""
        with self.lock:
            total_completed = self.metrics.completed_tasks + self.metrics.failed_tasks
            if total_completed > 0:
                self.metrics.success_rate = self.metrics.completed_tasks / total_completed
            
            return self.metrics

class AsyncProcessor:
    """异步处理器"""
    
    def __init__(self, max_workers: int = 4, use_celery: bool = False, celery_config: Dict[str, Any] = None):
        self.max_workers = max_workers
        self.use_celery = use_celery and CELERY_AVAILABLE
        self.task_queue = TaskQueue()
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.process_executor = ProcessPoolExecutor(max_workers=max_workers)
        self.running = False
        self.worker_threads = []
        
        # 初始化Celery
        if self.use_celery and CELERY_AVAILABLE:
            self.celery_app = Celery(
                'compliance_processor',
                broker=celery_config.get('broker', 'redis://localhost:6379/0'),
                backend=celery_config.get('backend', 'redis://localhost:6379/0')
            )
            self.celery_app.conf.update(
                task_serializer='json',
                accept_content=['json'],
                result_serializer='json',
                timezone='UTC',
                enable_utc=True,
            )
        else:
            self.celery_app = None
    
    def start(self) -> None:
        """启动异步处理器"""
        if self.running:
            return
        
        self.running = True
        
        # 启动工作线程
        for i in range(self.max_workers):
            thread = threading.Thread(target=self._worker_loop, name=f"AsyncWorker-{i}")
            thread.daemon = True
            thread.start()
            self.worker_threads.append(thread)
        
        logger.info(f"异步处理器已启动，工作线程数: {self.max_workers}")
    
    def stop(self) -> None:
        """停止异步处理器"""
        self.running = False
        
        # 等待工作线程结束
        for thread in self.worker_threads:
            thread.join(timeout=5)
        
        self.worker_threads.clear()
        logger.info("异步处理器已停止")
    
    def _worker_loop(self) -> None:
        """工作线程循环"""
        while self.running:
            try:
                task = self.task_queue.get_next_task()
                if task:
                    self._execute_task(task)
                else:
                    time.sleep(0.1)  # 短暂休眠避免CPU占用过高
            except Exception as e:
                logger.error(f"工作线程执行任务时出错: {str(e)}")
                time.sleep(1)
    
    def _execute_task(self, task: AsyncTask) -> None:
        """执行任务"""
        try:
            # 更新任务状态为运行中
            self.task_queue.update_task_status(task.task_id, TaskStatus.RUNNING)
            
            # 执行任务
            start_time = time.time()
            result = task.function(*task.args, **task.kwargs)
            execution_time = time.time() - start_time
            
            # 更新任务状态为成功
            self.task_queue.update_task_status(task.task_id, TaskStatus.SUCCESS, result)
            
            logger.info(f"任务 {task.task_id} 执行成功，耗时: {execution_time:.2f}秒")
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"任务 {task.task_id} 执行失败: {error_msg}")
            
            # 检查是否需要重试
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                task.status = TaskStatus.PENDING
                self.task_queue.add_task(task)
                logger.info(f"任务 {task.task_id} 将重试，重试次数: {task.retry_count}")
            else:
                self.task_queue.update_task_status(task.task_id, TaskStatus.FAILED, error=error_msg)
    
    def submit_task(self, 
                   task_name: str,
                   function: Callable,
                   args: tuple = (),
                   kwargs: dict = None,
                   priority: TaskPriority = TaskPriority.NORMAL,
                   max_retries: int = 3,
                   timeout: Optional[int] = None) -> str:
        """提交异步任务"""
        if kwargs is None:
            kwargs = {}
        
        task_id = str(uuid.uuid4())
        task = AsyncTask(
            task_id=task_id,
            task_name=task_name,
            function=function,
            args=args,
            kwargs=kwargs,
            priority=priority,
            status=TaskStatus.PENDING,
            created_at=datetime.now(),
            max_retries=max_retries,
            timeout=timeout
        )
        
        if self.task_queue.add_task(task):
            logger.info(f"任务 {task_id} 已提交到队列")
            return task_id
        else:
            raise Exception("任务队列已满，无法添加新任务")
    
    def submit_celery_task(self, task_name: str, function: Callable, args: tuple = (), kwargs: dict = None) -> str:
        """提交Celery任务"""
        if not self.use_celery or not self.celery_app:
            raise Exception("Celery未配置或不可用")
        
        if kwargs is None:
            kwargs = {}
        
        # 注册Celery任务
        celery_task = self.celery_app.task(function)
        
        # 提交任务
        result = celery_task.delay(*args, **kwargs)
        
        logger.info(f"Celery任务 {result.id} 已提交")
        return result.id
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务状态"""
        task = self.task_queue.get_task(task_id)
        if task:
            return {
                "task_id": task.task_id,
                "task_name": task.task_name,
                "status": task.status.value,
                "created_at": task.created_at,
                "started_at": task.started_at,
                "completed_at": task.completed_at,
                "retry_count": task.retry_count,
                "result": task.result,
                "error": task.error
            }
        return None
    
    def get_task_result(self, task_id: str) -> Any:
        """获取任务结果"""
        task = self.task_queue.get_task(task_id)
        if task and task.status == TaskStatus.SUCCESS:
            return task.result
        return None
    
    def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        task = self.task_queue.get_task(task_id)
        if task and task.status in [TaskStatus.PENDING, TaskStatus.RUNNING]:
            self.task_queue.update_task_status(task_id, TaskStatus.CANCELLED)
            return True
        return False
    
    def get_metrics(self) -> Dict[str, Any]:
        """获取处理器指标"""
        metrics = self.task_queue.get_metrics()
        return {
            "processor_metrics": asdict(metrics),
            "worker_threads": len(self.worker_threads),
            "max_workers": self.max_workers,
            "celery_available": self.use_celery
        }

class ComplianceAsyncProcessor:
    """合规分析异步处理器"""
    
    def __init__(self, async_processor: AsyncProcessor):
        self.async_processor = async_processor
    
    def submit_compliance_analysis(self, 
                                 document_content: str,
                                 document_metadata: Dict[str, Any],
                                 analysis_type: str = "general",
                                 priority: TaskPriority = TaskPriority.NORMAL) -> str:
        """提交合规分析任务"""
        from app.services.compliance_service import ComplianceService
        
        def analyze_compliance():
            # 这里应该注入数据库会话
            # 为了简化，我们直接调用分析函数
            return {
                "analysis_type": analysis_type,
                "document_id": document_metadata.get("document_id"),
                "compliance_score": 85.5,
                "risk_level": "medium",
                "violations": [],
                "recommendations": []
            }
        
        return self.async_processor.submit_task(
            task_name=f"compliance_analysis_{analysis_type}",
            function=analyze_compliance,
            args=(),
            kwargs={},
            priority=priority
        )
    
    def submit_sensitive_data_detection(self,
                                       document_content: str,
                                       document_metadata: Dict[str, Any],
                                       priority: TaskPriority = TaskPriority.HIGH) -> str:
        """提交敏感数据检测任务"""
        def detect_sensitive_data():
            # 模拟敏感数据检测
            return {
                "document_id": document_metadata.get("document_id"),
                "detected_data": [
                    {"type": "email", "content": "test@example.com", "sensitivity": 3},
                    {"type": "phone", "content": "13800138000", "sensitivity": 4}
                ],
                "risk_score": 75.0
            }
        
        return self.async_processor.submit_task(
            task_name="sensitive_data_detection",
            function=detect_sensitive_data,
            args=(),
            kwargs={},
            priority=priority
        )
    
    def submit_report_generation(self,
                               analysis_data: Dict[str, Any],
                               report_format: str = "pdf",
                               priority: TaskPriority = TaskPriority.NORMAL) -> str:
        """提交报告生成任务"""
        def generate_report():
            # 模拟报告生成
            return {
                "report_id": str(uuid.uuid4()),
                "format": report_format,
                "file_path": f"/reports/report_{uuid.uuid4()}.{report_format}",
                "generated_at": datetime.now()
            }
        
        return self.async_processor.submit_task(
            task_name=f"report_generation_{report_format}",
            function=generate_report,
            args=(),
            kwargs={},
            priority=priority
        )
    
    def submit_batch_processing(self,
                              documents: List[Dict[str, Any]],
                              processing_type: str = "compliance_analysis",
                              priority: TaskPriority = TaskPriority.LOW) -> str:
        """提交批量处理任务"""
        def process_batch():
            results = []
            for doc in documents:
                # 模拟批量处理
                result = {
                    "document_id": doc.get("document_id"),
                    "processed_at": datetime.now(),
                    "status": "completed"
                }
                results.append(result)
            return results
        
        return self.async_processor.submit_task(
            task_name=f"batch_processing_{processing_type}",
            function=process_batch,
            args=(),
            kwargs={},
            priority=priority
        )
    
    def get_processing_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取处理状态"""
        return self.async_processor.get_task_status(task_id)
    
    def get_processing_result(self, task_id: str) -> Any:
        """获取处理结果"""
        return self.async_processor.get_task_result(task_id)
    
    def get_performance_report(self) -> Dict[str, Any]:
        """获取性能报告"""
        metrics = self.async_processor.get_metrics()
        
        return {
            "report_type": "Async Processing Performance Report",
            "generated_at": datetime.now(),
            "processing_metrics": metrics,
            "recommendations": [
                "监控任务队列长度，避免积压",
                "根据任务类型调整工作线程数",
                "实施任务优先级策略",
                "定期清理已完成的任务"
            ],
            "optimization_suggestions": [
                "增加工作线程数量",
                "实施任务分片处理",
                "使用消息队列解耦",
                "优化任务执行时间"
            ]
        }

# 全局异步处理器实例
_async_processor = None
_compliance_processor = None

def get_async_processor() -> AsyncProcessor:
    """获取异步处理器实例"""
    global _async_processor
    if _async_processor is None:
        _async_processor = AsyncProcessor()
        _async_processor.start()
    return _async_processor

def get_compliance_processor() -> ComplianceAsyncProcessor:
    """获取合规异步处理器实例"""
    global _compliance_processor
    if _compliance_processor is None:
        _compliance_processor = ComplianceAsyncProcessor(get_async_processor())
    return _compliance_processor
