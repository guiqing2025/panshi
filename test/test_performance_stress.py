"""
性能压力测试
测试DRASS系统在高负载下的性能表现
"""

import asyncio
import aiohttp
import time
import json
import statistics
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import random
import string

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PerformanceStressTest:
    """性能压力测试类"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api/v1"
        self.test_results = []
        self.session = None
        
        # 测试配置
        self.test_config = {
            "concurrent_users": [10, 50, 100, 200, 500],
            "test_duration": 60,  # 秒
            "ramp_up_time": 10,   # 秒
            "think_time": 1,      # 秒
            "timeout": 30
        }
        
        # 测试数据
        self.test_documents = [
            "这是一个包含个人信息的测试文档，姓名：张三，身份证号：110101199001011234，邮箱：zhangsan@example.com，电话：13800138000",
            "医疗记录：患者姓名：李四，病历号：M202401001，诊断：高血压，处方：阿司匹林100mg每日一次",
            "金融记录：客户姓名：王五，银行卡号：6222021234567890123，账户余额：100000.00，交易记录：转账5000.00",
            "企业合规文档：公司名称：ABC科技有限公司，员工信息：姓名、身份证、邮箱等个人信息，数据处理目的：员工管理"
        ]
    
    async def create_session(self):
        """创建HTTP会话"""
        connector = aiohttp.TCPConnector(limit=100, limit_per_host=30)
        timeout = aiohttp.ClientTimeout(total=self.test_config["timeout"])
        self.session = aiohttp.ClientSession(connector=connector, timeout=timeout)
    
    async def close_session(self):
        """关闭HTTP会话"""
        if self.session:
            await self.session.close()
    
    async def make_request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        """发送HTTP请求"""
        start_time = time.time()
        try:
            async with self.session.request(method, url, **kwargs) as response:
                duration = time.time() - start_time
                content = await response.text()
                
                return {
                    "status_code": response.status,
                    "duration": duration,
                    "content_length": len(content),
                    "success": 200 <= response.status < 300,
                    "error": None
                }
        except Exception as e:
            duration = time.time() - start_time
            return {
                "status_code": 0,
                "duration": duration,
                "content_length": 0,
                "success": False,
                "error": str(e)
            }
    
    async def test_api_health(self, user_id: int) -> Dict[str, Any]:
        """测试API健康检查"""
        url = f"{self.base_url}/health"
        result = await self.make_request("GET", url)
        result["test_name"] = "api_health"
        result["user_id"] = user_id
        return result
    
    async def test_compliance_analysis(self, user_id: int) -> Dict[str, Any]:
        """测试合规分析"""
        url = f"{self.api_base}/compliance/analyze"
        document = random.choice(self.test_documents)
        
        payload = {
            "document_content": document,
            "document_metadata": {
                "document_type": "policy",
                "sensitivity_level": "high",
                "created_at": datetime.now().isoformat()
            },
            "analysis_type": "general"
        }
        
        result = await self.make_request("POST", url, json=payload)
        result["test_name"] = "compliance_analysis"
        result["user_id"] = user_id
        return result
    
    async def test_sensitive_data_detection(self, user_id: int) -> Dict[str, Any]:
        """测试敏感数据检测"""
        url = f"{self.api_base}/compliance/detect-sensitive-data"
        document = random.choice(self.test_documents)
        
        payload = {
            "document_content": document,
            "document_metadata": {
                "document_type": "policy",
                "sensitivity_level": "high",
                "created_at": datetime.now().isoformat()
            }
        }
        
        result = await self.make_request("POST", url, json=payload)
        result["test_name"] = "sensitive_data_detection"
        result["user_id"] = user_id
        return result
    
    async def test_report_generation(self, user_id: int) -> Dict[str, Any]:
        """测试报告生成"""
        url = f"{self.api_base}/reports/generate"
        
        payload = {
            "analysis_id": f"test_analysis_{user_id}",
            "report_type": "compliance",
            "format": "pdf"
        }
        
        result = await self.make_request("POST", url, json=payload)
        result["test_name"] = "report_generation"
        result["user_id"] = user_id
        return result
    
    async def test_monitoring_status(self, user_id: int) -> Dict[str, Any]:
        """测试监控状态"""
        url = f"{self.api_base}/monitoring/status"
        
        result = await self.make_request("GET", url)
        result["test_name"] = "monitoring_status"
        result["user_id"] = user_id
        return result
    
    async def simulate_user_session(self, user_id: int, duration: int) -> List[Dict[str, Any]]:
        """模拟用户会话"""
        results = []
        start_time = time.time()
        
        while time.time() - start_time < duration:
            # 随机选择测试场景
            test_scenarios = [
                self.test_api_health,
                self.test_compliance_analysis,
                self.test_sensitive_data_detection,
                self.test_report_generation,
                self.test_monitoring_status
            ]
            
            scenario = random.choice(test_scenarios)
            result = await scenario(user_id)
            results.append(result)
            
            # 思考时间
            await asyncio.sleep(self.test_config["think_time"])
        
        return results
    
    async def run_load_test(self, concurrent_users: int, duration: int) -> Dict[str, Any]:
        """运行负载测试"""
        logger.info(f"开始负载测试: {concurrent_users} 并发用户, 持续 {duration} 秒")
        
        # 创建会话
        await self.create_session()
        
        try:
            # 创建任务
            tasks = []
            for user_id in range(concurrent_users):
                task = self.simulate_user_session(user_id, duration)
                tasks.append(task)
            
            # 等待所有任务完成
            start_time = time.time()
            results = await asyncio.gather(*tasks)
            end_time = time.time()
            
            # 合并所有结果
            all_results = []
            for user_results in results:
                all_results.extend(user_results)
            
            # 计算统计信息
            stats = self.calculate_statistics(all_results, end_time - start_time)
            stats["concurrent_users"] = concurrent_users
            stats["test_duration"] = duration
            
            return stats
            
        finally:
            await self.close_session()
    
    def calculate_statistics(self, results: List[Dict[str, Any]], total_duration: float) -> Dict[str, Any]:
        """计算统计信息"""
        if not results:
            return {}
        
        # 基础统计
        total_requests = len(results)
        successful_requests = sum(1 for r in results if r["success"])
        failed_requests = total_requests - successful_requests
        
        # 响应时间统计
        durations = [r["duration"] for r in results if r["success"]]
        if durations:
            avg_response_time = statistics.mean(durations)
            min_response_time = min(durations)
            max_response_time = max(durations)
            p95_response_time = self.percentile(durations, 95)
            p99_response_time = self.percentile(durations, 99)
        else:
            avg_response_time = min_response_time = max_response_time = 0
            p95_response_time = p99_response_time = 0
        
        # 吞吐量统计
        requests_per_second = total_requests / total_duration if total_duration > 0 else 0
        successful_requests_per_second = successful_requests / total_duration if total_duration > 0 else 0
        
        # 错误率
        error_rate = (failed_requests / total_requests * 100) if total_requests > 0 else 0
        
        # 按测试类型分组统计
        test_type_stats = {}
        for result in results:
            test_name = result.get("test_name", "unknown")
            if test_name not in test_type_stats:
                test_type_stats[test_name] = {
                    "total": 0,
                    "successful": 0,
                    "failed": 0,
                    "avg_duration": 0
                }
            
            test_type_stats[test_name]["total"] += 1
            if result["success"]:
                test_type_stats[test_name]["successful"] += 1
            else:
                test_type_stats[test_name]["failed"] += 1
        
        # 计算各测试类型的平均响应时间
        for test_name in test_type_stats:
            test_results = [r for r in results if r.get("test_name") == test_name and r["success"]]
            if test_results:
                test_type_stats[test_name]["avg_duration"] = statistics.mean([r["duration"] for r in test_results])
        
        return {
            "total_requests": total_requests,
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "success_rate": (successful_requests / total_requests * 100) if total_requests > 0 else 0,
            "error_rate": error_rate,
            "avg_response_time": avg_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "p95_response_time": p95_response_time,
            "p99_response_time": p99_response_time,
            "requests_per_second": requests_per_second,
            "successful_requests_per_second": successful_requests_per_second,
            "test_duration": total_duration,
            "test_type_stats": test_type_stats
        }
    
    def percentile(self, data: List[float], percentile: int) -> float:
        """计算百分位数"""
        if not data:
            return 0
        
        sorted_data = sorted(data)
        index = int((percentile / 100) * len(sorted_data))
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    async def run_stress_test(self):
        """运行压力测试"""
        logger.info("开始性能压力测试...")
        logger.info("=" * 60)
        
        all_results = []
        
        for concurrent_users in self.test_config["concurrent_users"]:
            logger.info(f"测试并发用户数: {concurrent_users}")
            
            # 预热
            logger.info("预热阶段...")
            await self.run_load_test(concurrent_users // 2, 10)
            await asyncio.sleep(5)
            
            # 正式测试
            logger.info("正式测试阶段...")
            result = await self.run_load_test(concurrent_users, self.test_config["test_duration"])
            all_results.append(result)
            
            # 输出结果
            self.print_test_result(result)
            
            # 冷却
            logger.info("冷却阶段...")
            await asyncio.sleep(10)
        
        # 生成综合报告
        self.generate_comprehensive_report(all_results)
    
    def print_test_result(self, result: Dict[str, Any]):
        """打印测试结果"""
        logger.info("=" * 40)
        logger.info(f"并发用户数: {result['concurrent_users']}")
        logger.info(f"总请求数: {result['total_requests']}")
        logger.info(f"成功请求数: {result['successful_requests']}")
        logger.info(f"失败请求数: {result['failed_requests']}")
        logger.info(f"成功率: {result['success_rate']:.2f}%")
        logger.info(f"错误率: {result['error_rate']:.2f}%")
        logger.info(f"平均响应时间: {result['avg_response_time']:.3f}秒")
        logger.info(f"最小响应时间: {result['min_response_time']:.3f}秒")
        logger.info(f"最大响应时间: {result['max_response_time']:.3f}秒")
        logger.info(f"95%响应时间: {result['p95_response_time']:.3f}秒")
        logger.info(f"99%响应时间: {result['p99_response_time']:.3f}秒")
        logger.info(f"每秒请求数: {result['requests_per_second']:.2f}")
        logger.info(f"每秒成功请求数: {result['successful_requests_per_second']:.2f}")
        logger.info("=" * 40)
    
    def generate_comprehensive_report(self, all_results: List[Dict[str, Any]]):
        """生成综合报告"""
        logger.info("生成综合性能报告...")
        
        report = {
            "test_summary": {
                "test_time": datetime.now().isoformat(),
                "total_test_scenarios": len(all_results),
                "max_concurrent_users": max(r["concurrent_users"] for r in all_results),
                "overall_success_rate": statistics.mean([r["success_rate"] for r in all_results]),
                "overall_avg_response_time": statistics.mean([r["avg_response_time"] for r in all_results]),
                "overall_requests_per_second": statistics.mean([r["requests_per_second"] for r in all_results])
            },
            "detailed_results": all_results,
            "performance_analysis": self.analyze_performance(all_results),
            "recommendations": self.generate_recommendations(all_results)
        }
        
        # 保存报告
        with open("performance_stress_report.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        logger.info("性能报告已保存到 performance_stress_report.json")
        
        # 打印综合结果
        self.print_comprehensive_summary(report)
    
    def analyze_performance(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析性能表现"""
        analysis = {
            "scalability": "good" if all(r["success_rate"] > 90 for r in results) else "needs_improvement",
            "response_time_trend": "stable" if self.is_response_time_stable(results) else "degrading",
            "throughput_trend": "increasing" if self.is_throughput_increasing(results) else "stable",
            "bottlenecks": self.identify_bottlenecks(results),
            "performance_grade": self.calculate_performance_grade(results)
        }
        
        return analysis
    
    def is_response_time_stable(self, results: List[Dict[str, Any]]) -> bool:
        """检查响应时间是否稳定"""
        response_times = [r["avg_response_time"] for r in results]
        if len(response_times) < 2:
            return True
        
        # 检查响应时间增长是否超过50%
        max_increase = max(response_times) / min(response_times)
        return max_increase < 1.5
    
    def is_throughput_increasing(self, results: List[Dict[str, Any]]) -> bool:
        """检查吞吐量是否递增"""
        throughputs = [r["requests_per_second"] for r in results]
        if len(throughputs) < 2:
            return True
        
        # 检查吞吐量是否随并发用户数增加
        return throughputs[-1] > throughputs[0]
    
    def identify_bottlenecks(self, results: List[Dict[str, Any]]) -> List[str]:
        """识别性能瓶颈"""
        bottlenecks = []
        
        for result in results:
            if result["error_rate"] > 5:
                bottlenecks.append("高错误率")
            if result["avg_response_time"] > 2:
                bottlenecks.append("响应时间过长")
            if result["p95_response_time"] > 5:
                bottlenecks.append("95%响应时间过长")
        
        return list(set(bottlenecks))
    
    def calculate_performance_grade(self, results: List[Dict[str, Any]]) -> str:
        """计算性能等级"""
        avg_success_rate = statistics.mean([r["success_rate"] for r in results])
        avg_response_time = statistics.mean([r["avg_response_time"] for r in results])
        
        if avg_success_rate >= 99 and avg_response_time <= 1:
            return "A+"
        elif avg_success_rate >= 95 and avg_response_time <= 2:
            return "A"
        elif avg_success_rate >= 90 and avg_response_time <= 3:
            return "B"
        elif avg_success_rate >= 80 and avg_response_time <= 5:
            return "C"
        else:
            return "D"
    
    def generate_recommendations(self, results: List[Dict[str, Any]]) -> List[str]:
        """生成优化建议"""
        recommendations = []
        
        # 基于错误率的建议
        max_error_rate = max(r["error_rate"] for r in results)
        if max_error_rate > 5:
            recommendations.append("优化错误处理机制，减少系统错误")
        
        # 基于响应时间的建议
        max_avg_response_time = max(r["avg_response_time"] for r in results)
        if max_avg_response_time > 2:
            recommendations.append("优化数据库查询和缓存策略")
        
        # 基于吞吐量的建议
        max_throughput = max(r["requests_per_second"] for r in results)
        if max_throughput < 100:
            recommendations.append("考虑增加服务器资源或优化代码性能")
        
        # 通用建议
        recommendations.extend([
            "实施负载均衡",
            "优化数据库索引",
            "增加缓存层",
            "监控系统资源使用情况",
            "定期进行性能测试"
        ])
        
        return recommendations
    
    def print_comprehensive_summary(self, report: Dict[str, Any]):
        """打印综合摘要"""
        summary = report["test_summary"]
        analysis = report["performance_analysis"]
        
        logger.info("=" * 60)
        logger.info("性能压力测试综合报告")
        logger.info("=" * 60)
        logger.info(f"测试时间: {summary['test_time']}")
        logger.info(f"测试场景数: {summary['total_test_scenarios']}")
        logger.info(f"最大并发用户数: {summary['max_concurrent_users']}")
        logger.info(f"整体成功率: {summary['overall_success_rate']:.2f}%")
        logger.info(f"整体平均响应时间: {summary['overall_avg_response_time']:.3f}秒")
        logger.info(f"整体吞吐量: {summary['overall_requests_per_second']:.2f} 请求/秒")
        logger.info(f"可扩展性: {analysis['scalability']}")
        logger.info(f"响应时间趋势: {analysis['response_time_trend']}")
        logger.info(f"吞吐量趋势: {analysis['throughput_trend']}")
        logger.info(f"性能等级: {analysis['performance_grade']}")
        
        if analysis['bottlenecks']:
            logger.info(f"性能瓶颈: {', '.join(analysis['bottlenecks'])}")
        
        logger.info("优化建议:")
        for i, recommendation in enumerate(report['recommendations'], 1):
            logger.info(f"  {i}. {recommendation}")
        
        logger.info("=" * 60)

async def main():
    """主函数"""
    tester = PerformanceStressTest()
    await tester.run_stress_test()

if __name__ == "__main__":
    asyncio.run(main())
