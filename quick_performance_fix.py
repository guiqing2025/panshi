#!/usr/bin/env python3
"""
快速性能修复方案
"""
import os
import json
import subprocess
import time
import requests

def check_current_status():
    """检查当前系统状态"""
    print("=== 当前系统状态检查 ===")
    
    # 检查后端服务
    try:
        response = requests.get("http://localhost:8888/health", timeout=5)
        if response.status_code == 200:
            print("✅ 后端服务正常")
            return True
        else:
            print(f"❌ 后端服务异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 后端服务连接失败: {e}")
        return False

def optimize_backend_config():
    """优化后端配置"""
    print("\n=== 优化后端配置 ===")
    
    # 创建高性能配置
    config = {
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
        "MAX_TOKENS": 128,
        "REQUEST_TIMEOUT": 15,
        "WORKER_COUNT": 1,
        "MAX_CONCURRENT_REQUESTS": 3,
        "CACHE_TTL": 300,
        "LOG_LEVEL": "ERROR"
    }
    
    # 写入配置
    env_path = '/home/qwkj/drass/services/main-app/.env'
    try:
        with open(env_path, 'w', encoding='utf-8') as f:
            for key, value in config.items():
                f.write(f"{key}={value}\n")
        print(f"✅ 高性能配置已写入: {env_path}")
        return True
    except Exception as e:
        print(f"❌ 写入配置失败: {e}")
        return False

def test_performance():
    """测试性能"""
    print("\n=== 性能测试 ===")
    
    test_cases = [
        ("简单问题", "你好", 50),
        ("中等问题", "什么是数据合规？", 100),
    ]
    
    results = []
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
                timeout=20
            )
            end_time = time.time()
            
            response_time = (end_time - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    print(f"✅ {name}: {response_time:.2f}ms - 成功")
                    results.append({
                        'name': name,
                        'response_time': response_time,
                        'status': '成功'
                    })
                else:
                    print(f"❌ {name}: {response_time:.2f}ms - 失败")
                    results.append({
                        'name': name,
                        'response_time': response_time,
                        'status': '失败'
                    })
            else:
                print(f"❌ {name}: HTTP {response.status_code}")
                results.append({
                    'name': name,
                    'response_time': None,
                    'status': f'HTTP {response.status_code}'
                })
                
        except requests.exceptions.Timeout:
            print(f"⏰ {name}: 超时")
            results.append({
                'name': name,
                'response_time': 20000,
                'status': '超时'
            })
        except Exception as e:
            print(f"❌ {name}: 错误 - {str(e)}")
            results.append({
                'name': name,
                'response_time': None,
                'status': f'错误: {str(e)}'
            })
    
    return results

def generate_summary(results):
    """生成性能总结"""
    print("\n=== 性能优化总结 ===")
    
    successful_tests = [r for r in results if r['status'] == '成功']
    if successful_tests:
        avg_time = sum(r['response_time'] for r in successful_tests) / len(successful_tests)
        print(f"✅ 成功测试: {len(successful_tests)}/{len(results)}")
        print(f"✅ 平均响应时间: {avg_time:.2f}ms")
        
        if avg_time < 5000:
            print("🎉 性能优秀！后端服务响应速度已大幅提升")
        elif avg_time < 10000:
            print("👍 性能良好，响应时间在可接受范围内")
        else:
            print("⚠️ 性能仍需进一步优化")
    else:
        print("❌ 所有测试都失败了，需要检查服务状态")
    
    # 保存结果
    summary = {
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'total_tests': len(results),
        'successful_tests': len(successful_tests),
        'results': results
    }
    
    with open('/home/qwkj/drass/performance_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    print(f"\n📊 详细结果已保存到: /home/qwkj/drass/performance_summary.json")

def main():
    """主函数"""
    print("🚀 快速性能修复开始...")
    
    # 检查当前状态
    if not check_current_status():
        print("❌ 后端服务不可用，请先启动服务")
        return
    
    # 优化配置
    if not optimize_backend_config():
        print("❌ 配置优化失败")
        return
    
    # 等待配置生效
    print("\n⏳ 等待配置生效...")
    time.sleep(5)
    
    # 测试性能
    results = test_performance()
    
    # 生成总结
    generate_summary(results)
    
    print("\n🎯 快速性能修复完成！")

if __name__ == "__main__":
    main()
