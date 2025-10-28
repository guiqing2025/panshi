"""
缓存管理器
提供多级缓存机制和缓存优化功能
"""

import json
import pickle
import hashlib
import logging
import time
from typing import Dict, List, Any, Optional, Union, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import threading
from functools import wraps

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None

logger = logging.getLogger(__name__)

class CacheLevel(Enum):
    """缓存级别"""
    MEMORY = "memory"
    REDIS = "redis"
    DATABASE = "database"

class CacheStrategy(Enum):
    """缓存策略"""
    LRU = "lru"  # 最近最少使用
    LFU = "lfu"  # 最少使用频率
    TTL = "ttl"  # 生存时间
    WRITE_THROUGH = "write_through"  # 写穿透
    WRITE_BACK = "write_back"  # 写回

@dataclass
class CacheConfig:
    """缓存配置"""
    max_size: int = 1000
    ttl: int = 3600  # 秒
    strategy: CacheStrategy = CacheStrategy.LRU
    enable_compression: bool = True
    enable_serialization: bool = True

@dataclass
class CacheMetrics:
    """缓存指标"""
    hits: int = 0
    misses: int = 0
    evictions: int = 0
    size: int = 0
    memory_usage: float = 0.0
    hit_rate: float = 0.0

class MemoryCache:
    """内存缓存实现"""
    
    def __init__(self, config: CacheConfig):
        self.config = config
        self.cache = {}
        self.access_times = {}
        self.access_counts = {}
        self.lock = threading.RLock()
        self.metrics = CacheMetrics()
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        with self.lock:
            if key in self.cache:
                # 更新访问时间和计数
                self.access_times[key] = time.time()
                self.access_counts[key] = self.access_counts.get(key, 0) + 1
                self.metrics.hits += 1
                return self.cache[key]
            else:
                self.metrics.misses += 1
                return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """设置缓存值"""
        with self.lock:
            # 检查缓存大小限制
            if len(self.cache) >= self.config.max_size:
                self._evict_entries()
            
            # 设置值
            self.cache[key] = value
            self.access_times[key] = time.time()
            self.access_counts[key] = 1
            
            # 设置TTL
            if ttl is None:
                ttl = self.config.ttl
            
            # 这里简化处理，实际应该使用定时器
            self.metrics.size = len(self.cache)
            return True
    
    def delete(self, key: str) -> bool:
        """删除缓存值"""
        with self.lock:
            if key in self.cache:
                del self.cache[key]
                if key in self.access_times:
                    del self.access_times[key]
                if key in self.access_counts:
                    del self.access_counts[key]
                self.metrics.size = len(self.cache)
                return True
            return False
    
    def clear(self) -> None:
        """清空缓存"""
        with self.lock:
            self.cache.clear()
            self.access_times.clear()
            self.access_counts.clear()
            self.metrics.size = 0
    
    def _evict_entries(self) -> None:
        """驱逐缓存条目"""
        if self.config.strategy == CacheStrategy.LRU:
            # 最近最少使用
            oldest_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
            self.delete(oldest_key)
        elif self.config.strategy == CacheStrategy.LFU:
            # 最少使用频率
            least_used_key = min(self.access_counts.keys(), key=lambda k: self.access_counts[k])
            self.delete(least_used_key)
        
        self.metrics.evictions += 1
    
    def get_metrics(self) -> CacheMetrics:
        """获取缓存指标"""
        with self.lock:
            total_requests = self.metrics.hits + self.metrics.misses
            self.metrics.hit_rate = self.metrics.hits / total_requests if total_requests > 0 else 0.0
            return self.metrics

class RedisCache:
    """Redis缓存实现"""
    
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0, password: str = None):
        if not REDIS_AVAILABLE:
            raise ImportError("Redis not available. Please install redis package.")
        
        self.redis_client = redis.Redis(
            host=host,
            port=port,
            db=db,
            password=password,
            decode_responses=False
        )
        self.metrics = CacheMetrics()
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        try:
            value = self.redis_client.get(key)
            if value is not None:
                self.metrics.hits += 1
                return pickle.loads(value)
            else:
                self.metrics.misses += 1
                return None
        except Exception as e:
            logger.error(f"Redis get error: {str(e)}")
            self.metrics.misses += 1
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """设置缓存值"""
        try:
            serialized_value = pickle.dumps(value)
            if ttl:
                return self.redis_client.setex(key, ttl, serialized_value)
            else:
                return self.redis_client.set(key, serialized_value)
        except Exception as e:
            logger.error(f"Redis set error: {str(e)}")
            return False
    
    def delete(self, key: str) -> bool:
        """删除缓存值"""
        try:
            return bool(self.redis_client.delete(key))
        except Exception as e:
            logger.error(f"Redis delete error: {str(e)}")
            return False
    
    def clear(self) -> None:
        """清空缓存"""
        try:
            self.redis_client.flushdb()
        except Exception as e:
            logger.error(f"Redis clear error: {str(e)}")
    
    def get_metrics(self) -> CacheMetrics:
        """获取缓存指标"""
        try:
            info = self.redis_client.info()
            self.metrics.size = info.get('db0', {}).get('keys', 0)
        except Exception as e:
            logger.error(f"Redis metrics error: {str(e)}")
        
        total_requests = self.metrics.hits + self.metrics.misses
        self.metrics.hit_rate = self.metrics.hits / total_requests if total_requests > 0 else 0.0
        return self.metrics

