#!/usr/bin/env python3
"""
RAG第四阶段集成测试脚本
测试端到端RAG流程和性能优化功能
"""

import asyncio
import aiohttp
import json
import time
import logging
from typing import Dict, Any, List

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API基础URL
BASE_URL = "http://localhost:8888"


class RAGStage4Tester:
    """RAG第四阶段测试器"""
    
    def __init__(self):
        self.session = None
        self.test_results = []
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def test_health_check(self) -> Dict[str, Any]:
        """测试健康检查"""
        logger.info("测试RAG第四阶段健康检查...")
        
        try:
            async with self.session.get(f"{BASE_URL}/api/v1/rag-stage4/health") as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"健康检查通过: {data}")
                    return {"success": True, "data": data}
                else:
                    logger.error(f"健康检查失败: {response.status}")
                    return {"success": False, "error": f"HTTP {response.status}"}
        except Exception as e:
            logger.error(f"健康检查异常: {e}")
            return {"success": False, "error": str(e)}
    
    async def test_initialization(self) -> Dict[str, Any]:
        """测试服务初始化"""
        logger.info("测试RAG第四阶段服务初始化...")
        
        try:
            async with self.session.post(f"{BASE_URL}/api/v1/rag-stage4/initialize") as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"初始化成功: {data}")
                    return {"success": True, "data": data}
                else:
                    logger.error(f"初始化失败: {response.status}")
                    return {"success": False, "error": f"HTTP {response.status}"}
        except Exception as e:
            logger.error(f"初始化异常: {e}")
            return {"success": False, "error": str(e)}
    
    async def test_query_processing(self, query: str) -> Dict[str, Any]:
        """测试查询处理"""
        logger.info(f"测试查询处理: {query}")
        
        try:
            payload = {
                "query": query,
                "user_id": "test_user",
                "session_id": "test_session",
                "stream": False
            }
            
            start_time = time.time()
            async with self.session.post(
                f"{BASE_URL}/api/v1/rag-stage4/query",
                json=payload
            ) as response:
                processing_time = time.time() - start_time
                
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"查询处理成功: 响应时间 {processing_time:.2f}秒")
                    return {
                        "success": True,
                        "data": data,
                        "processing_time": processing_time
                    }
                else:
                    logger.error(f"查询处理失败: {response.status}")
                    return {"success": False, "error": f"HTTP {response.status}"}
        except Exception as e:
            logger.error(f"查询处理异常: {e}")
            return {"success": False, "error": str(e)}
    
    async def test_performance_optimization(self) -> Dict[str, Any]:
        """测试性能优化功能"""
        logger.info("测试性能优化功能...")
        
        try:
            # 测试性能报告
            async with self.session.get(f"{BASE_URL}/api/v1/rag-stage4-performance/performance-report") as response:
                if response.status == 200:
                    performance_data = await response.json()
                    logger.info(f"性能报告获取成功")
                else:
                    logger.error(f"性能报告获取失败: {response.status}")
                    return {"success": False, "error": f"性能报告HTTP {response.status}"}
            
            # 测试优化建议
            async with self.session.get(f"{BASE_URL}/api/v1/rag-stage4-performance/optimization-recommendations") as response:
                if response.status == 200:
                    recommendations_data = await response.json()
                    logger.info(f"优化建议获取成功")
                else:
                    logger.error(f"优化建议获取失败: {response.status}")
                    return {"success": False, "error": f"优化建议HTTP {response.status}"}
            
            return {
                "success": True,
                "performance_data": performance_data,
                "recommendations_data": recommendations_data
            }
            
        except Exception as e:
            logger.error(f"性能优化测试异常: {e}")
            return {"success": False, "error": str(e)}
    
    async def test_optimized_query(self, query: str) -> Dict[str, Any]:
        """测试性能优化的查询"""
        logger.info(f"测试性能优化查询: {query}")
        
        try:
            payload = {
                "query": query,
                "user_id": "test_user",
                "session_id": "test_session",
                "stream": False,
                "use_cache": True
            }
            
            start_time = time.time()
            async with self.session.post(
                f"{BASE_URL}/api/v1/rag-stage4-performance/query",
                json=payload
            ) as response:
                processing_time = time.time() - start_time
                
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"性能优化查询成功: 响应时间 {processing_time:.2f}秒")
                    return {
                        "success": True,
                        "data": data,
                        "processing_time": processing_time
                    }
                else:
                    logger.error(f"性能优化查询失败: {response.status}")
                    return {"success": False, "error": f"HTTP {response.status}"}
        except Exception as e:
            logger.error(f"性能优化查询异常: {e}")
            return {"success": False, "error": str(e)}
    
    async def test_configuration(self) -> Dict[str, Any]:
        """测试配置功能"""
        logger.info("测试配置功能...")
        
        try:
            # 获取当前配置
            async with self.session.get(f"{BASE_URL}/api/v1/rag-stage4/config") as response:
                if response.status == 200:
                    config_data = await response.json()
                    logger.info(f"配置获取成功")
                else:
                    logger.error(f"配置获取失败: {response.status}")
                    return {"success": False, "error": f"配置获取HTTP {response.status}"}
            
            # 更新配置
            update_payload = {
                "initial_k": 15,
                "rerank_k": 8,
                "max_tokens": 1500
            }
            
            async with self.session.post(
                f"{BASE_URL}/api/v1/rag-stage4/config",
                json=update_payload
            ) as response:
                if response.status == 200:
                    update_data = await response.json()
                    logger.info(f"配置更新成功")
                else:
                    logger.error(f"配置更新失败: {response.status}")
                    return {"success": False, "error": f"配置更新HTTP {response.status}"}
            
            return {
                "success": True,
                "original_config": config_data,
                "update_result": update_data
            }
            
        except Exception as e:
            logger.error(f"配置测试异常: {e}")
            return {"success": False, "error": str(e)}
    
    async def run_comprehensive_test(self) -> Dict[str, Any]:
        """运行综合测试"""
        logger.info("开始RAG第四阶段综合测试...")
        
        test_queries = [
            "什么是数据合规管理？",
            "GDPR的主要要求是什么？",
            "如何进行数据风险评估？",
            "数据保护的最佳实践有哪些？"
        ]
        
        results = {
            "health_check": await self.test_health_check(),
            "initialization": await self.test_initialization(),
            "configuration": await self.test_configuration(),
            "performance_optimization": await self.test_performance_optimization(),
            "query_tests": [],
            "optimized_query_tests": []
        }
        
        # 测试普通查询
        for query in test_queries:
            result = await self.test_query_processing(query)
            results["query_tests"].append({
                "query": query,
                "result": result
            })
            await asyncio.sleep(1)  # 避免请求过快
        
        # 测试性能优化查询
        for query in test_queries:
            result = await self.test_optimized_query(query)
            results["optimized_query_tests"].append({
                "query": query,
                "result": result
            })
            await asyncio.sleep(1)  # 避免请求过快
        
        # 计算统计信息
        successful_queries = sum(1 for test in results["query_tests"] if test["result"]["success"])
        successful_optimized_queries = sum(1 for test in results["optimized_query_tests"] if test["result"]["success"])
        
        results["summary"] = {
            "total_tests": len(test_queries) * 2 + 4,  # 查询测试 + 其他测试
            "successful_queries": successful_queries,
            "successful_optimized_queries": successful_optimized_queries,
            "query_success_rate": successful_queries / len(test_queries) if test_queries else 0,
            "optimized_query_success_rate": successful_optimized_queries / len(test_queries) if test_queries else 0
        }
        
        return results


