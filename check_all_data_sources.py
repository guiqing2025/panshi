#!/usr/bin/env python3
"""
检查所有可能的数据源
"""

import os
import sys
import json
from pathlib import Path

def check_all_data_sources():
    """检查所有可能的数据源"""
    
    print("🔍 检查所有可能的数据源...")
    
    test_doc_id = "f1ae6a5d-9260-4afd-8aee-cb6da5d164be"
    
    # 检查所有可能的存储位置
    storage_paths = [
        "/home/qwkj/drass/services/main-app/data/uploads",
        "/home/qwkj/drass/services/data/uploads",
        "/home/qwkj/drass/data/uploads",
        "/home/qwkj/drass/data",
        "/home/qwkj/drass/services/data",
        "/home/qwkj/drass/services/main-app/data"
    ]
    
    print(f"\n📂 检查存储位置:")
    for path in storage_paths:
        if Path(path).exists():
            print(f"   ✅ 存在: {path}")
            
            # 检查documents.json文件
            docs_file = Path(path) / "documents.json"
            if docs_file.exists():
                print(f"      📄 documents.json 存在")
                try:
                    with open(docs_file, 'r') as f:
                        data = json.load(f)
                        if test_doc_id in data:
                            print(f"      ⚠️ 在此文件中找到文档ID")
                            doc_data = data[test_doc_id]
                            print(f"         文件名: {doc_data.get('filename', 'Unknown')}")
                            print(f"         状态: {doc_data.get('status', 'Unknown')}")
                        else:
                            print(f"      ✅ 在此文件中没有找到文档ID")
                except Exception as e:
                    print(f"      ❌ 读取文件失败: {e}")
            else:
                print(f"      📄 documents.json 不存在")
                
            # 检查是否有其他JSON文件
            json_files = list(Path(path).rglob("*.json"))
            if json_files:
                print(f"      📄 找到 {len(json_files)} 个JSON文件")
                for json_file in json_files:
                    try:
                        with open(json_file, 'r') as f:
                            data = json.load(f)
                            if test_doc_id in str(data):
                                print(f"         ⚠️ 在 {json_file.name} 中找到文档ID")
                    except:
                        pass
        else:
            print(f"   ❌ 不存在: {path}")
    
    # 检查是否有其他可能的数据源
    print(f"\n🔍 检查其他可能的数据源:")
    
    # 检查是否有数据库文件
    db_files = list(Path("/home/qwkj/drass").rglob("*.db"))
    db_files.extend(list(Path("/home/qwkj/drass").rglob("*.sqlite")))
    db_files.extend(list(Path("/home/qwkj/drass").rglob("*.sqlite3")))
    
    if db_files:
        print(f"   📊 找到 {len(db_files)} 个数据库文件:")
        for db_file in db_files:
            print(f"      - {db_file}")
    
    # 检查是否有其他配置文件
    config_files = list(Path("/home/qwkj/drass").rglob("*.yaml"))
    config_files.extend(list(Path("/home/qwkj/drass").rglob("*.yml")))
    config_files.extend(list(Path("/home/qwkj/drass").rglob("*.toml")))
    config_files.extend(list(Path("/home/qwkj/drass").rglob("*.ini")))
    
    if config_files:
        print(f"   ⚙️ 找到 {len(config_files)} 个配置文件:")
        for config_file in config_files:
            print(f"      - {config_file}")
    
    # 检查是否有缓存文件
    cache_files = list(Path("/home/qwkj/drass").rglob("*cache*"))
    cache_files.extend(list(Path("/home/qwkj/drass").rglob("*tmp*")))
    
    if cache_files:
        print(f"   💾 找到 {len(cache_files)} 个缓存文件:")
        for cache_file in cache_files:
            print(f"      - {cache_file}")
    
    # 检查是否有日志文件
    log_files = list(Path("/home/qwkj/drass").rglob("*.log"))
    
    if log_files:
        print(f"   📝 找到 {len(log_files)} 个日志文件:")
        for log_file in log_files:
            print(f"      - {log_file}")
            # 检查日志文件中是否有相关信息
            try:
                with open(log_file, 'r') as f:
                    content = f.read()
                    if test_doc_id in content:
                        print(f"         ⚠️ 在日志中找到文档ID")
            except:
                pass

if __name__ == "__main__":
    check_all_data_sources()
