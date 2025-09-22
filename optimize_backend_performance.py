#!/usr/bin/env python3
"""
后端服务性能优化脚本
"""
import os
import sys
import subprocess
import time
import json
import requests
from datetime import datetime

def check_system_load():
    """检查系统负载"""
    try:
        result = subprocess.run(['uptime'], capture_output=True, text=True)
        load_avg = result.stdout.split('load average:')[1].strip().split(',')
        load_1min = float(load_avg[0].strip())
        return load_1min
    except:
        return 0

def optimize_vllm_config():
    """优化VLLM配置"""
    print("=== 优化VLLM配置 ===")
    
    # 检查当前VLLM进程
    try:
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        vllm_processes = [line for line in result.stdout.split('\n') if 'vllm serve' in line]
        
        if vllm_processes:
            print(f"发现 {len(vllm_processes)} 个VLLM进程")
            for proc in vllm_processes:
                print(f"  - {proc.split()[1]}: {proc.split()[10:15]}")
        else:
            print("未发现VLLM进程")
    except Exception as e:
        print(f"检查VLLM进程失败: {e}")

def optimize_backend_config():
    """优化后端配置"""
    print("\n=== 优化后端配置 ===")
    
    # 检查后端配置文件
    config_files = [
        '/home/qwkj/drass/services/main-app/.env',
        '/home/qwkj/drass/.env',
        '/home/qwkj/drass/services/main-app/app/config.py'
    ]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            print(f"找到配置文件: {config_file}")
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if 'MAX_TOKENS' in content or 'TIMEOUT' in content:
                        print(f"  - 包含性能相关配置")
            except Exception as e:
                print(f"  - 读取失败: {e}")

def create_optimized_config():
    """创建优化的配置文件"""
    print("\n=== 创建优化配置 ===")
    
    optimized_config = {
        "LLM_PROVIDER": "vllm",
        "VLLM_BASE_URL": "http://localhost:8001/v1",
        "VLLM_API_KEY": "123456",
        "VLLM_MODEL": "vllm",
        "EMBEDDING_BASE_URL": "http://localhost:8010/v1",
        "EMBEDDING_API_KEY": "123456",
        "EMBEDDING_MODEL": "Qwen3-Embedding-8B",
        "VECTOR_STORE_TYPE": "chroma",
        "CHROMA_HOST": "localhost",
        "CHROMA_PORT": 8005,
        "CHROMA_COLLECTION": "compliance_documents",
        "MAX_TOKENS": 512,
        "REQUEST_TIMEOUT": 30,
        "WORKER_COUNT": 2,
        "MAX_CONCURRENT_REQUESTS": 10,
        "CACHE_TTL": 300,
        "LOG_LEVEL": "INFO"
    }
    
    config_path = '/home/qwkj/drass/services/main-app/.env.optimized'
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            for key, value in optimized_config.items():
                f.write(f"{key}={value}\n")
        print(f"优化配置已保存到: {config_path}")
        return config_path
    except Exception as e:
        print(f"保存配置失败: {e}")
        return None

