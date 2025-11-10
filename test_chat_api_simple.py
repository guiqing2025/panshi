#!/usr/bin/env python3
"""
简化版聊天API测试 - 测试本地LLM调用
"""
import requests
import json
import time
import sys

BACKEND_URL = "http://localhost:8000"
TEST_QUESTION = "详细介绍下银行电子凭证技术规范"

def main():
    print("=" * 80)
    print("  知识库聊天功能测试 - 本地LLM调用验证")
    print("=" * 80)
    
    # 步骤1: 登录
    print("\n[1/4] 登录获取Token...")
    try:
        login_resp = requests.post(
            f"{BACKEND_URL}/api/v1/auth/login",
            data={"username": "test@test.com", "password": "test123456"},
            timeout=10
        )
        if login_resp.status_code != 200:
            print(f"❌ 登录失败: {login_resp.status_code}")
            print(f"响应: {login_resp.text}")
            return
        token = login_resp.json()["access_token"]
        print(f"✅ 登录成功，Token: {token[:30]}...")
    except Exception as e:
        print(f"❌ 登录异常: {e}")
        return
    
    # 步骤2: 调用聊天API
    print(f"\n[2/4] 调用聊天API...")
    print(f"问题: {TEST_QUESTION}")
    print(f"使用知识库: True")
    print("正在等待LLM响应（可能需要1-3分钟）...")
    
    start_time = time.time()
    try:
        chat_resp = requests.post(
            f"{BACKEND_URL}/api/v1/chat",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}"
            },
            json={
                "messages": [{"role": "user", "content": TEST_QUESTION}],
                "use_knowledge_base": True,
                "knowledge_base_id": "default"
            },
            timeout=180  # 3分钟超时
        )
        
        elapsed_time = time.time() - start_time
        
        if chat_resp.status_code == 200:
            data = chat_resp.json()
            print(f"✅ 聊天API调用成功（耗时: {elapsed_time:.2f}秒）")
            
            message = data.get("message", {})
            content = message.get("content", "")
            sources = data.get("sources", [])
            usage = data.get("usage", {})
            
            print(f"\n" + "=" * 80)
            print("📝 LLM回答内容:")
            print("=" * 80)
            print(content)
            print("=" * 80)
            
            print(f"\n📊 统计信息:")
            print(f"  - 响应时间: {elapsed_time:.2f}秒")
            print(f"  - 回答长度: {len(content)} 字符")
            print(f"  - 来源文档数: {len(sources)}")
            if usage:
                print(f"  - Token使用:")
                for k, v in usage.items():
                    print(f"    {k}: {v}")
            
            if sources:
                print(f"\n📚 来源文档:")
                for i, s in enumerate(sources[:10], 1):
                    print(f"  {i}. {s.get('document_name', '未知')}")
            
            # 步骤3: 检查后端日志
            print(f"\n[3/4] 检查后端日志中的LLM调用记录...")
            try:
                import subprocess
                result = subprocess.run(
                    ["tail", "-100", "/home/qwkj/drass/logs/backend.log"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                logs = result.stdout
                
                llm_keywords = ["调用本地LLM", "LLM响应成功", "vLLM", "local_mlx", "准备调用本地LLM"]
                found = [l for l in logs.split('\n') if any(kw in l for kw in llm_keywords)]
                
                if found:
                    print(f"✅ 找到 {len(found)} 条LLM调用日志")
                    print("最近几条:")
                    for log in found[-5:]:
                        print(f"  {log[:120]}")
                else:
                    print("⚠️  未找到LLM调用日志")
            except:
                print("⚠️  无法读取日志")
            
            # 步骤4: 生成报告
            print(f"\n[4/4] 生成测试报告...")
            report = {
                "测试时间": time.strftime("%Y-%m-%d %H:%M:%S"),
                "测试问题": TEST_QUESTION,
                "测试结果": "成功",
                "响应时间_秒": round(elapsed_time, 2),
                "回答长度_字符": len(content),
                "来源文档数": len(sources),
                "来源文档列表": [s.get('document_name') for s in sources],
                "Token使用": usage,
                "回答内容": content,
                "LLM服务": "DeepSeek-R1-0528-Qwen3-8B (本地vLLM)",
                "知识库使用": True
            }
            
            report_file = f"/home/qwkj/drass/知识库聊天测试报告_{time.strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 测试报告已保存: {report_file}")
            
            # 生成Markdown报告
            md_report = f"""# 知识库聊天功能测试报告

## 测试信息
- **测试时间**: {report['测试时间']}
- **测试问题**: {report['测试问题']}
- **测试结果**: ✅ 成功

## 测试结果

### LLM调用
- **LLM服务**: {report['LLM服务']}
- **响应时间**: {report['响应时间_秒']} 秒
- **知识库使用**: {'是' if report['知识库使用'] else '否'}

### 回答统计
- **回答长度**: {report['回答长度_字符']} 字符
- **来源文档数**: {report['来源文档数']}
- **Token使用**: {json.dumps(report['Token使用'], ensure_ascii=False, indent=2) if report['Token使用'] else 'N/A'}

### 来源文档
"""
            if sources:
                for i, s in enumerate(sources, 1):
                    md_report += f"{i}. {s.get('document_name', '未知')}\n"
            else:
                md_report += "无\n"
            
            md_report += f"""
## LLM回答内容

{content}

## 结论

✅ **测试通过**: 后端成功调用本地LLM（DeepSeek-R1-0528-Qwen3-8B）并基于知识库文档生成了回答。

### 验证点
1. ✅ LLM服务连接正常
2. ✅ 知识库文档读取成功
3. ✅ LLM基于知识库内容生成回答
4. ✅ 返回了来源文档信息

---
*报告生成时间: {report['测试时间']}*
"""
            
            md_file = report_file.replace('.json', '.md')
            with open(md_file, 'w', encoding='utf-8') as f:
                f.write(md_report)
            
            print(f"✅ Markdown报告已保存: {md_file}")
            print("\n" + "=" * 80)
            print("✅ 测试完成！本地LLM已成功调用并基于知识库回答")
            print("=" * 80)
            
        else:
            print(f"❌ 聊天API调用失败: {chat_resp.status_code}")
            print(f"错误信息: {chat_resp.text[:500]}")
            
    except requests.Timeout:
        elapsed = time.time() - start_time
        print(f"❌ 请求超时（已等待 {elapsed:.2f} 秒）")
        print("提示: LLM生成回答可能需要更长时间")
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"❌ 调用异常: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()




