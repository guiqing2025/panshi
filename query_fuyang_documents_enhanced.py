#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版查询数据库中关于阜阳市的文件
检查文档服务的JSON文件、实际文档内容等
"""

import sqlite3
import json
import os
from pathlib import Path
from typing import List, Dict, Any
import re

def search_in_text_file(file_path: str, search_term: str) -> List[Dict[str, Any]]:
    """在文本文件中搜索关键词"""
    results = []
    try:
        # 尝试以文本方式读取
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            if search_term in content:
                # 查找所有匹配的位置
                matches = []
                for match in re.finditer(re.escape(search_term), content):
                    start = max(0, match.start() - 100)
                    end = min(len(content), match.end() + 100)
                    context = content[start:end]
                    matches.append({
                        'position': match.start(),
                        'context': context
                    })
                
                results.append({
                    'file': file_path,
                    'type': 'text_file',
                    'matches_count': len(matches),
                    'matches': matches
                })
    except Exception as e:
        pass
    return results

def search_in_json_file(file_path: str, search_term: str) -> List[Dict[str, Any]]:
    """在JSON文件中搜索关键词"""
    results = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
            # 递归搜索JSON中的所有值
            def search_json_value(obj, path=""):
                matches = []
                if isinstance(obj, dict):
                    for key, value in obj.items():
                        current_path = f"{path}.{key}" if path else key
                        if isinstance(value, (str, int, float)):
                            if search_term in str(value):
                                matches.append({
                                    'path': current_path,
                                    'value': str(value)[:200]  # 限制长度
                                })
                        else:
                            matches.extend(search_json_value(value, current_path))
                elif isinstance(obj, list):
                    for i, item in enumerate(obj):
                        current_path = f"{path}[{i}]"
                        matches.extend(search_json_value(item, current_path))
                elif isinstance(obj, (str, int, float)):
                    if search_term in str(obj):
                        matches.append({
                            'path': path,
                            'value': str(obj)[:200]
                        })
                return matches
            
            matches = search_json_value(data)
            if matches:
                results.append({
                    'file': file_path,
                    'type': 'json_file',
                    'matches_count': len(matches),
                    'matches': matches,
                    'data': data
                })
    except Exception as e:
        pass
    return results

def query_chromadb_detailed(search_term: str) -> List[Dict[str, Any]]:
    """详细查询ChromaDB"""
    results = []
    
    try:
        import chromadb
        from chromadb.config import Settings
        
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
                
                print(f"\n正在详细查询ChromaDB: {chroma_path}")
                
                for collection_info in collections:
                    collection_name = collection_info.name
                    collection = client.get_collection(name=collection_name)
                    
                    try:
                        # 获取所有数据
                        all_data = collection.get()
                        
                        if all_data:
                            # 检查documents
                            if all_data.get('documents'):
                                for i, doc in enumerate(all_data['documents']):
                                    if search_term in doc:
                                        result = {
                                            'database': 'ChromaDB',
                                            'collection': collection_name,
                                            'document_id': all_data['ids'][i] if all_data.get('ids') else f'unknown_{i}',
                                            'content_preview': doc[:500] + '...' if len(doc) > 500 else doc,
                                            'metadata': all_data['metadatas'][i] if all_data.get('metadatas') else {},
                                            'full_content_length': len(doc)
                                        }
                                        results.append(result)
                                        print(f"\n✓ 在集合 {collection_name} 中找到匹配:")
                                        print(f"  文档ID: {result['document_id']}")
                                        print(f"  内容预览: {result['content_preview'][:200]}...")
                            
                            # 检查metadatas
                            if all_data.get('metadatas'):
                                for i, metadata in enumerate(all_data['metadatas']):
                                    metadata_str = json.dumps(metadata, ensure_ascii=False)
                                    if search_term in metadata_str:
                                        result = {
                                            'database': 'ChromaDB',
                                            'collection': collection_name,
                                            'document_id': all_data['ids'][i] if all_data.get('ids') else f'unknown_{i}',
                                            'match_type': 'metadata',
                                            'metadata': metadata
                                        }
                                        results.append(result)
                                        print(f"\n✓ 在集合 {collection_name} 的元数据中找到匹配:")
                                        print(f"  文档ID: {result['document_id']}")
                                        print(f"  元数据: {metadata}")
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
    print(f"增强版查询数据库中关于 '{search_term}' 的文件")
    print("=" * 80)
    
    all_results = []
    
    # 1. 查询文档服务的JSON文件
    print("\n" + "=" * 80)
    print("1. 查询文档服务的JSON存储文件...")
    print("=" * 80)
    
    json_files = [
        "/home/qwkj/drass/services/main-app/data/uploads/documents.json",
        "/home/qwkj/drass/data/uploads/documents.json",
        "/home/qwkj/drass/services/data/uploads/documents.json",
        "/home/qwkj/drass/data/documents.json"
    ]
    
    for json_file in json_files:
        if os.path.exists(json_file):
            print(f"\n检查JSON文件: {json_file}")
            results = search_in_json_file(json_file, search_term)
            if results:
                all_results.extend(results)
                for result in results:
                    print(f"✓ 在 {json_file} 中找到 {result['matches_count']} 处匹配")
                    for match in result['matches'][:5]:  # 只显示前5个
                        print(f"  路径: {match['path']}, 值: {match['value'][:100]}...")
            else:
                print(f"  未找到匹配")
    
    # 2. 查询SQLite数据库中的文本字段（包括JSON字段）
    print("\n" + "=" * 80)
    print("2. 查询SQLite数据库（包括JSON字段）...")
    print("=" * 80)
    
    db_files = [
        "/home/qwkj/drass/services/main-app/data/compliance.db",
        "/home/qwkj/drass/services/main-app/data/audit_logs.db",
        "/home/qwkj/drass/data/audit_logs.db"
    ]
    
    for db_file in db_files:
        if not os.path.exists(db_file):
            continue
        
        print(f"\n查询数据库: {db_file}")
        try:
            conn = sqlite3.connect(db_file)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]
            
            for table in tables:
                try:
                    # 获取所有列
                    cursor.execute(f"PRAGMA table_info({table})")
                    columns = [row[1] for row in cursor.fetchall()]
                    
                    # 查询所有记录，检查文本和JSON字段
                    for col in columns:
                        try:
                            # 对于可能包含文本的列，使用LIKE查询
                            query = f"SELECT * FROM {table} WHERE {col} LIKE ?"
                            cursor.execute(query, (f'%{search_term}%',))
                            rows = cursor.fetchall()
                            
                            if rows:
                                for row in rows:
                                    result = {
                                        'database': db_file,
                                        'table': table,
                                        'column': col,
                                        'record': dict(row)
                                    }
                                    all_results.append(result)
                                    print(f"\n✓ 在表 {table} 的列 {col} 中找到匹配:")
                                    # 只显示关键字段
                                    key_fields = ['id', 'name', 'title', 'description', 'content', 'metadata', 'analysis_summary']
                                    displayed = {k: v for k, v in dict(row).items() if k in key_fields}
                                    if displayed:
                                        print(f"  关键字段: {displayed}")
                                    else:
                                        print(f"  记录: {dict(row)}")
                        except:
                            pass
                except Exception as e:
                    pass
            
            conn.close()
        except Exception as e:
            print(f"  查询数据库时出错: {e}")
    
    # 3. 查询ChromaDB（详细版）
    print("\n" + "=" * 80)
    print("3. 详细查询ChromaDB...")
    print("=" * 80)
    chroma_results = query_chromadb_detailed(search_term)
    all_results.extend(chroma_results)
    
    # 4. 搜索实际文档文件内容
    print("\n" + "=" * 80)
    print("4. 搜索实际文档文件内容...")
    print("=" * 80)
    
    doc_paths = [
        "/home/qwkj/drass/data/documents",
        "/home/qwkj/drass/services/main-app/data/documents",
        "/home/qwkj/drass/data/uploads",
        "/home/qwkj/drass/services/main-app/data/uploads"
    ]
    
    # 支持的文本文件扩展名
    text_extensions = ['.txt', '.md', '.json', '.csv', '.log', '.py', '.sh', '.yaml', '.yml']
    
    for doc_path in doc_paths:
        if not os.path.exists(doc_path):
            continue
        
        print(f"\n搜索目录: {doc_path}")
        file_count = 0
        for root, dirs, files in os.walk(doc_path):
            for file in files:
                file_path = os.path.join(root, file)
                
                # 检查文件名
                if search_term in file:
                    all_results.append({
                        'type': 'filename_match',
                        'path': file_path
                    })
                    print(f"✓ 文件名包含: {file_path}")
                
                # 检查文本文件内容
                if any(file.endswith(ext) for ext in text_extensions):
                    results = search_in_text_file(file_path, search_term)
                    if results:
                        all_results.extend(results)
                        print(f"✓ 文件内容包含: {file_path}")
                        file_count += 1
                        if file_count >= 20:  # 限制输出数量
                            print("  ... (已限制输出)")
                            break
    
    # 总结
    print("\n" + "=" * 80)
    print("查询结果总结")
    print("=" * 80)
    print(f"共找到 {len(all_results)} 条相关记录")
    
    # 按类型分类
    by_type = {}
    for result in all_results:
        result_type = result.get('type', 'other')
        if result_type not in by_type:
            by_type[result_type] = []
        by_type[result_type].append(result)
    
    print("\n按类型分类:")
    for result_type, results in by_type.items():
        print(f"  {result_type}: {len(results)} 条")
    
    if all_results:
        print("\n详细信息已保存到输出文件")
    else:
        print("\n未找到包含 '阜阳市' 的文档或记录")
        print("\n提示：")
        print("  1. 检查文档是否已上传")
        print("  2. 检查文档内容中是否真的包含'阜阳市'")
        print("  3. 尝试搜索相关的其他关键词（如'阜阳'、'安徽'等）")
    
    # 保存结果到文件
    output_file = "/home/qwkj/drass/fuyang_query_results_enhanced.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n结果已保存到: {output_file}")


if __name__ == "__main__":
    main()

