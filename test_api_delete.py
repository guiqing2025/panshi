#!/usr/bin/env python3
"""
测试API删除功能
"""

import asyncio
import aiohttp
import json

async def test_api_delete():
    """测试API删除功能"""
    
    print("🧪 测试API删除功能...")
    
    # 获取token
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NTg1NDUyMjEsInN1YiI6InRlc3QtdXNlci1pZCIsInR5cGUiOiJhY2Nlc3MiLCJpYXQiOjE3NTg1NDM0MjEsImVtYWlsIjoidGVzdEBleGFtcGxlLmNvbSIsInJvbGUiOiJ1c2VyIiwiaXNfYWN0aXZlIjp0cnVlfQ.ehQjLTAJLU7DvzDMc4MMls3qdmlUuQR4wc8G1n7fuEU"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 要删除的文档ID
    test_doc_id = "f1ae6a5d-9260-4afd-8aee-cb6da5d164be"
    
    async with aiohttp.ClientSession() as session:
        # 1. 获取删除前的文档列表
        print(f"\n📋 删除前文档列表:")
        async with session.get("http://localhost:8888/api/v1/documents/", headers=headers) as response:
            if response.status == 200:
                docs_before = await response.json()
                print(f"   文档数量: {len(docs_before)}")
                for doc in docs_before:
                    if doc['id'] == test_doc_id:
                        print(f"   ✅ 找到要删除的文档: {doc['name']}")
                        break
                else:
                    print(f"   ❌ 没有找到要删除的文档")
            else:
                print(f"   ❌ 获取文档列表失败: {response.status}")
                return
        
        # 2. 执行删除操作
        print(f"\n🗑️ 执行删除操作...")
        async with session.delete(f"http://localhost:8888/api/v1/documents/{test_doc_id}", headers=headers) as response:
            if response.status == 200:
                result = await response.json()
                print(f"   ✅ 删除成功: {result}")
            elif response.status == 404:
                print(f"   ❌ 文档未找到")
            else:
                print(f"   ❌ 删除失败: {response.status}")
                error_text = await response.text()
                print(f"   错误信息: {error_text}")
        
        # 3. 等待一段时间
        print(f"\n⏳ 等待3秒...")
        await asyncio.sleep(3)
        
        # 4. 获取删除后的文档列表
        print(f"\n📋 删除后文档列表:")
        async with session.get("http://localhost:8888/api/v1/documents/", headers=headers) as response:
            if response.status == 200:
                docs_after = await response.json()
                print(f"   文档数量: {len(docs_after)}")
                
                # 检查文档是否还存在
                doc_exists = False
                for doc in docs_after:
                    if doc['id'] == test_doc_id:
                        print(f"   ⚠️ 文档仍然存在: {doc['name']}")
                        print(f"   文档状态: {doc['status']}")
                        doc_exists = True
                        break
                
                if not doc_exists:
                    print(f"   ✅ 文档已成功删除")
                
                # 比较文档数量
                if len(docs_after) < len(docs_before):
                    print(f"   ✅ 文档数量减少: {len(docs_before)} -> {len(docs_after)}")
                elif len(docs_after) == len(docs_before):
                    print(f"   ⚠️ 文档数量没有变化")
                else:
                    print(f"   ❌ 文档数量增加了")
                    
            else:
                print(f"   ❌ 获取文档列表失败: {response.status}")
        
        # 5. 再次等待并检查
        print(f"\n⏳ 再次等待5秒...")
        await asyncio.sleep(5)
        
        # 6. 最终检查
        print(f"\n📋 最终检查:")
        async with session.get("http://localhost:8888/api/v1/documents/", headers=headers) as response:
            if response.status == 200:
                docs_final = await response.json()
                print(f"   文档数量: {len(docs_final)}")
                
                # 检查文档是否重新出现
                doc_reappeared = False
                for doc in docs_final:
                    if doc['id'] == test_doc_id:
                        print(f"   ⚠️ 文档重新出现: {doc['name']}")
                        print(f"   文档状态: {doc['status']}")
                        doc_reappeared = True
                        break
                
                if not doc_reappeared:
                    print(f"   ✅ 文档没有重新出现")

if __name__ == "__main__":
    asyncio.run(test_api_delete())
