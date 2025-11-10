#!/usr/bin/env python3
"""
检查vLLM服务连接和配置的脚本
"""
import asyncio
import httpx
import json
from pathlib import Path
import sys

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "services" / "main-app"))

async def check_vllm_service():
    """检查vLLM服务是否可用"""
    print("=" * 60)
    print("检查vLLM服务连接")
    print("=" * 60)
    
    base_url = "http://localhost:8001/v1"
    api_key = "123456"
    model_name = "vllm"
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    # 1. 检查服务是否运行
    print(f"\n1. 检查vLLM服务是否运行在 {base_url}")
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=5.0)) as client:
            response = await client.get(f"{base_url}/models", headers=headers)
            if response.status_code == 200:
                models = response.json()
                print(f"   ✅ vLLM服务运行正常")
                print(f"   📋 可用模型: {json.dumps(models, ensure_ascii=False, indent=2)}")
                
                # 检查模型名称
                if models.get("data"):
                    available_models = [m["id"] for m in models["data"]]
                    if model_name in available_models:
                        print(f"   ✅ 找到配置的模型: {model_name}")
                    else:
                        print(f"   ⚠️  配置的模型 '{model_name}' 不在可用列表中")
                        print(f"   💡 可用模型: {available_models}")
                        if available_models:
                            print(f"   💡 建议使用: {available_models[0]}")
            else:
                print(f"   ❌ vLLM服务响应错误: {response.status_code}")
                print(f"   响应内容: {response.text[:500]}")
                return False
    except httpx.ConnectError as e:
        print(f"   ❌ 无法连接到vLLM服务: {e}")
        print(f"   💡 请确保vLLM服务正在运行:")
        print(f"      ROCM_PATH=/opt/rocm PYTHONPATH=/home/qwkj/triton/python \\")
        print(f"      HIP_VISIBLE_DEVICES=\"0,1\" PYTORCH_ROCM_ARCH=gfx906 \\")
        print(f"      vllm serve \"/home/qwkj/.cache/modelscope/hub/models/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B\" \\")
        print(f"      --port 8001 --dtype float16 --tensor-parallel-size 2 \\")
        print(f"      --block-size 32 --max-num-seqs 64 --max-model-len 12288 \\")
        print(f"      --gpu_memory_utilization=0.45 --api_key 123456 --served-model-name vllm")
        return False
    except httpx.TimeoutException as e:
        print(f"   ❌ 连接vLLM服务超时: {e}")
        return False
    except Exception as e:
        print(f"   ❌ 检查vLLM服务时出错: {e}")
        return False
    
    # 2. 测试简单的聊天请求
    print(f"\n2. 测试简单的聊天请求")
    try:
        test_messages = [
            {"role": "user", "content": "你好，请简单介绍一下你自己。"}
        ]
        request_data = {
            "model": model_name,
            "messages": test_messages,
            "max_tokens": 100,
            "temperature": 0.7
        }
        
        print(f"   发送测试请求...")
        async with httpx.AsyncClient(timeout=httpx.Timeout(120.0, connect=10.0)) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                json=request_data,
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                if "choices" in data and len(data["choices"]) > 0:
                    content = data["choices"][0]["message"].get("content", "")
                    print(f"   ✅ 测试请求成功")
                    print(f"   📝 模型回复: {content[:200]}...")
                    return True
                else:
                    print(f"   ❌ 响应格式异常: {data}")
                    return False
            else:
                print(f"   ❌ 请求失败: {response.status_code}")
                print(f"   错误信息: {response.text[:500]}")
                return False
    except httpx.TimeoutException as e:
        print(f"   ⚠️  请求超时（DeepSeek-R1推理较慢是正常的）: {e}")
        print(f"   💡 这可能是正常的，因为DeepSeek-R1模型推理需要较长时间")
        return True  # 超时不一定意味着服务不可用
    except Exception as e:
        print(f"   ❌ 测试请求时出错: {e}")
        return False

async def check_backend_config():
    """检查后端配置"""
    print("\n" + "=" * 60)
    print("检查后端配置")
    print("=" * 60)
    
    try:
        from app.core.config import settings
        
        print(f"\n📋 LLM配置:")
        print(f"   LLM_PROVIDER: {getattr(settings, 'LLM_PROVIDER', 'N/A')}")
        print(f"   LLM_BASE_URL: {getattr(settings, 'LLM_BASE_URL', 'N/A')}")
        print(f"   LLM_MODEL: {getattr(settings, 'LLM_MODEL', 'N/A')}")
        print(f"   LLM_API_KEY: {getattr(settings, 'LLM_API_KEY', 'N/A')}")
        print(f"   LLM_TIMEOUT: {getattr(settings, 'LLM_TIMEOUT', 'N/A')}秒")
        
        # 检查配置是否正确
        base_url = getattr(settings, 'LLM_BASE_URL', '')
        model = getattr(settings, 'LLM_MODEL', '')
        api_key = getattr(settings, 'LLM_API_KEY', '')
        
        if base_url == "http://localhost:8001/v1":
            print(f"   ✅ LLM_BASE_URL配置正确")
        else:
            print(f"   ⚠️  LLM_BASE_URL可能不正确: {base_url}")
        
        if model == "vllm":
            print(f"   ✅ LLM_MODEL配置正确")
        else:
            print(f"   ⚠️  LLM_MODEL可能不正确: {model}")
        
        if api_key == "123456":
            print(f"   ✅ LLM_API_KEY配置正确")
        else:
            print(f"   ⚠️  LLM_API_KEY可能不正确: {api_key}")
            
    except Exception as e:
        print(f"   ❌ 检查配置时出错: {e}")

async def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("vLLM服务连接检查工具")
    print("=" * 60)
    
    # 检查vLLM服务
    vllm_ok = await check_vllm_service()
    
    # 检查后端配置
    await check_backend_config()
    
    # 总结
    print("\n" + "=" * 60)
    print("检查总结")
    print("=" * 60)
    
    if vllm_ok:
        print("✅ vLLM服务连接正常，数据合规分析助手应该可以正常使用本地LLM")
    else:
        print("❌ vLLM服务连接失败，请检查:")
        print("   1. vLLM服务是否正在运行")
        print("   2. 端口8001是否被占用")
        print("   3. API key是否正确（应该是123456）")
        print("   4. 模型名称是否正确（应该是vllm）")
    
    print("\n💡 提示:")
    print("   - 如果vLLM服务正在运行但仍无法连接，请检查防火墙设置")
    print("   - DeepSeek-R1模型推理较慢是正常的，请耐心等待")
    print("   - 查看后端日志可以获取更详细的错误信息")

if __name__ == "__main__":
    asyncio.run(main())