class CacheManager:
    """缓存管理器"""
    
    def __init__(self, redis_config: Dict[str, Any] = None):
        self.memory_cache = MemoryCache(CacheConfig())
        self.redis_cache = None
        self.redis_available = False
        
        # 初始化Redis缓存
        if REDIS_AVAILABLE and redis_config:
            try:
                self.redis_cache = RedisCache(**redis_config)
                self.redis_available = True
                logger.info("Redis缓存初始化成功")
            except Exception as e:
                logger.warning(f"Redis缓存初始化失败: {str(e)}")
                self.redis_available = False
        
        self.cache_hierarchy = [CacheLevel.MEMORY]
        if self.redis_available:
            self.cache_hierarchy.append(CacheLevel.REDIS)
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取缓存值"""
        # 按缓存层级查找
        for level in self.cache_hierarchy:
            if level == CacheLevel.MEMORY:
                value = self.memory_cache.get(key)
                if value is not None:
                    return value
            elif level == CacheLevel.REDIS and self.redis_available:
                value = self.redis_cache.get(key)
                if value is not None:
                    # 将Redis中的值同步到内存缓存
                    self.memory_cache.set(key, value)
                    return value
        
        return default
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """设置缓存值"""
        success = True
        
        # 设置到所有可用的缓存层级
        if CacheLevel.MEMORY in self.cache_hierarchy:
            success &= self.memory_cache.set(key, value, ttl)
        
        if CacheLevel.REDIS in self.cache_hierarchy and self.redis_available:
            success &= self.redis_cache.set(key, value, ttl)
        
        return success
    
    def delete(self, key: str) -> bool:
        """删除缓存值"""
        success = True
        
        # 从所有缓存层级删除
        if CacheLevel.MEMORY in self.cache_hierarchy:
            success &= self.memory_cache.delete(key)
        
        if CacheLevel.REDIS in self.cache_hierarchy and self.redis_available:
            success &= self.redis_cache.delete(key)
        
        return success
    
    def clear(self) -> None:
        """清空所有缓存"""
        if CacheLevel.MEMORY in self.cache_hierarchy:
            self.memory_cache.clear()
        
        if CacheLevel.REDIS in self.cache_hierarchy and self.redis_available:
            self.redis_cache.clear()
    
    def get_or_set(self, key: str, factory: Callable, ttl: Optional[int] = None) -> Any:
        """获取缓存值，如果不存在则调用工厂函数生成"""
        value = self.get(key)
        if value is None:
            value = factory()
            self.set(key, value, ttl)
        return value
    
    def invalidate_pattern(self, pattern: str) -> int:
        """根据模式删除缓存"""
        deleted_count = 0
        
        if CacheLevel.REDIS in self.cache_hierarchy and self.redis_available:
            try:
                keys = self.redis_cache.redis_client.keys(pattern)
                if keys:
                    deleted_count = self.redis_cache.redis_client.delete(*keys)
            except Exception as e:
                logger.error(f"Redis pattern delete error: {str(e)}")
        
        return deleted_count
    
    def get_metrics(self) -> Dict[str, Any]:
        """获取缓存指标"""
        metrics = {
            "memory_cache": self.memory_cache.get_metrics().__dict__,
            "redis_available": self.redis_available
        }
        
        if self.redis_available:
            metrics["redis_cache"] = self.redis_cache.get_metrics().__dict__
        
        return metrics
    
    def generate_cache_key(self, prefix: str, *args, **kwargs) -> str:
        """生成缓存键"""
        # 将参数序列化为字符串
        key_parts = [prefix]
        
        # 添加位置参数
        for arg in args:
            if isinstance(arg, (dict, list)):
                key_parts.append(json.dumps(arg, sort_keys=True))
            else:
                key_parts.append(str(arg))
        
        # 添加关键字参数
        if kwargs:
            sorted_kwargs = sorted(kwargs.items())
            for k, v in sorted_kwargs:
                if isinstance(v, (dict, list)):
                    key_parts.append(f"{k}:{json.dumps(v, sort_keys=True)}")
                else:
                    key_parts.append(f"{k}:{v}")
        
        # 生成哈希键
        key_string = ":".join(key_parts)
        return hashlib.md5(key_string.encode()).hexdigest()

def cache_result(ttl: int = 3600, key_prefix: str = "cache"):
    """缓存装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_manager = CacheManager()
            cache_key = cache_manager.generate_cache_key(
                key_prefix,
                func.__name__,
                *args,
                **kwargs
            )
            
            # 尝试从缓存获取
            result = cache_manager.get(cache_key)
            if result is not None:
                return result
            
            # 执行函数并缓存结果
            result = func(*args, **kwargs)
            cache_manager.set(cache_key, result, ttl)
            
            return result
        return wrapper
    return decorator