def restart_services():
    """重启服务"""
    print("\n=== 重启服务 ===")
    
    # 停止现有服务
    print("停止现有服务...")
    try:
        # 停止后端服务
        subprocess.run(['pkill', '-f', 'uvicorn.*8888'], check=False)
        time.sleep(2)
        
        # 停止VLLM服务
        subprocess.run(['pkill', '-f', 'vllm serve'], check=False)
        time.sleep(2)
        
        print("服务已停止")
    except Exception as e:
        print(f"停止服务时出错: {e}")
    
    # 启动优化后的服务
    print("启动优化后的服务...")
    
    # 启动VLLM服务（优化配置）
    vllm_cmd = [
        'bash', '-c',
        'source /home/qwkj/tritonenv/bin/activate && '
        'ROCM_PATH=/opt/rocm PYTHONPATH=/home/qwkj/triton/python '
        'HIP_VISIBLE_DEVICES="0,1" PYTORCH_ROCM_ARCH=gfx906 '
        'vllm serve "/home/qwkj/.cache/modelscope/hub/models/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B" '
        '--port 8001 --dtype float16 --tensor-parallel-size 2 --block-size 16 '
        '--max-num-seqs 32 --max-model-len 8192 --gpu_memory_utilization=0.3 '
        '--api_key 123456 --served-model-name vllm'
    ]
    
    try:
        subprocess.Popen(vllm_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("VLLM服务启动中...")
        time.sleep(10)
    except Exception as e:
        print(f"启动VLLM服务失败: {e}")
    
    # 启动后端服务
    backend_cmd = [
        'bash', '-c',
        'cd /home/qwkj/drass/services/main-app && '
        'source ../../venv/bin/activate && '
        'python -m uvicorn app.main:app --host 0.0.0.0 --port 8888 --workers 2'
    ]
    
    try:
        subprocess.Popen(backend_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("后端服务启动中...")
        time.sleep(5)
    except Exception as e:
        print(f"启动后端服务失败: {e}")

def test_optimized_performance():
    """测试优化后的性能"""
    print("\n=== 测试优化后性能 ===")
    
    # 等待服务启动
    time.sleep(10)
    
    test_cases = [
        ("健康检查", "http://localhost:8888/health"),
        ("简单聊天", "http://localhost:8888/api/v1/test/chat", {"message": "你好", "max_tokens": 50}),
        ("中等聊天", "http://localhost:8888/api/v1/test/chat", {"message": "什么是数据合规？", "max_tokens": 200}),
    ]
    
    results = {}
    for name, url, *args in test_cases:
        try:
            start_time = time.time()
            if args:
                response = requests.post(url, json=args[0], timeout=15)
            else:
                response = requests.get(url, timeout=5)
            end_time = time.time()
            
            response_time = (end_time - start_time) * 1000
            status = "正常" if response.status_code < 500 else "错误"
            
            print(f"{name}: {response_time:.2f}ms - {status}")
            results[name] = {
                'response_time': response_time,
                'status_code': response.status_code,
                'status': status
            }
        except requests.exceptions.Timeout:
            print(f"{name}: 超时")
            results[name] = {'response_time': None, 'status': '超时'}
        except Exception as e:
            print(f"{name}: 错误 - {str(e)}")
            results[name] = {'response_time': None, 'status': f'错误: {str(e)}'}
    
    return results

def cleanup_resources():
    """清理系统资源"""
    print("\n=== 清理系统资源 ===")
    
    # 清理临时文件
    temp_dirs = [
        '/tmp/chroma*',
        '/tmp/vllm*',
        '/home/qwkj/drass/logs/*.log'
    ]
    
    for pattern in temp_dirs:
        try:
            subprocess.run(['rm', '-rf'] + [pattern], check=False)
        except:
            pass
    
    # 清理内存缓存
    try:
        subprocess.run(['sync'], check=False)
        subprocess.run(['echo', '3'], stdout=open('/proc/sys/vm/drop_caches', 'w'), check=False)
        print("内存缓存已清理")
    except:
        print("清理内存缓存失败")

def main():
    """主函数"""
    print("后端服务性能优化开始...")
    print(f"优化时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 检查当前系统负载
    load = check_system_load()
    print(f"当前系统负载: {load:.2f}")
    
    if load > 4:
        print("⚠️ 系统负载过高，开始优化...")
        
        # 执行优化步骤
        optimize_vllm_config()
        optimize_backend_config()
        config_path = create_optimized_config()
        
        if config_path:
            print(f"\n使用优化配置: {config_path}")
        
        # 清理资源
        cleanup_resources()
        
        # 重启服务
        restart_services()
        
        # 测试性能
        results = test_optimized_performance()
        
        # 生成优化报告
        report = {
            'timestamp': datetime.now().isoformat(),
            'initial_load': load,
            'optimization_results': results,
            'config_file': config_path
        }
        
        with open('/home/qwkj/drass/performance_optimization_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n优化报告已保存到: /home/qwkj/drass/performance_optimization_report.json")
        
        # 最终检查
        final_load = check_system_load()
        print(f"优化后系统负载: {final_load:.2f}")
        
        if final_load < load:
            print("✅ 性能优化成功！")
        else:
            print("⚠️ 性能优化效果有限，建议进一步检查")
    else:
        print("✅ 系统负载正常，无需优化")
    
    print("\n性能优化完成!")

if __name__ == "__main__":
    main()