async def main():
    """主函数"""
    logger.info("RAG第四阶段集成测试开始")
    
    async with RAGStage4Tester() as tester:
        try:
            # 运行综合测试
            results = await tester.run_comprehensive_test()
            
            # 输出测试结果
            logger.info("=" * 60)
            logger.info("RAG第四阶段测试结果")
            logger.info("=" * 60)
            
            # 健康检查结果
            logger.info(f"健康检查: {'✅ 通过' if results['health_check']['success'] else '❌ 失败'}")
            
            # 初始化结果
            logger.info(f"服务初始化: {'✅ 通过' if results['initialization']['success'] else '❌ 失败'}")
            
            # 配置测试结果
            logger.info(f"配置功能: {'✅ 通过' if results['configuration']['success'] else '❌ 失败'}")
            
            # 性能优化结果
            logger.info(f"性能优化: {'✅ 通过' if results['performance_optimization']['success'] else '❌ 失败'}")
            
            # 查询测试结果
            logger.info(f"普通查询成功率: {results['summary']['query_success_rate']:.1%}")
            logger.info(f"优化查询成功率: {results['summary']['optimized_query_success_rate']:.1%}")
            
            # 详细结果
            logger.info("\n详细测试结果:")
            for i, test in enumerate(results["query_tests"], 1):
                status = "✅" if test["result"]["success"] else "❌"
                processing_time = test["result"].get("processing_time", 0)
                logger.info(f"  查询{i}: {status} {test['query'][:30]}... (响应时间: {processing_time:.2f}秒)")
            
            for i, test in enumerate(results["optimized_query_tests"], 1):
                status = "✅" if test["result"]["success"] else "❌"
                processing_time = test["result"].get("processing_time", 0)
                logger.info(f"  优化查询{i}: {status} {test['query'][:30]}... (响应时间: {processing_time:.2f}秒)")
            
            # 保存测试结果
            with open("rag_stage4_test_results.json", "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            logger.info(f"\n测试结果已保存到: rag_stage4_test_results.json")
            
            # 总体评估
            total_success_rate = (results['summary']['successful_queries'] + results['summary']['successful_optimized_queries']) / (len(results['query_tests']) + len(results['optimized_query_tests'])) if (results['query_tests'] and results['optimized_query_tests']) else 0
            
            if total_success_rate >= 0.8:
                logger.info("🎉 RAG第四阶段测试总体评估: 优秀")
            elif total_success_rate >= 0.6:
                logger.info("👍 RAG第四阶段测试总体评估: 良好")
            else:
                logger.info("⚠️ RAG第四阶段测试总体评估: 需要改进")
            
        except Exception as e:
            logger.error(f"测试过程中发生错误: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(main())
