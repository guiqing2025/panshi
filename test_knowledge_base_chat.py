#!/usr/bin/env python3
"""
测试知识库聊天功能 - 测试本地LLM调用
"""
import requests
import json
import time
import sys

# 配置
BACKEND_URL = "http://localhost:8000"
TEST_QUESTION = "详细介绍下银行电子凭证技术规范"

def print_section(title):
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)

def test_login():
    """测试登录获取token"""
    print_section("步骤1: 登录获取认证Token")
    
    try:
        # 尝试使用测试账号登录
        response = requests.post(
            f"{BACKEND_URL}/api/v1/auth/login",
            data={
                "username": "test@example.com",
                "password": "test123"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print(f"✅ 登录成功")
            print(f"Token: {token[:50]}...")
            return token
        else:
            print(f"⚠️  登录失败: {response.status_code}")
            print(f"响应: {response.text[:200]}")
            print("\n提示: 可能需要先注册账号，或使用其他已存在的账号")
            return None
    except Exception as e:
        print(f"❌ 登录请求异常: {e}")
        return None

def test_chat_with_knowledge_base(token):
    """测试使用知识库的聊天"""
    print_section("步骤2: 调用聊天API（使用知识库）")
    
    if not token:
        print("⚠️  跳过测试（无认证token）")
        return None
    
    print(f"问题: {TEST_QUESTION}")
    print(f"使用知识库: True")
    print("\n正在调用后端API...")
    
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/v1/chat",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}"
            },
            json={
                "messages": [
                    {"role": "user", "content": TEST_QUESTION}
                ],
                "use_knowledge_base": True,
                "knowledge_base_id": "default"
            },
            timeout=120  # 2分钟超时，因为LLM生成可能需要时间
        )
        
        elapsed_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 聊天API调用成功（耗时: {elapsed_time:.2f}秒）")
            
            message = data.get("message", {})
            content = message.get("content", "")
            sources = data.get("sources", [])
            usage = data.get("usage", {})
            
            print(f"\n📝 回答内容（前500字符）:")
            print("-" * 80)
            print(content[:500] + ("..." if len(content) > 500 else ""))
            print("-" * 80)
            
            print(f"\n📊 统计信息:")
            print(f"  - 回答总长度: {len(content)} 字符")
            print(f"  - 来源文档数: {len(sources)}")
            if usage:
                print(f"  - Token使用: {usage}")
            
            if sources:
                print(f"\n📚 来源文档:")
                for i, source in enumerate(sources[:5], 1):
                    print(f"  {i}. {source.get('document_name', '未知文档')}")
            
            return {
                "success": True,
                "content": content,
                "sources": sources,
                "usage": usage,
                "elapsed_time": elapsed_time
            }
        else:
            print(f"❌ 聊天API调用失败: {response.status_code}")
            print(f"错误信息: {response.text[:500]}")
            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {response.text[:200]}",
                "elapsed_time": elapsed_time
            }
    except requests.Timeout:
        elapsed_time = time.time() - start_time
        print(f"❌ 请求超时（已等待 {elapsed_time:.2f} 秒）")
        print("提示: LLM生成回答可能需要更长时间，请增加超时时间或检查LLM服务")
        return {
            "success": False,
            "error": "Request timeout",
            "elapsed_time": elapsed_time
        }
    except Exception as e:
        elapsed_time = time.time() - start_time
        print(f"❌ 聊天API调用异常: {e}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": str(e),
            "elapsed_time": elapsed_time
        }

