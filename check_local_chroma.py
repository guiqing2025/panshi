#!/usr/bin/env python3
"""
检查本地ChromaDB数据
"""

import os
import sqlite3
import sys

def check_chroma_database(db_path):
    """检查ChromaDB数据库"""
    
    print(f"\n🔍 检查数据库: {db_path}")
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"   表数量: {len(tables)}")
        
        for table in tables:
            table_name = table[0]
            print(f"   表: {table_name}")
            
            # 获取表结构
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            print(f"     列数: {len(columns)}")
            
            # 获取记录数
            cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
            count = cursor.fetchone()[0]
            print(f"     记录数: {count}")
            
            # 如果是集合表，显示集合信息
            if table_name == "collections":
                cursor.execute(f"SELECT id, name FROM {table_name};")
                collections = cursor.fetchall()
                for collection in collections:
                    print(f"       集合: {collection[1]} (ID: {collection[0]})")
            
            # 如果是嵌入表，显示嵌入信息
            if table_name == "embeddings":
                cursor.execute(f"SELECT collection_id, COUNT(*) FROM {table_name} GROUP BY collection_id;")
                embeddings = cursor.fetchall()
                for embedding in embeddings:
                    print(f"       集合 {embedding[0]}: {embedding[1]} 个嵌入")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 检查数据库失败: {e}")
        return False

def main():
    """主函数"""
    
    print("🚀 检查本地ChromaDB数据...")
    
    # 检查各个ChromaDB数据目录
    db_paths = [
        "/home/qwkj/drass/data/chroma/chroma.sqlite3",
        "/home/qwkj/drass/services/main-app/data/chroma/chroma.sqlite3",
        "/home/qwkj/drass/chroma_data/chroma.sqlite3"
    ]
    
    found_data = False
    
    for db_path in db_paths:
        if check_chroma_database(db_path):
            found_data = True
    
    if found_data:
        print("\n🎉 找到本地ChromaDB数据！")
        print("   需要将数据迁移到ChromaDB服务器")
    else:
        print("\n❌ 未找到有效的ChromaDB数据")
        print("   需要重新上传文档到向量存储")
    
    return found_data

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

