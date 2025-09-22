#!/usr/bin/env python3
"""
应用性能优化配置
"""
import os
import json
import subprocess
import time

def apply_vllm_optimizations():
    """应用VLLM优化配置"""
    print("=== 应用VLLM优化配置 ===")
    
    # 停止现有VLLM服务
    subprocess.run(['pkill', '-f', 'vllm serve'], check=False)
    time.sleep(3)
    
    # 启动优化后的VLLM服务
    vllm_cmd = [
        'bash', '-c',
        'source /home/qwkj/tritonenv/bin/activate && '
        'ROCM_PATH=/opt/rocm PYTHONPATH=/home/qwkj/triton/python '
        'HIP_VISIBLE_DEVICES="0,1" PYTORCH_ROCM_ARCH=gfx906 '
        'vllm serve "/home/qwkj/.cache/modelscope/hub/models/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B" '
        '--port 8001 --dtype float16 --tensor-parallel-size 2 --block-size 8 '
        '--max-num-seqs 16 --max-model-len 4096 --gpu_memory_utilization=0.2 '
        '--api_key 123456 --served-model-name vllm --disable-log-requests'
    ]
    
    try:
        subprocess.Popen(vllm_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("VLLM服务已启动（优化配置）")
        time.sleep(15)  # 等待服务启动
        return True
    except Exception as e:
        print(f"启动VLLM服务失败: {e}")
        return False

def apply_backend_optimizations():
    """应用后端优化配置"""
    print("\n=== 应用后端优化配置 ===")
    
    # 创建优化的环境配置
    optimized_env = {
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
        "MAX_TOKENS": 256,
        "REQUEST_TIMEOUT": 20,
        "WORKER_COUNT": 1,
        "MAX_CONCURRENT_REQUESTS": 5,
        "CACHE_TTL": 600,
        "LOG_LEVEL": "WARNING"
    }
    
    # 写入优化配置
    env_path = '/home/qwkj/drass/services/main-app/.env'
    try:
        with open(env_path, 'w', encoding='utf-8') as f:
            for key, value in optimized_env.items():
                f.write(f"{key}={value}\n")
        print(f"优化配置已写入: {env_path}")
        return True
    except Exception as e:
        print(f"写入配置失败: {e}")
        return False

def test_optimized_performance():
    """测试优化后的性能"""
    print("\n=== 测试优化后性能 ===")
    
    test_cases = [
        ("简单问题", "你好", 50),
        ("中等问题", "什么是数据合规？", 150),
        ("复杂问题", "请分析数据合规管理的最佳实践", 300),
    ]
    
    results = {}
    for name, message, max_tokens in test_cases:
        try:
            start_time = time.time()
            response = subprocess.run([
                'curl', '-s', '-X', 'POST',
                'http://localhost:8888/api/v1/test/chat',
                '-H', 'Content-Type: application/json',
                '-d', json.dumps({
                    "message": message,
                    "max_tokens": max_tokens,
                    "use_rag": False
                })
            ], capture_output=True, text=True, timeout=30)
            
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            if response.returncode == 0:
                try:
                    data = json.loads(response.stdout)
                    if data.get('status') == 'success':
                        print(f"{name}: {response_time:.2f}ms - 成功")
                        results[name] = {
                            'response_time': response_time,
                            'status': '成功',
                            'response_length': len(data.get('response', {}).get('content', ''))
                        }
                    else:
                        print(f"{name}: {response_time:.2f}ms - 失败")
                        results[name] = {'response_time': response_time, 'status': '失败'}
                except json.JSONDecodeError:
                    print(f"{name}: {response_time:.2f}ms - 响应格式错误")
                    results[name] = {'response_time': response_time, 'status': '格式错误'}
            else:
                print(f"{name}: 请求失败")
                results[name] = {'response_time': None, 'status': '请求失败'}
                
        except subprocess.TimeoutExpired:
            print(f"{name}: 超时")
            results[name] = {'response_time': 30000, 'status': '超时'}
        except Exception as e:
            print(f"{name}: 错误 - {str(e)}")
            results[name] = {'response_time': None, 'status': f'错误: {str(e)}'}
    
    return results

def generate_optimization_report(results):
    """生成优化报告"""
    print("\n=== 性能优化报告 ===")
    
    total_tests = len(results)
    successful_tests = sum(1 for r in results.values() if r.get('status') == '成功')
    avg_response_time = sum(r.get('response_time', 0) for r in results.values() if r.get('response_time')) / total_tests
    
    print(f"测试总数: {total_tests}")
    print(f"成功测试: {successful_tests}")
    print(f"成功率: {successful_tests/total_tests*100:.1f}%")
    print(f"平均响应时间: {avg_response_time:.2f}ms")
    
    # 性能评估
    if avg_response_time < 5000:
        print("✅ 性能优秀（<5秒）")
    elif avg_response_time < 10000:
        print("⚠️ 性能良好（5-10秒）")
    else:
        print("❌ 性能需要进一步优化（>10秒）")
    
    # 保存报告
    report = {
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'total_tests': total_tests,
        'successful_tests': successful_tests,
        'success_rate': successful_tests/total_tests*100,
        'average_response_time': avg_response_time,
        'test_results': results
    }
    
    with open('/home/qwkj/drass/final_performance_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n详细报告已保存到: /home/qwkj/drass/final_performance_report.json")

def main():
    """主函数"""
    print("应用性能优化配置...")
    
    # 应用VLLM优化
    if apply_vllm_optimizations():
        print("VLLM优化配置已应用")
    else:
        print("VLLM优化配置应用失败")
        return
    
    # 应用后端优化
    if apply_backend_optimizations():
        print("后端优化配置已应用")
    else:
        print("后端优化配置应用失败")
        return
    
    # 等待服务稳定
    print("\n等待服务稳定...")
    time.sleep(10)
    
    # 测试性能
    results = test_optimized_performance()
    
    # 生成报告
    generate_optimization_report(results)
    
    print("\n性能优化完成!")

if __name__ == "__main__":
    main()