class ComplianceCacheManager:
    """合规分析缓存管理器"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache_manager = cache_manager
        self.cache_prefixes = {
            "compliance_analysis": "comp_analysis",
            "sensitive_data": "sensitive_data",
            "compliance_rules": "comp_rules",
            "user_data": "user_data",
            "organization_data": "org_data"
        }
    
    def cache_compliance_analysis(self, analysis_id: str, analysis_data: Dict[str, Any], ttl: int = 3600) -> bool:
        """缓存合规分析结果"""
        key = f"{self.cache_prefixes['compliance_analysis']}:{analysis_id}"
        return self.cache_manager.set(key, analysis_data, ttl)
    
    def get_compliance_analysis(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        """获取合规分析结果"""
        key = f"{self.cache_prefixes['compliance_analysis']}:{analysis_id}"
        return self.cache_manager.get(key)
    
    def cache_sensitive_data_detection(self, document_id: str, detection_data: List[Dict[str, Any]], ttl: int = 1800) -> bool:
        """缓存敏感数据检测结果"""
        key = f"{self.cache_prefixes['sensitive_data']}:{document_id}"
        return self.cache_manager.set(key, detection_data, ttl)
    
    def get_sensitive_data_detection(self, document_id: str) -> Optional[List[Dict[str, Any]]]:
        """获取敏感数据检测结果"""
        key = f"{self.cache_prefixes['sensitive_data']}:{document_id}"
        return self.cache_manager.get(key)
    
    def cache_compliance_rules(self, rule_type: str, rules_data: List[Dict[str, Any]], ttl: int = 7200) -> bool:
        """缓存合规规则"""
        key = f"{self.cache_prefixes['compliance_rules']}:{rule_type}"
        return self.cache_manager.set(key, rules_data, ttl)
    
    def get_compliance_rules(self, rule_type: str) -> Optional[List[Dict[str, Any]]]:
        """获取合规规则"""
        key = f"{self.cache_prefixes['compliance_rules']}:{rule_type}"
        return self.cache_manager.get(key)
    
    def cache_user_data(self, user_id: str, user_data: Dict[str, Any], ttl: int = 1800) -> bool:
        """缓存用户数据"""
        key = f"{self.cache_prefixes['user_data']}:{user_id}"
        return self.cache_manager.set(key, user_data, ttl)
    
    def get_user_data(self, user_id: str) -> Optional[Dict[str, Any]]:
        """获取用户数据"""
        key = f"{self.cache_prefixes['user_data']}:{user_id}"
        return self.cache_manager.get(key)
    
    def cache_organization_data(self, org_id: str, org_data: Dict[str, Any], ttl: int = 3600) -> bool:
        """缓存组织数据"""
        key = f"{self.cache_prefixes['organization_data']}:{org_id}"
        return self.cache_manager.set(key, org_data, ttl)
    
    def get_organization_data(self, org_id: str) -> Optional[Dict[str, Any]]:
        """获取组织数据"""
        key = f"{self.cache_prefixes['organization_data']}:{org_id}"
        return self.cache_manager.get(key)
    
    def invalidate_compliance_cache(self, analysis_id: str = None, document_id: str = None) -> int:
        """使合规缓存失效"""
        deleted_count = 0
        
        if analysis_id:
            pattern = f"{self.cache_prefixes['compliance_analysis']}:{analysis_id}*"
            deleted_count += self.cache_manager.invalidate_pattern(pattern)
        
        if document_id:
            pattern = f"{self.cache_prefixes['sensitive_data']}:{document_id}*"
            deleted_count += self.cache_manager.invalidate_pattern(pattern)
        
        return deleted_count
    
    def get_cache_performance_report(self) -> Dict[str, Any]:
        """获取缓存性能报告"""
        metrics = self.cache_manager.get_metrics()
        
        return {
            "report_type": "Cache Performance Report",
            "generated_at": datetime.now(),
            "cache_metrics": metrics,
            "recommendations": [
                "监控缓存命中率，目标应大于80%",
                "定期清理过期缓存",
                "根据访问模式调整TTL设置",
                "考虑使用缓存预热策略"
            ],
            "optimization_suggestions": [
                "增加内存缓存大小",
                "优化缓存键命名策略",
                "实施缓存分层策略",
                "监控缓存性能指标"
            ]
        }
