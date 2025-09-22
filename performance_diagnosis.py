#!/usr/bin/env python3
"""
后端服务性能诊断脚本
"""
import requests
import time
import psutil
import subprocess
import json
from datetime import datetime

def check_system_resources():
    """检查系统资源使用情况"""
    print("=== 系统资源检查 ===")
    
    # CPU使用率
    cpu_percent = psutil.cpu_percent(interval=1)
    print(f"CPU使用率: {cpu_percent}%")
    
    # 内存使用情况
    memory = psutil.virtual_memory()
    print(f"内存使用率: {memory.percent}%")
    print(f"可用内存: {memory.available / 1024**3:.2f} GB")
    
    # 磁盘使用情况
    disk = psutil.disk_usage('/')
    print(f"磁盘使用率: {disk.percent}%")
    print(f"可用磁盘空间: {disk.free / 1024**3:.2f} GB")
    
    # 系统负载
    load_avg = psutil.getloadavg()
    print(f"系统负载: {load_avg[0]:.2f}, {load_avg[1]:.2f}, {load_avg[2]:.2f}")
    
    return {
        'cpu_percent': cpu_percent,
        'memory_percent': memory.percent,
        'disk_percent': disk.percent,
        'load_avg': load_avg
    }

def check_processes():
    """检查相关进程状态"""
    print("\n=== 进程状态检查 ===")
    
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'cmdline']):
        try:
            if any(keyword in ' '.join(proc.info['cmdline'] or []) for keyword in ['uvicorn', 'vllm', 'python']):
                processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    for proc in processes:
        print(f"PID: {proc['pid']}, CPU: {proc['cpu_percent']:.1f}%, 内存: {proc['memory_percent']:.1f}%")
        print(f"  命令: {' '.join(proc['cmdline'][:3])}...")
    
    return processes

def test_api_endpoints():
    """测试API端点响应时间"""
    print("\n=== API端点响应时间测试 ===")
    
    endpoints = [
        ("健康检查", "http://localhost:8888/health"),
        ("文档列表", "http://localhost:8888/api/v1/documents/"),
        ("用户认证", "http://localhost:8888/api/v1/auth/login"),
        ("VLLM健康检查", "http://localhost:8001/health"),
        ("嵌入服务", "http://localhost:8010/health"),
    ]
    
    results = {}
    for name, url in endpoints:
        try:
            start_time = time.time()
            response = requests.get(url, timeout=10)
            end_time = time.time()
            
            response_time = (end_time - start_time) * 1000  # 转换为毫秒
            status = "正常" if response.status_code < 500 else "错误"
            
            print(f"{name}: {response_time:.2f}ms - {status} (状态码: {response.status_code})")
            results[name] = {
                'response_time': response_time,
                'status_code': response.status_code,
                'status': status
            }
        except requests.exceptions.Timeout:
            print(f"{name}: 超时 (>10秒)")
            results[name] = {'response_time': 10000, 'status': '超时'}
        except requests.exceptions.ConnectionError:
            print(f"{name}: 连接错误")
            results[name] = {'response_time': None, 'status': '连接错误'}
        except Exception as e:
            print(f"{name}: 错误 - {str(e)}")
            results[name] = {'response_time': None, 'status': f'错误: {str(e)}'}
    
    return results

