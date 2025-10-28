"""
数据库查询优化器
提供数据库查询性能优化功能
"""

import logging
import time
from typing import Dict, List, Any, Optional, Tuple
from sqlalchemy import text, func, desc, asc, and_, or_
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy.exc import SQLAlchemyError
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta

from app.models.compliance import ComplianceAnalysis, ComplianceRule, SensitiveDataDetection
from app.models.user import User
from app.models.organization import Organization

logger = logging.getLogger(__name__)

@dataclass
class QueryPerformanceMetrics:
    """查询性能指标"""
    query_id: str
    query_type: str
    execution_time: float
    rows_affected: int
    memory_usage: float
    cpu_usage: float
    optimization_suggestions: List[str]

class DatabaseOptimizer:
    """数据库优化器类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.query_cache = {}
        self.performance_metrics = []
        self.optimization_rules = self._initialize_optimization_rules()
    
    def _initialize_optimization_rules(self) -> Dict[str, List[str]]:
        """初始化优化规则"""
        return {
            "index_optimization": [
                "为经常查询的字段添加索引",
                "为外键字段添加索引",
                "为复合查询创建复合索引",
                "定期分析查询计划"
            ],
            "query_optimization": [
                "使用适当的JOIN类型",
                "避免SELECT *查询",
                "使用LIMIT限制结果集",
                "优化WHERE子句条件"
            ],
            "connection_optimization": [
                "使用连接池",
                "设置适当的超时时间",
                "监控连接使用情况",
                "定期清理空闲连接"
            ],
            "cache_optimization": [
                "实现查询结果缓存",
                "使用Redis缓存热点数据",
                "设置合理的缓存过期时间",
                "监控缓存命中率"
            ]
        }
    
    @contextmanager
    def query_performance_monitor(self, query_id: str, query_type: str):
        """查询性能监控上下文管理器"""
        start_time = time.time()
        start_memory = self._get_memory_usage()
        start_cpu = self._get_cpu_usage()
        
        try:
            yield
        finally:
            end_time = time.time()
            end_memory = self._get_memory_usage()
            end_cpu = self._get_cpu_usage()
            
            execution_time = end_time - start_time
            memory_usage = end_memory - start_memory
            cpu_usage = end_cpu - start_cpu
            
            metrics = QueryPerformanceMetrics(
                query_id=query_id,
                query_type=query_type,
                execution_time=execution_time,
                rows_affected=0,  # 将在具体查询中设置
                memory_usage=memory_usage,
                cpu_usage=cpu_usage,
                optimization_suggestions=[]
            )
            
            self.performance_metrics.append(metrics)
            
            # 记录性能日志
            if execution_time > 1.0:  # 超过1秒的查询
                logger.warning(f"慢查询检测: {query_id}, 执行时间: {execution_time:.2f}秒")
    
    def _get_memory_usage(self) -> float:
        """获取内存使用量"""
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / 1024 / 1024  # MB
        except ImportError:
            return 0.0
    
    def _get_cpu_usage(self) -> float:
        """获取CPU使用率"""
        try:
            import psutil
            return psutil.cpu_percent()
        except ImportError:
            return 0.0
    
    def optimize_compliance_analysis_query(self, organization_id: str, start_date: datetime = None, end_date: datetime = None) -> List[ComplianceAnalysis]:
        """优化合规分析查询"""
        with self.query_performance_monitor("compliance_analysis_query", "SELECT"):
            try:
                # 构建基础查询
                query = self.db.query(ComplianceAnalysis).options(
                    joinedload(ComplianceAnalysis.organization),
                    joinedload(ComplianceAnalysis.user)
                )
                
                # 添加过滤条件
                if organization_id:
                    query = query.filter(ComplianceAnalysis.organization_id == organization_id)
                
                if start_date:
                    query = query.filter(ComplianceAnalysis.created_at >= start_date)
                
                if end_date:
                    query = query.filter(ComplianceAnalysis.created_at <= end_date)
                
                # 添加排序
                query = query.order_by(desc(ComplianceAnalysis.created_at))
                
                # 执行查询
                results = query.all()
                
                # 记录查询性能
                self._log_query_performance("compliance_analysis_query", len(results))
                
                return results
                
            except SQLAlchemyError as e:
                logger.error(f"合规分析查询失败: {str(e)}")
                raise
    
    def optimize_sensitive_data_detection_query(self, document_id: str = None, sensitivity_level: str = None) -> List[SensitiveDataDetection]:
        """优化敏感数据检测查询"""
        with self.query_performance_monitor("sensitive_data_detection_query", "SELECT"):
            try:
                # 构建基础查询
                query = self.db.query(SensitiveDataDetection).options(
                    joinedload(SensitiveDataDetection.compliance_analysis)
                )
                
                # 添加过滤条件
                if document_id:
                    query = query.filter(SensitiveDataDetection.document_id == document_id)
                
                if sensitivity_level:
                    query = query.filter(SensitiveDataDetection.sensitivity_level == sensitivity_level)
                
                # 添加排序
                query = query.order_by(desc(SensitiveDataDetection.detected_at))
                
                # 执行查询
                results = query.all()
                
                # 记录查询性能
                self._log_query_performance("sensitive_data_detection_query", len(results))
                
                return results
                
            except SQLAlchemyError as e:
                logger.error(f"敏感数据检测查询失败: {str(e)}")
                raise
    
    def optimize_compliance_rules_query(self, rule_type: str = None, is_active: bool = True) -> List[ComplianceRule]:
        """优化合规规则查询"""
        with self.query_performance_monitor("compliance_rules_query", "SELECT"):
            try:
                # 构建基础查询
                query = self.db.query(ComplianceRule)
                
                # 添加过滤条件
                if rule_type:
                    query = query.filter(ComplianceRule.rule_type == rule_type)
                
                if is_active is not None:
                    query = query.filter(ComplianceRule.is_active == is_active)
                
                # 添加排序
                query = query.order_by(asc(ComplianceRule.priority), asc(ComplianceRule.name))
                
                # 执行查询
                results = query.all()
                
                # 记录查询性能
                self._log_query_performance("compliance_rules_query", len(results))
                
                return results
                
            except SQLAlchemyError as e:
                logger.error(f"合规规则查询失败: {str(e)}")
                raise
    
    def optimize_user_queries(self, organization_id: str = None, role: str = None) -> List[User]:
        """优化用户查询"""
        with self.query_performance_monitor("user_queries", "SELECT"):
            try:
                # 构建基础查询
                query = self.db.query(User).options(
                    joinedload(User.organization)
                )
                
                # 添加过滤条件
                if organization_id:
                    query = query.filter(User.organization_id == organization_id)
                
                if role:
                    query = query.filter(User.role == role)
                
                # 添加排序
                query = query.order_by(asc(User.username))
                
                # 执行查询
                results = query.all()
                
                # 记录查询性能
                self._log_query_performance("user_queries", len(results))
                
                return results
                
            except SQLAlchemyError as e:
                logger.error(f"用户查询失败: {str(e)}")
                raise
    
    def optimize_organization_queries(self, industry_type: str = None) -> List[Organization]:
        """优化组织查询"""
        with self.query_performance_monitor("organization_queries", "SELECT"):
            try:
                # 构建基础查询
                query = self.db.query(Organization)
                
                # 添加过滤条件
                if industry_type:
                    query = query.filter(Organization.industry_type == industry_type)
                
                # 添加排序
                query = query.order_by(asc(Organization.name))
                
                # 执行查询
                results = query.all()
                
                # 记录查询性能
                self._log_query_performance("organization_queries", len(results))
                
                return results
                
            except SQLAlchemyError as e:
                logger.error(f"组织查询失败: {str(e)}")
                raise
    
    def create_database_indexes(self) -> Dict[str, bool]:
        """创建数据库索引"""
        indexes_created = {}
        
        try:
            # 合规分析表索引
            compliance_indexes = [
                "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_org_id ON compliance_analyses(organization_id)",
                "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_created_at ON compliance_analyses(created_at)",
                "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_status ON compliance_analyses(status)",
                "CREATE INDEX IF NOT EXISTS idx_compliance_analysis_org_created ON compliance_analyses(organization_id, created_at)"
            ]
            
            for index_sql in compliance_indexes:
                try:
                    self.db.execute(text(index_sql))
                    indexes_created[index_sql] = True
                    logger.info(f"索引创建成功: {index_sql}")
                except Exception as e:
                    indexes_created[index_sql] = False
                    logger.error(f"索引创建失败: {index_sql}, 错误: {str(e)}")
            
            # 敏感数据检测表索引
            sensitive_data_indexes = [
                "CREATE INDEX IF NOT EXISTS idx_sensitive_data_document_id ON sensitive_data_detections(document_id)",
                "CREATE INDEX IF NOT EXISTS idx_sensitive_data_sensitivity ON sensitive_data_detections(sensitivity_level)",
                "CREATE INDEX IF NOT EXISTS idx_sensitive_data_detected_at ON sensitive_data_detections(detected_at)",
                "CREATE INDEX IF NOT EXISTS idx_sensitive_data_analysis_id ON sensitive_data_detections(compliance_analysis_id)"
            ]
            
            for index_sql in sensitive_data_indexes:
                try:
                    self.db.execute(text(index_sql))
                    indexes_created[index_sql] = True
                    logger.info(f"索引创建成功: {index_sql}")
                except Exception as e:
                    indexes_created[index_sql] = False
                    logger.error(f"索引创建失败: {index_sql}, 错误: {str(e)}")
            
            # 合规规则表索引
            compliance_rules_indexes = [
                "CREATE INDEX IF NOT EXISTS idx_compliance_rules_type ON compliance_rules(rule_type)",
                "CREATE INDEX IF NOT EXISTS idx_compliance_rules_active ON compliance_rules(is_active)",
                "CREATE INDEX IF NOT EXISTS idx_compliance_rules_priority ON compliance_rules(priority)"
            ]
            
            for index_sql in compliance_rules_indexes:
                try:
                    self.db.execute(text(index_sql))
                    indexes_created[index_sql] = True
                    logger.info(f"索引创建成功: {index_sql}")
                except Exception as e:
                    indexes_created[index_sql] = False
                    logger.error(f"索引创建失败: {index_sql}, 错误: {str(e)}")
            
            # 用户表索引
            user_indexes = [
                "CREATE INDEX IF NOT EXISTS idx_users_org_id ON users(organization_id)",
                "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)",
                "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)",
                "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)"
            ]
            
            for index_sql in user_indexes:
                try:
                    self.db.execute(text(index_sql))
                    indexes_created[index_sql] = True
                    logger.info(f"索引创建成功: {index_sql}")
                except Exception as e:
                    indexes_created[index_sql] = False
                    logger.error(f"索引创建失败: {index_sql}, 错误: {str(e)}")
            
            # 组织表索引
            organization_indexes = [
                "CREATE INDEX IF NOT EXISTS idx_organizations_industry ON organizations(industry_type)",
                "CREATE INDEX IF NOT EXISTS idx_organizations_name ON organizations(name)",
                "CREATE INDEX IF NOT EXISTS idx_organizations_created_at ON organizations(created_at)"
            ]
            
            for index_sql in organization_indexes:
                try:
                    self.db.execute(text(index_sql))
                    indexes_created[index_sql] = True
                    logger.info(f"索引创建成功: {index_sql}")
                except Exception as e:
                    indexes_created[index_sql] = False
                    logger.error(f"索引创建失败: {index_sql}, 错误: {str(e)}")
            
            self.db.commit()
            
        except Exception as e:
            logger.error(f"数据库索引创建失败: {str(e)}")
            self.db.rollback()
            raise
        
        return indexes_created
    
    def analyze_query_performance(self) -> Dict[str, Any]:
        """分析查询性能"""
        if not self.performance_metrics:
            return {"message": "暂无性能数据"}
        
        # 计算性能统计
        total_queries = len(self.performance_metrics)
        avg_execution_time = sum(m.execution_time for m in self.performance_metrics) / total_queries
        max_execution_time = max(m.execution_time for m in self.performance_metrics)
        min_execution_time = min(m.execution_time for m in self.performance_metrics)
        
        # 识别慢查询
        slow_queries = [m for m in self.performance_metrics if m.execution_time > 1.0]
        
        # 按查询类型分组
        query_types = {}
        for metric in self.performance_metrics:
            if metric.query_type not in query_types:
                query_types[metric.query_type] = []
            query_types[metric.query_type].append(metric)
        
        # 生成优化建议
        optimization_suggestions = self._generate_optimization_suggestions()
        
        return {
            "total_queries": total_queries,
            "avg_execution_time": avg_execution_time,
            "max_execution_time": max_execution_time,
            "min_execution_time": min_execution_time,
            "slow_queries_count": len(slow_queries),
            "slow_queries": [
                {
                    "query_id": m.query_id,
                    "query_type": m.query_type,
                    "execution_time": m.execution_time,
                    "memory_usage": m.memory_usage,
                    "cpu_usage": m.cpu_usage
                }
                for m in slow_queries
            ],
            "query_types": {
                query_type: {
                    "count": len(metrics),
                    "avg_time": sum(m.execution_time for m in metrics) / len(metrics),
                    "max_time": max(m.execution_time for m in metrics)
                }
                for query_type, metrics in query_types.items()
            },
            "optimization_suggestions": optimization_suggestions
        }
    
    def _generate_optimization_suggestions(self) -> List[str]:
        """生成优化建议"""
        suggestions = []
        
        # 基于性能指标生成建议
        if self.performance_metrics:
            avg_time = sum(m.execution_time for m in self.performance_metrics) / len(self.performance_metrics)
            
            if avg_time > 0.5:
                suggestions.append("考虑添加数据库索引以提升查询性能")
            
            if avg_time > 1.0:
                suggestions.append("考虑使用查询缓存减少数据库负载")
            
            if avg_time > 2.0:
                suggestions.append("考虑优化查询逻辑或使用分页查询")
        
        # 添加通用优化建议
        suggestions.extend([
            "定期分析查询执行计划",
            "监控数据库连接池使用情况",
            "考虑使用读写分离架构",
            "定期清理历史数据"
        ])
        
        return suggestions
    
    def _log_query_performance(self, query_id: str, rows_count: int):
        """记录查询性能"""
        if self.performance_metrics:
            last_metric = self.performance_metrics[-1]
            last_metric.rows_affected = rows_count
            
            logger.info(f"查询性能: {query_id}, 执行时间: {last_metric.execution_time:.3f}秒, 影响行数: {rows_count}")
    
    def get_performance_report(self) -> Dict[str, Any]:
        """获取性能报告"""
        performance_analysis = self.analyze_query_performance()
        
        return {
            "report_type": "Database Performance Report",
            "generated_at": datetime.now(),
            "performance_analysis": performance_analysis,
            "optimization_recommendations": self._generate_optimization_suggestions(),
            "next_steps": [
                "实施推荐的数据库索引",
                "优化慢查询",
                "配置查询缓存",
                "监控性能指标"
            ]
        }
