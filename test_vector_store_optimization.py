#!/usr/bin/env python3
"""
测试向量存储优化
验证ChromaDB索引参数、相似度搜索和批量向量化功能
"""

import requests
import json
import time
from typing import List, Dict, Any
import sys
import os

class VectorStoreOptimizationTester:
    def __init__(self):
        self.chroma_url = "http://localhost:8005"
        self.embedding_url = "http://localhost:8010"
        self.api_key = "123456"
        self.collection_name = "test_compliance_docs"
    
    def test_chromadb_connection(self):
        """测试ChromaDB连接"""
        print("=" * 60)
        print("1. ChromaDB连接测试")
        print("=" * 60)
        
        try:
            # 测试心跳
            response = requests.get(f"{self.chroma_url}/api/v1/heartbeat", timeout=10)
            if response.status_code == 200:
                print("✅ ChromaDB服务连接正常")
                heartbeat_data = response.json()
                print(f"   心跳时间: {heartbeat_data.get('nanosecond heartbeat', 'N/A')}")
                return True
            else:
                print(f"❌ ChromaDB心跳失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ ChromaDB连接失败: {e}")
            return False
    
    def test_collection_operations(self):
        """测试集合操作"""
        print("\n2. ChromaDB集合操作测试")
        print("=" * 60)
        
        try:
            # 获取所有集合
            response = requests.get(f"{self.chroma_url}/api/v1/collections", timeout=10)
            if response.status_code == 200:
                collections = response.json()
                print(f"✅ 获取集合列表成功，共 {len(collections)} 个集合")
                
                # 检查目标集合是否存在并获取UUID
                target_collection = None
                for col in collections:
                    if col.get('name') == self.collection_name:
                        target_collection = col
                        break
                
                if target_collection:
                    print(f"✅ 目标集合 '{self.collection_name}' 已存在")
                    print(f"   集合UUID: {target_collection.get('id')}")
                    print(f"   元数据: {target_collection.get('metadata', {})}")
                    self.collection_id = target_collection.get('id')
                else:
                    print(f"⚠️ 目标集合 '{self.collection_name}' 不存在，将创建")
                    
                    # 创建集合
                    create_data = {
                        "name": self.collection_name,
                        "metadata": {
                            "hnsw:space": "cosine",
                            "hnsw:construction_ef": 200,
                            "description": "优化测试集合"
                        }
                    }
                    create_response = requests.post(
                        f"{self.chroma_url}/api/v1/collections",
                        json=create_data,
                        timeout=10
                    )
                    if create_response.status_code == 200:
                        new_collection = create_response.json()
                        print(f"✅ 成功创建集合 '{self.collection_name}'")
                        print(f"   集合UUID: {new_collection.get('id')}")
                        self.collection_id = new_collection.get('id')
                    else:
                        print(f"❌ 创建集合失败: {create_response.status_code}")
                        return False
                
                return True
            else:
                print(f"❌ 获取集合列表失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 集合操作失败: {e}")
            return False
    
    def test_embedding_generation(self, texts: List[str]):
        """测试向量生成"""
        print("\n3. 向量生成测试")
        print("=" * 60)
        
        try:
            payload = {
                "model": "Qwen3-Embedding-8B",
                "input": texts
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            start_time = time.time()
            response = requests.post(
                f"{self.embedding_url}/v1/embeddings",
                headers=headers,
                json=payload,
                timeout=30
            )
            end_time = time.time()
            
            if response.status_code == 200:
                data = response.json()
                embeddings = data["data"]
                print(f"✅ 成功生成 {len(embeddings)} 个向量")
                print(f"   向量维度: {len(embeddings[0]['embedding'])}")
                print(f"   生成时间: {end_time - start_time:.3f}秒")
                print(f"   处理速度: {len(texts)/(end_time - start_time):.2f}文本/秒")
                return [emb["embedding"] for emb in embeddings]
            else:
                print(f"❌ 向量生成失败: {response.status_code}")
                print(f"   错误信息: {response.text}")
                return None
        except Exception as e:
            print(f"❌ 向量生成异常: {e}")
            return None
    
    def test_batch_vectorization(self):
        """测试批量向量化"""
        print("\n4. 批量向量化测试")
        print("=" * 60)
        
        # 准备测试文档
        test_documents = [
            "数据合规管理是指组织在处理、存储、传输和使用数据时，必须遵守相关法律法规、行业标准和内部政策的过程。",
            "个人信息保护是数据合规管理的核心内容之一。根据《个人信息保护法》，个人信息是指以电子或者其他方式记录的与已识别或者可识别的自然人有关的各种信息。",
            "数据安全措施包括技术措施和管理措施。技术措施主要包括数据加密、访问控制、数据备份等。管理措施主要包括制度建设、人员培训、监督检查等。",
            "GDPR是欧盟的数据保护法规，要求组织在处理个人数据时必须遵守数据保护原则，包括合法性、公平性、透明性、目的限制、数据最小化、准确性、存储限制、完整性和保密性。",
            "数据分类是数据管理的基础工作，通常按照数据的敏感程度、重要性和用途进行分类，以便采取相应的保护措施。"
        ]
        
        # 生成向量
        embeddings = self.test_embedding_generation(test_documents)
        if not embeddings:
            return False
        
        # 准备数据插入
        documents = []
        metadatas = []
        ids = []
        
        for i, (doc, embedding) in enumerate(zip(test_documents, embeddings)):
            documents.append(doc)
            metadatas.append({
                "document_id": f"test_doc_{i+1}",
                "filename": f"test_document_{i+1}.txt",
                "file_type": "txt",
                "user_id": "test_user",
                "chunk_index": 0,
                "created_at": time.time()
            })
            ids.append(f"doc_{i+1}")
        
        # 插入数据到ChromaDB
        try:
            insert_data = {
                "documents": documents,
                "embeddings": embeddings,
                "metadatas": metadatas,
                "ids": ids
            }
            
            response = requests.post(
                f"{self.chroma_url}/api/v1/collections/{self.collection_id}/add",
                json=insert_data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 成功插入 {len(documents)} 个文档到向量存储")
                print(f"   插入的ID: {result.get('ids', [])}")
                return True
            else:
                print(f"❌ 插入数据失败: {response.status_code}")
                print(f"   错误信息: {response.text}")
                return False
        except Exception as e:
            print(f"❌ 批量向量化异常: {e}")
            return False
    
    def test_similarity_search(self):
        """测试相似度搜索"""
        print("\n5. 相似度搜索测试")
        print("=" * 60)
        
        # 测试查询
        test_queries = [
            "什么是数据合规管理？",
            "个人信息保护的要求",
            "数据安全措施有哪些？",
            "GDPR法规的主要内容"
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n测试查询 {i}: {query}")
            
            # 生成查询向量
            query_embeddings = self.test_embedding_generation([query])
            if not query_embeddings:
                continue
            
            query_embedding = query_embeddings[0]
            
            # 执行相似度搜索
            try:
                search_data = {
                    "query_embeddings": [query_embedding],
                    "n_results": 3,
                    "include": ["documents", "metadatas", "distances"]
                }
                
                start_time = time.time()
                response = requests.post(
                    f"{self.chroma_url}/api/v1/collections/{self.collection_id}/query",
                    json=search_data,
                    timeout=10
                )
                end_time = time.time()
                
                if response.status_code == 200:
                    result = response.json()
                    documents = result.get("documents", [[]])[0]
                    distances = result.get("distances", [[]])[0]
                    metadatas = result.get("metadatas", [[]])[0]
                    
                    print(f"✅ 搜索成功，找到 {len(documents)} 个相关文档")
                    print(f"   搜索时间: {end_time - start_time:.3f}秒")
                    
                    for j, (doc, distance, metadata) in enumerate(zip(documents, distances, metadatas)):
                        similarity = 1 - distance  # 转换为相似度
                        print(f"   结果 {j+1}: 相似度 {similarity:.3f}")
                        print(f"     文档: {doc[:100]}...")
                        print(f"     元数据: {metadata.get('filename', 'N/A')}")
                else:
                    print(f"❌ 搜索失败: {response.status_code}")
                    print(f"   错误信息: {response.text}")
            except Exception as e:
                print(f"❌ 搜索异常: {e}")
    
    def test_performance_metrics(self):
        """测试性能指标"""
        print("\n6. 性能指标测试")
        print("=" * 60)
        
        # 测试不同批量大小的性能
        batch_sizes = [1, 5, 10, 20]
        
        for batch_size in batch_sizes:
            print(f"\n测试批量大小: {batch_size}")
            
            # 生成测试文档
            test_texts = [f"测试文档 {i+1} 的内容，用于性能测试。" for i in range(batch_size)]
            
            # 测试向量生成性能
            start_time = time.time()
            embeddings = self.test_embedding_generation(test_texts)
            end_time = time.time()
            
            if embeddings:
                total_time = end_time - start_time
                throughput = batch_size / total_time
                print(f"   批量大小: {batch_size}")
                print(f"   总时间: {total_time:.3f}秒")
                print(f"   吞吐量: {throughput:.2f}文档/秒")
                print(f"   平均时间: {total_time/batch_size:.3f}秒/文档")
    
    def test_index_optimization(self):
        """测试索引优化"""
        print("\n7. 索引优化测试")
        print("=" * 60)
        
        try:
            # 获取集合信息
            response = requests.get(
                f"{self.chroma_url}/api/v1/collections/{self.collection_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                collection_info = response.json()
                metadata = collection_info.get("metadata", {})
                
                print("✅ 集合信息获取成功")
                print(f"   集合名称: {collection_info.get('name')}")
                print(f"   文档数量: {collection_info.get('count', 0)}")
                print(f"   索引配置:")
                print(f"     HNSW空间: {metadata.get('hnsw:space', 'N/A')}")
                print(f"     构建参数: {metadata.get('hnsw:construction_ef', 'N/A')}")
                print(f"     搜索参数: {metadata.get('hnsw:search_ef', 'N/A')}")
                
                # 检查优化配置
                if metadata.get('hnsw:space') == 'cosine':
                    print("✅ 使用余弦相似度，配置正确")
                else:
                    print("⚠️ 未使用余弦相似度，建议优化")
                
                return True
            else:
                print(f"❌ 获取集合信息失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 索引优化测试异常: {e}")
            return False

def main():
    print("向量存储优化测试")
    print("=" * 60)
    
    tester = VectorStoreOptimizationTester()
    
    try:
        # 运行所有测试
        tests = [
            ("ChromaDB连接", tester.test_chromadb_connection),
            ("集合操作", tester.test_collection_operations),
            ("批量向量化", tester.test_batch_vectorization),
            ("相似度搜索", tester.test_similarity_search),
            ("性能指标", tester.test_performance_metrics),
            ("索引优化", tester.test_index_optimization)
        ]
        
        passed = 0
        for test_name, test_func in tests:
            try:
                if test_func():
                    passed += 1
            except Exception as e:
                print(f"❌ {test_name}测试异常: {e}")
        
        print("\n" + "=" * 60)
        print("测试总结")
        print("=" * 60)
        print(f"通过测试: {passed}/{len(tests)} ({passed/len(tests)*100:.1f}%)")
        
        if passed == len(tests):
            print("🎉 所有测试通过！向量存储优化验证成功。")
        else:
            print("⚠️ 部分测试失败，需要检查向量存储配置。")
        
    except Exception as e:
        print(f"\n❌ 测试执行失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
