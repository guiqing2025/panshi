#!/usr/bin/env python3
"""
嵌入服务监控脚本
用于监控Qwen3-Embedding-8B服务的健康状态和性能
"""

import asyncio
import aiohttp
import time
import json
import logging
from datetime import datetime
from typing import Dict, Any, List
import argparse

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/qwkj/drass/logs/embedding_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EmbeddingServiceMonitor:
    """嵌入服务监控器"""
    
    def __init__(self, base_url: str = "http://localhost:8010", api_key: str = "123456"):
        self.base_url = base_url
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "total_response_time": 0.0,
            "min_response_time": float('inf'),
            "max_response_time": 0.0,
            "last_check": None,
            "service_status": "unknown"
        }
    
    async def check_service_health(self) -> Dict[str, Any]:
        """检查服务健康状态"""
        try:
            async with aiohttp.ClientSession() as session:
                start_time = time.time()
                async with session.get(
                    f"{self.base_url}/v1/models",
                    headers=self.headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    response_time = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        models = data.get("data", [])
                        model_info = models[0] if models else {}
                        
                        return {
                            "status": "healthy",
                            "response_time": response_time,
                            "model_id": model_info.get("id", "unknown"),
                            "max_model_len": model_info.get("max_model_len", 0),
                            "created": model_info.get("created", 0)
                        }
                    else:
                        return {
                            "status": "unhealthy",
                            "response_time": response_time,
                            "error": f"HTTP {response.status}"
                        }
        except Exception as e:
            return {
                "status": "error",
                "response_time": 0.0,
                "error": str(e)
            }
    
    async def test_embedding_generation(self, texts: List[str]) -> Dict[str, Any]:
        """测试嵌入生成功能"""
        try:
            async with aiohttp.ClientSession() as session:
                start_time = time.time()
                payload = {
                    "input": texts,
                    "model": "Qwen3-Embedding-8B"
                }
                
                async with session.post(
                    f"{self.base_url}/v1/embeddings",
                    headers=self.headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    response_time = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        embeddings = data.get("data", [])
                        usage = data.get("usage", {})
                        
                        return {
                            "status": "success",
                            "response_time": response_time,
                            "embeddings_count": len(embeddings),
                            "embedding_dimension": len(embeddings[0]["embedding"]) if embeddings else 0,
                            "prompt_tokens": usage.get("prompt_tokens", 0),
                            "total_tokens": usage.get("total_tokens", 0)
                        }
                    else:
                        error_text = await response.text()
                        return {
                            "status": "error",
                            "response_time": response_time,
                            "error": f"HTTP {response.status}: {error_text}"
                        }
        except Exception as e:
            return {
                "status": "error",
                "response_time": 0.0,
                "error": str(e)
            }
    
    async def run_performance_test(self) -> Dict[str, Any]:
        """运行性能测试"""
        test_cases = [
            {
                "name": "单文本嵌入",
                "texts": ["这是一个测试文档"]
            },
            {
                "name": "批量嵌入（3个文档）",
                "texts": ["测试文档1", "测试文档2", "测试文档3"]
            },
            {
                "name": "批量嵌入（10个文档）",
                "texts": [f"测试文档{i}" for i in range(1, 11)]
            },
            {
                "name": "长文本嵌入",
                "texts": ["这是一个很长的测试文档，包含多个句子和段落，用于测试嵌入服务对长文本的处理能力。" * 10]
            }
        ]
        
        results = []
        for test_case in test_cases:
            logger.info(f"运行测试: {test_case['name']}")
            result = await self.test_embedding_generation(test_case["texts"])
            result["test_name"] = test_case["name"]
            result["input_count"] = len(test_case["texts"])
            results.append(result)
            
            # 更新统计信息
            self.stats["total_requests"] += 1
            if result["status"] == "success":
                self.stats["successful_requests"] += 1
            else:
                self.stats["failed_requests"] += 1
            
            response_time = result["response_time"]
            self.stats["total_response_time"] += response_time
            self.stats["min_response_time"] = min(self.stats["min_response_time"], response_time)
            self.stats["max_response_time"] = max(self.stats["max_response_time"], response_time)
            
            # 等待一秒避免过载
            await asyncio.sleep(1)
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        if self.stats["total_requests"] > 0:
            avg_response_time = self.stats["total_response_time"] / self.stats["total_requests"]
            success_rate = (self.stats["successful_requests"] / self.stats["total_requests"]) * 100
        else:
            avg_response_time = 0.0
            success_rate = 0.0
        
        return {
            "total_requests": self.stats["total_requests"],
            "successful_requests": self.stats["successful_requests"],
            "failed_requests": self.stats["failed_requests"],
            "success_rate": round(success_rate, 2),
            "average_response_time": round(avg_response_time, 3),
            "min_response_time": self.stats["min_response_time"] if self.stats["min_response_time"] != float('inf') else 0.0,
            "max_response_time": self.stats["max_response_time"],
            "last_check": self.stats["last_check"]
        }
    
    async def monitor_continuously(self, interval: int = 60):
        """持续监控服务"""
        logger.info(f"开始持续监控嵌入服务，检查间隔: {interval}秒")
        
        while True:
            try:
                # 检查服务健康状态
                health_result = await self.check_service_health()
                self.stats["last_check"] = datetime.now().isoformat()
                self.stats["service_status"] = health_result["status"]
                
                if health_result["status"] == "healthy":
                    logger.info(f"服务健康 - 响应时间: {health_result['response_time']:.3f}s")
                else:
                    logger.warning(f"服务异常 - {health_result.get('error', '未知错误')}")
                
                # 等待下次检查
                await asyncio.sleep(interval)
                
            except KeyboardInterrupt:
                logger.info("监控已停止")
                break
            except Exception as e:
                logger.error(f"监控过程中发生错误: {e}")
                await asyncio.sleep(interval)
    
    async def run_full_test(self):
        """运行完整测试"""
        logger.info("开始嵌入服务完整测试")
        
        # 1. 健康检查
        logger.info("1. 执行健康检查...")
        health_result = await self.check_service_health()
        logger.info(f"健康检查结果: {health_result}")
        
        if health_result["status"] != "healthy":
            logger.error("服务不健康，无法继续测试")
            return
        
        # 2. 性能测试
        logger.info("2. 执行性能测试...")
        performance_results = await self.run_performance_test()
        
        # 3. 输出结果
        logger.info("3. 测试结果:")
        for result in performance_results:
            status_icon = "✅" if result["status"] == "success" else "❌"
            logger.info(f"{status_icon} {result['test_name']}: {result['status']} "
                       f"(响应时间: {result['response_time']:.3f}s)")
        
        # 4. 统计信息
        stats = self.get_statistics()
        logger.info("4. 统计信息:")
        logger.info(f"   总请求数: {stats['total_requests']}")
        logger.info(f"   成功请求数: {stats['successful_requests']}")
        logger.info(f"   失败请求数: {stats['failed_requests']}")
        logger.info(f"   成功率: {stats['success_rate']}%")
        logger.info(f"   平均响应时间: {stats['average_response_time']}s")
        logger.info(f"   最小响应时间: {stats['min_response_time']}s")
        logger.info(f"   最大响应时间: {stats['max_response_time']}s")
        
        # 5. 保存结果到文件
        result_data = {
            "timestamp": datetime.now().isoformat(),
            "health_check": health_result,
            "performance_tests": performance_results,
            "statistics": stats
        }
        
        result_file = f"/home/qwkj/drass/logs/embedding_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"测试结果已保存到: {result_file}")

async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="嵌入服务监控脚本")
    parser.add_argument("--mode", choices=["test", "monitor"], default="test",
                       help="运行模式: test=运行测试, monitor=持续监控")
    parser.add_argument("--interval", type=int, default=60,
                       help="监控间隔（秒）")
    parser.add_argument("--url", default="http://localhost:8010",
                       help="嵌入服务URL")
    parser.add_argument("--api-key", default="123456",
                       help="API密钥")
    
    args = parser.parse_args()
    
    monitor = EmbeddingServiceMonitor(args.url, args.api_key)
    
    if args.mode == "test":
        await monitor.run_full_test()
    elif args.mode == "monitor":
        await monitor.monitor_continuously(args.interval)

if __name__ == "__main__":
    asyncio.run(main())