def test_chat_api():
    """测试聊天API性能"""
    print("\n=== 聊天API性能测试 ===")
    
    test_cases = [
        ("简单问题", "你好", 50),
        ("中等问题", "什么是数据合规？", 200),
        ("复杂问题", "请详细分析数据合规管理的最佳实践", 500),
    ]
    
    results = {}
    for name, message, max_tokens in test_cases:
        try:
            start_time = time.time()
            response = requests.post(
                "http://localhost:8888/api/v1/test/chat",
                json={
                    "message": message,
                    "max_tokens": max_tokens,
                    "use_rag": False
                },
                timeout=30
            )
            end_time = time.time()
            
            response_time = (end_time - start_time) * 1000
            status = "正常" if response.status_code == 200 else "错误"
            
            print(f"{name}: {response_time:.2f}ms - {status}")
            if response.status_code == 200:
                data = response.json()
                print(f"  响应长度: {len(data.get('response', ''))} 字符")
            
            results[name] = {
                'response_time': response_time,
                'status_code': response.status_code,
                'status': status
            }
        except requests.exceptions.Timeout:
            print(f"{name}: 超时 (>30秒)")
            results[name] = {'response_time': 30000, 'status': '超时'}
        except Exception as e:
            print(f"{name}: 错误 - {str(e)}")
            results[name] = {'response_time': None, 'status': f'错误: {str(e)}'}
    
    return results

def check_network_connections():
    """检查网络连接状态"""
    print("\n=== 网络连接检查 ===")
    
    ports = [8888, 8001, 8010, 8012, 5173]
    for port in ports:
        try:
            result = subprocess.run(['ss', '-tlnp'], capture_output=True, text=True)
            if f':{port}' in result.stdout:
                print(f"端口 {port}: 正在监听")
            else:
                print(f"端口 {port}: 未监听")
        except Exception as e:
            print(f"端口 {port}: 检查失败 - {str(e)}")

def generate_report(system_resources, processes, api_results, chat_results):
    """生成性能诊断报告"""
    print("\n=== 性能诊断报告 ===")
    
    # 系统资源评估
    print("系统资源评估:")
    if system_resources['cpu_percent'] > 80:
        print("  ⚠️  CPU使用率过高")
    if system_resources['memory_percent'] > 80:
        print("  ⚠️  内存使用率过高")
    if system_resources['load_avg'][0] > 4:
        print("  ⚠️  系统负载过高")
    
    # API性能评估
    print("\nAPI性能评估:")
    slow_apis = []
    for name, result in api_results.items():
        if result.get('response_time') and result['response_time'] > 1000:
            slow_apis.append(f"{name} ({result['response_time']:.2f}ms)")
    
    if slow_apis:
        print("  ⚠️  响应缓慢的API:")
        for api in slow_apis:
            print(f"    - {api}")
    else:
        print("  ✅ 所有API响应时间正常")
    
    # 聊天API性能评估
    print("\n聊天API性能评估:")
    slow_chat = []
    for name, result in chat_results.items():
        if result.get('response_time') and result['response_time'] > 5000:
            slow_chat.append(f"{name} ({result['response_time']:.2f}ms)")
    
    if slow_chat:
        print("  ⚠️  响应缓慢的聊天API:")
        for chat in slow_chat:
            print(f"    - {chat}")
    else:
        print("  ✅ 所有聊天API响应时间正常")
    
    # 建议
    print("\n优化建议:")
    if system_resources['cpu_percent'] > 80:
        print("  - 考虑减少并发请求或优化CPU密集型操作")
    if system_resources['memory_percent'] > 80:
        print("  - 考虑增加内存或优化内存使用")
    if system_resources['load_avg'][0] > 4:
        print("  - 系统负载过高，建议检查后台进程")
    if slow_apis or slow_chat:
        print("  - 考虑优化API响应时间或增加超时设置")
    
    # 保存报告
    report = {
        'timestamp': datetime.now().isoformat(),
        'system_resources': system_resources,
        'processes': processes,
        'api_results': api_results,
        'chat_results': chat_results
    }
    
    with open('/home/qwkj/drass/performance_diagnosis_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n详细报告已保存到: /home/qwkj/drass/performance_diagnosis_report.json")

def main():
    """主函数"""
    print("后端服务性能诊断开始...")
    print(f"诊断时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 执行各项检查
    system_resources = check_system_resources()
    processes = check_processes()
    api_results = test_api_endpoints()
    chat_results = test_chat_api()
    check_network_connections()
    
    # 生成报告
    generate_report(system_resources, processes, api_results, chat_results)
    
    print("\n性能诊断完成!")

if __name__ == "__main__":
    main()
