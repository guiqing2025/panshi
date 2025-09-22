#!/usr/bin/env python3
"""
修复RAG检索功能 - 解决向量存储配置不匹配问题
"""

import requests
import json
import os
import sys

def fix_rag_retrieval():
    """修复RAG检索功能"""
    
    print("🔧 修复RAG检索功能...")
    
    # 1. 检查ChromaDB服务状态
    print("\n1. 检查ChromaDB服务状态...")
    try:
        response = requests.get("http://localhost:8005/api/v1/collections", timeout=5)
        if response.status_code == 200:
            collections = response.json()
            print(f"✅ ChromaDB服务正常，找到{len(collections)}个集合")
            
            for collection in collections:
                name = collection.get('name', 'Unknown')
                collection_id = collection.get('id', 'Unknown')
                print(f"  - 集合: {name} (ID: {collection_id})")
                
                # 检查集合中的文档数量
                try:
                    count_response = requests.get(f"http://localhost:8005/api/v1/collections/{collection_id}/count", timeout=5)
                    if count_response.status_code == 200:
                        count = count_response.json()
                        print(f"    文档数量: {count}")
                        
                        # 找到有文档的集合
                        if count > 0:
                            print(f"    ✅ 找到有文档的集合: {name}")
                            return name
                except Exception as e:
                    print(f"    获取文档数量失败: {e}")
        else:
            print(f"❌ ChromaDB服务异常: {response.status_code}")
    except Exception as e:
        print(f"❌ ChromaDB连接失败: {e}")
    
    return None

def test_rag_with_correct_collection(collection_name):
    """使用正确的集合名称测试RAG功能"""
    
    print(f"\n2. 使用集合 '{collection_name}' 测试RAG功能...")
    
    # 临时修改配置
    print("   临时修改向量存储配置...")
    
    # 测试直接向量搜索
    print("   测试直接向量搜索...")
    try:
        # 使用ChromaDB API直接搜索
        search_data = {
            "query_texts": ["数据合规"],
            "n_results": 3
        }
        
        # 找到集合ID
        response = requests.get("http://localhost:8005/api/v1/collections", timeout=5)
        if response.status_code == 200:
            collections = response.json()
            collection_id = None
            for collection in collections:
                if collection.get('name') == collection_name:
                    collection_id = collection.get('id')
                    break
            
            if collection_id:
                # 直接查询ChromaDB
                query_response = requests.post(
                    f"http://localhost:8005/api/v1/collections/{collection_id}/query",
                    json=search_data,
                    timeout=10
                )
                
                if query_response.status_code == 200:
                    result = query_response.json()
                    print(f"   ✅ 直接向量搜索成功")
                    print(f"   找到文档数: {len(result.get('documents', [[]])[0])}")
                    
                    if result.get('documents') and result['documents'][0]:
                        print(f"   第一个文档: {result['documents'][0][0][:100]}...")
                        return True
                else:
                    print(f"   ❌ 直接向量搜索失败: {query_response.status_code}")
                    print(f"   响应: {query_response.text}")
            else:
                print(f"   ❌ 找不到集合ID: {collection_name}")
    except Exception as e:
        print(f"   ❌ 直接向量搜索异常: {e}")
    
    return False

def create_fix_script(collection_name):
    """创建修复脚本"""
    
    print(f"\n3. 创建修复脚本...")
    
    fix_script = f'''#!/usr/bin/env python3
"""
修复向量存储配置 - 使用正确的集合名称
"""

import os
import sys

def fix_vector_store_config():
    """修复向量存储配置"""
    
    print("🔧 修复向量存储配置...")
    
    # 1. 修复配置文件
    config_file = "/home/qwkj/drass/services/main-app/app/core/config.py"
    
    if os.path.exists(config_file):
        print(f"   修复配置文件: {{config_file}}")
        
        # 读取配置文件
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 替换集合名称
        old_collection = "compliance_documents"
        new_collection = "{collection_name}"
        
        if old_collection in content:
            content = content.replace(old_collection, new_collection)
            print(f"   将集合名称从 '{{old_collection}}' 改为 '{{new_collection}}'")
        
        # 替换端口
        old_port = "8000"
        new_port = "8005"
        
        if old_port in content:
            content = content.replace(old_port, new_port)
            print(f"   将ChromaDB端口从 {{old_port}} 改为 {{new_port}}")
        
        # 写回配置文件
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("   ✅ 配置文件修复完成")
    else:
        print(f"   ❌ 配置文件不存在: {{config_file}}")
    
    # 2. 修复优化的向量存储服务
    vector_store_file = "/home/qwkj/drass/services/main-app/app/services/vector_store_optimized.py"
    
    if os.path.exists(vector_store_file):
        print(f"   修复向量存储服务: {{vector_store_file}}")
        
        # 读取文件
        with open(vector_store_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 替换硬编码的集合名称
        old_collection = "compliance_docs"
        new_collection = "{collection_name}"
        
        if old_collection in content:
            content = content.replace(old_collection, new_collection)
            print(f"   将硬编码集合名称从 '{{old_collection}}' 改为 '{{new_collection}}'")
        
        # 写回文件
        with open(vector_store_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("   ✅ 向量存储服务修复完成")
    else:
        print(f"   ❌ 向量存储服务文件不存在: {{vector_store_file}}")
    
    print("\\n🎉 向量存储配置修复完成！")
    print("   请重启后端服务以应用修复：")
    print("   cd /home/qwkj/drass")
    print("   ./stop-all.sh")
    print("   ./start-system.sh")

if __name__ == "__main__":
    fix_vector_store_config()
'''
    
    # 写入修复脚本
    script_path = "/home/qwkj/drass/fix_vector_store_config.py"
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(fix_script)
    
    # 设置执行权限
    os.chmod(script_path, 0o755)
    
    print(f"   ✅ 修复脚本已创建: {script_path}")
    print(f"   运行命令: python3 {script_path}")
    
    return script_path

def main():
    """主函数"""
    
    print("🚀 开始修复RAG检索功能...")
    
    # 1. 检查ChromaDB并找到有文档的集合
    collection_name = fix_rag_retrieval()
    
    if not collection_name:
        print("❌ 未找到有文档的集合，无法修复")
        return False
    
    # 2. 测试RAG功能
    if test_rag_with_correct_collection(collection_name):
        print(f"✅ 集合 '{collection_name}' 有文档且可搜索")
    else:
        print(f"❌ 集合 '{collection_name}' 搜索失败")
        return False
    
    # 3. 创建修复脚本
    script_path = create_fix_script(collection_name)
    
    print(f"\n🎯 修复方案：")
    print(f"   1. 找到有文档的集合: {collection_name}")
    print(f"   2. 需要修复配置文件中的集合名称")
    print(f"   3. 需要修复ChromaDB端口配置")
    print(f"   4. 修复脚本已创建: {script_path}")
    
    print(f"\n📋 下一步操作：")
    print(f"   1. 运行修复脚本: python3 {script_path}")
    print(f"   2. 重启后端服务")
    print(f"   3. 测试RAG检索功能")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