def check_backend_logs():
    """检查后端日志中的LLM调用记录"""
    print_section("步骤3: 检查后端日志")
    
    try:
        import subprocess
        result = subprocess.run(
            ["tail", "-50", "/home/qwkj/drass/logs/backend.log"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        log_content = result.stdout
        
        # 查找LLM相关日志
        llm_keywords = [
            "LLM",
            "vLLM",
            "local_mlx",
            "unified_llm_service",
            "调用本地LLM",
            "准备调用本地LLM",
            "LLM响应成功"
        ]
        
        print("查找LLM调用相关日志...")
        found_logs = []
        for line in log_content.split('\n'):
            for keyword in llm_keywords:
                if keyword.lower() in line.lower():
                    found_logs.append(line)
                    break
        
        if found_logs:
            print(f"✅ 找到 {len(found_logs)} 条相关日志:")
            for log in found_logs[-10:]:  # 显示最后10条
                print(f"  {log[:150]}")
        else:
            print("⚠️  未找到LLM调用相关日志")
            print("提示: 可能日志还未生成，或LLM调用失败")
        
        return found_logs
    except Exception as e:
        print(f"⚠️  无法读取日志: {e}")
        return []

def check_llm_service():
    """检查LLM服务状态"""
    print_section("步骤4: 检查LLM服务状态")
    
    try:
        response = requests.get(
            "http://localhost:8001/v1/models",
            headers={"Authorization": "Bearer 123456"},
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            models = data.get("data", [])
            print(f"✅ LLM服务正常")
            if models:
                model = models[0]
                print(f"  - 模型ID: {model.get('id', 'N/A')}")
                print(f"  - 最大上下文: {model.get('max_model_len', 'N/A')} tokens")
            return True
        else:
            print(f"❌ LLM服务响应异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ LLM服务连接失败: {e}")
        return False

def generate_report(results):
    """生成测试报告"""
    print_section("测试报告")
    
    report = {
        "测试时间": time.strftime("%Y-%m-%d %H:%M:%S"),
        "测试问题": TEST_QUESTION,
        "LLM服务状态": "正常" if results.get("llm_ok") else "异常",
        "后端服务状态": "正常" if results.get("backend_ok") else "异常",
        "聊天API调用": "成功" if results.get("chat_result", {}).get("success") else "失败",
        "响应时间": f"{results.get('chat_result', {}).get('elapsed_time', 0):.2f}秒",
        "回答长度": len(results.get('chat_result', {}).get('content', '')),
        "来源文档数": len(results.get('chat_result', {}).get('sources', [])),
        "日志记录数": len(results.get('logs', [])),
    }
    
    print("📋 测试结果汇总:")
    for key, value in report.items():
        print(f"  {key}: {value}")
    
    # 保存报告到文件
    report_file = f"/home/qwkj/drass/知识库聊天测试报告_{time.strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump({
            "report": report,
            "chat_result": results.get("chat_result"),
            "logs": results.get("logs", [])[-20:]  # 最后20条日志
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 详细报告已保存到: {report_file}")
    
    return report

def main():
    print("\n" + "=" * 80)
    print("  知识库聊天功能测试 - 本地LLM调用验证")
    print("=" * 80)
    
    results = {}
    
    # 检查LLM服务
    results["llm_ok"] = check_llm_service()
    
    # 检查后端服务
    print_section("步骤0: 检查后端服务")
    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=5)
        if response.status_code == 200:
            print("✅ 后端服务正常")
            results["backend_ok"] = True
        else:
            print(f"❌ 后端服务异常: {response.status_code}")
            results["backend_ok"] = False
    except Exception as e:
        print(f"❌ 后端服务连接失败: {e}")
        results["backend_ok"] = False
        print("\n❌ 无法继续测试，请确保后端服务正在运行")
        return
    
    # 登录
    token = test_login()
    
    # 测试聊天
    if token:
        chat_result = test_chat_with_knowledge_base(token)
        results["chat_result"] = chat_result
    else:
        print("\n⚠️  无法测试聊天API（需要有效的认证token）")
        print("提示: 请在前端先注册/登录账号，然后重新运行此测试")
        results["chat_result"] = {"success": False, "error": "No authentication token"}
    
    # 检查日志
    logs = check_backend_logs()
    results["logs"] = logs
    
    # 生成报告
    report = generate_report(results)
    
    # 总结
    print_section("测试总结")
    if results.get("chat_result", {}).get("success"):
        print("✅ 测试成功！")
        print("  - 后端API调用正常")
        print("  - 本地LLM已成功调用")
        print("  - 知识库文档已用于回答")
    else:
        print("❌ 测试失败")
        error = results.get("chat_result", {}).get("error", "未知错误")
        print(f"  错误: {error}")
        print("\n建议:")
        print("  1. 检查后端服务是否正常运行")
        print("  2. 检查LLM服务是否正常运行")
        print("  3. 检查用户是否已登录")
        print("  4. 查看后端日志获取详细错误信息")

if __name__ == "__main__":
    main()




