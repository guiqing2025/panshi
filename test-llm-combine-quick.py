#!/usr/bin/env python3
"""快速测试LLM合并模式（使用测试端点，无需认证）"""

import asyncio
import httpx
import json
import time
import re

async def test_llm_combine():
    """测试LLM合并模式"""
    print("=" * 60)
    print("测试LLM合并模式")
    print("=" * 60)
    
    # 使用测试端点（无需认证）
    chat_url = "http://localhost:8888/api/v1/test/chat-simple"
    chat_data = {
        "message": "请简单介绍一下数据合规的基本概念，大约500字即可。",
        "use_rag": True
    }
    
    async with httpx.AsyncClient(timeout=600.0) as client:
        try:
            print("\n1. 测试合并模式...")
            print(f"   问题: {chat_data['message']}")
            print(f"   超时设置: 600秒（10分钟）")
            
            start_time = time.time()
            
            response = await client.post(
                chat_url,
                json=chat_data,
                headers={"Content-Type": "application/json"},
                timeout=600.0
            )
            
            elapsed_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                answer = result.get("response", "")
                answer_length = len(answer)
                
                print(f"\n✅ 请求成功！")
                print(f"   耗时: {elapsed_time:.2f} 秒")
                print(f"   回答长度: {answer_length} 字符")
                
                # 检查是否达到5000字
                if answer_length >= 5000:
                    print(f"   ✅ 回答长度达到要求（>=5000字）")
                else:
                    print(f"   ⚠️  回答长度不足5000字（当前: {answer_length}字）")
                
                # 检查是否包含emoji
                emoji_pattern = re.compile(
                    "["
                    "\U0001F600-\U0001F64F"
                    "\U0001F300-\U0001F5FF"
                    "\U0001F680-\U0001F6FF"
                    "\U0001F1E0-\U0001F1FF"
                    "\U00002702-\U000027B0"
                    "\U000024C2-\U0001F251"
                    "\U0001F900-\U0001F9FF"
                    "\U00002600-\U000026FF"
                    "\U00002700-\U000027BF"
                    "]+",
                    flags=re.UNICODE
                )
                if emoji_pattern.search(answer):
                    print(f"   ⚠️  回答中包含emoji")
                else:
                    print(f"   ✅ 回答中没有emoji")
                
                # 检查是否包含无效标记
                if answer.strip() in ["", "## 0", "###<>", "##", "###"]:
                    print(f"   ❌ 回答内容无效（可能是截断）")
                else:
                    print(f"   ✅ 回答内容有效")
                
                # 显示回答预览
                print(f"\n2. 回答预览（前500字符）:")
                print("-" * 60)
                print(answer[:500])
                print("-" * 60)
                
                # 检查优化信息
                if "optimization_info" in result:
                    opt_info = result["optimization_info"]
                    print(f"\n3. 优化信息:")
                    print(f"   已分析文档数: {opt_info.get('docs_analyzed', 0)}")
                    if "response_time" in opt_info:
                        print(f"   响应时间: {opt_info['response_time']:.2f} 秒")
                
            else:
                print(f"\n❌ 请求失败: {response.status_code}")
                print(response.text)
                
        except asyncio.TimeoutError:
            print(f"\n❌ 请求超时（超过600秒）")
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_llm_combine())
