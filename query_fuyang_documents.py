#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
查询数据库中关于阜阳市的文件
"""

import sqlite3
import json
import os
from pathlib import Path
from typing import List, Dict, Any

def query_sqlite_database(db_path: str, search_term: str) -> List[Dict[str, Any]]:
    """查询SQLite数据库中包含搜索词的内容"""
    results = []
    
    if not os.path.exists(db_path):
        print(f"数据库文件不存在: {db_path}")
        return results
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # 使用Row工厂以字典形式返回结果
        cursor = conn.cursor()
        
        # 获取所有表名
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        
        print(f"\n正在查询数据库: {db_path}")
        print(f"找到 {len(tables)} 个表: {', '.join(tables)}")
        
        # 查询各个可能包含文档信息的表
        for table in tables:
            try:
                # 获取表结构
                cursor.execute(f"PRAGMA table_info({table})")
                columns = [row[1] for row in cursor.fetchall()]
                
                # 查找可能包含文本内容的列
                text_columns = []
                for col in columns:
                    # 查询该列的示例数据以判断是否可能包含搜索词
                    try:
                        cursor.execute(f"SELECT {col} FROM {table} WHERE {col} LIKE ? LIMIT 1", (f'%{search_term}%',))
                        if cursor.fetchone():
                            text_columns.append(col)
                    except:
                        pass
                
                if text_columns:
                    # 查询包含搜索词的所有记录
                    for col in text_columns:
                        try:
                            query = f"SELECT * FROM {table} WHERE {col} LIKE ?"
                            cursor.execute(query, (f'%{search_term}%',))
                            rows = cursor.fetchall()
                            
                            for row in rows:
                                result = {
                                    'database': db_path,
                                    'table': table,
                                    'column': col,
                                    'data': dict(row)
                                }
                                results.append(result)
                                print(f"\n✓ 在表 {table} 的列 {col} 中找到匹配:")
                                print(f"  记录: {dict(row)}")
                        except Exception as e:
                            print(f"  查询表 {table} 列 {col} 时出错: {e}")
            except Exception as e:
                print(f"  查询表 {table} 时出错: {e}")
        
        conn.close()
        
    except Exception as e:
        print(f"查询数据库 {db_path} 时出错: {e}")
    
    return results


def query_chromadb(search_term: str) -> List[Dict[str, Any]]:
    """查询ChromaDB向量数据库中的内容"""
    results = []
    
    try:
        import chromadb
        from chromadb.config import Settings
        
        # ChromaDB数据路径
        chroma_paths = [
            "/home/qwkj/drass/data/chromadb",
            "/home/qwkj/drass/chroma_data",
            "/home/qwkj/drass/services/main-app/data/chromadb"
        ]
        
        for chroma_path in chroma_paths:
            if not os.path.exists(chroma_path):
                continue
            
            try:
                client = chromadb.PersistentClient(path=chroma_path)
                collections = client.list_collections()
                
                print(f"\n正在查询ChromaDB: {chroma_path}")
                print(f"找到 {len(collections)} 个集合")
                
                for collection_info in collections:
                    collection_name = collection_info.name
                    collection = client.get_collection(name=collection_name)
                    
                    # 使用查询功能搜索包含搜索词的内容
                    # 注意: ChromaDB主要用于向量搜索，文本搜索可能需要获取所有数据
                    try:
                        # 尝试获取所有文档进行文本搜索
                        all_data = collection.get()
                        
                        if all_data and all_data['documents']:
                            for i, doc in enumerate(all_data['documents']):
                                if search_term in doc:
                                    result = {
                                        'database': 'ChromaDB',
                                        'collection': collection_name,
                                        'document_id': all_data['ids'][i] if all_data['ids'] else f'unknown_{i}',
                                        'content': doc,
                                        'metadata': all_data['metadatas'][i] if all_data['metadatas'] else {}
                                    }
                                    results.append(result)
                                    print(f"\n✓ 在集合 {collection_name} 中找到匹配:")
                                    print(f"  文档ID: {result['document_id']}")
                                    print(f"  内容片段: {doc[:200]}...")
                                    if result['metadata']:
                                        print(f"  元数据: {result['metadata']}")
                    except Exception as e:
                        print(f"  查询集合 {collection_name} 时出错: {e}")
                        
            except Exception as e:
                print(f"  访问ChromaDB {chroma_path} 时出错: {e}")
                
    except ImportError:
        print("\n未安装chromadb库，跳过ChromaDB查询")
    except Exception as e:
        print(f"\n查询ChromaDB时出错: {e}")
    
    return results


def main():
    """主函数"""
    search_term = "阜阳市"
    
    print("=" * 80)
    print(f"查询数据库中关于 '{search_term}' 的文件")
    print("=" * 80)
    
    all_results = []
    
    # 查询所有SQLite数据库
    db_files = [
        "/home/qwkj/drass/services/main-app/data/compliance.db",
        "/home/qwkj/drass/services/main-app/data/audit_logs.db",
        "/home/qwkj/drass/data/audit_logs.db"
    ]
    
    for db_file in db_files:
        results = query_sqlite_database(db_file, search_term)
        all_results.extend(results)
    
    # 查询ChromaDB
    chroma_results = query_chromadb(search_term)
    all_results.extend(chroma_results)
    
    # 查询文档服务存储的文档（如果文档服务使用文件系统存储）
    print("\n" + "=" * 80)
    print("查询文档服务存储的文档文件...")
    print("=" * 80)
    
    # 常见的文档存储路径
    doc_paths = [
        "/home/qwkj/drass/data/documents",
        "/home/qwkj/drass/services/main-app/data/documents",
        "/home/qwkj/drass/data/uploads"
    ]
    
    for doc_path in doc_paths:
        if os.path.exists(doc_path):
            print(f"\n搜索目录: {doc_path}")
            for root, dirs, files in os.walk(doc_path):
                for file in files:
                    if search_term in file:
                        file_path = os.path.join(root, file)
                        file_info = {
                            'type': 'file',
                            'path': file_path,
                            'name': file,
                            'size': os.path.getsize(file_path) if os.path.exists(file_path) else 0
                        }
                        all_results.append(file_info)
                        print(f"✓ 找到文件: {file_path}")
    
    # 总结
    print("\n" + "=" * 80)
    print("查询结果总结")
    print("=" * 80)
    print(f"共找到 {len(all_results)} 条相关记录")
    
    if all_results:
        print("\n详细信息:")
        for i, result in enumerate(all_results, 1):
            print(f"\n{i}. {result}")
    else:
        print("\n未找到包含 '阜阳市' 的文档或记录")
    
    # 保存结果到文件
    output_file = "/home/qwkj/drass/fuyang_query_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n结果已保存到: {output_file}")


if __name__ == "__main__":
    main()

