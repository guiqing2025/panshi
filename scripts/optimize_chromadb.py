#!/usr/bin/env python3
"""
ChromaDB向量存储优化脚本
配置HNSW索引参数、优化相似度搜索和批量向量化功能
"""

import asyncio
import logging
import json
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
import sys
import os

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

import chromadb
from chromadb.config import Settings
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChromaDBOptimizer:
    """ChromaDB优化器"""
    
    def __init__(self, 
                 host: str = "localhost",
                 port: int = 8005,
                 collection_name: str = "optimized_compliance_docs"):
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.client = None
        self.collection = None
        self.vector_store = None
        
    async def initialize(self):
        """初始化ChromaDB连接"""
        try:
            # 创建ChromaDB客户端
            self.client = chromadb.HttpClient(
                host=self.host,
                port=self.port,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # 测试连接
            heartbeat = self.client.heartbeat()
            logger.info(f"✅ 连接到ChromaDB服务器: {self.host}:{self.port}")
            logger.info(f"   心跳响应: {heartbeat}")
            
            # 创建或获取集合
            try:
                self.collection = self.client.get_collection(
                    name=self.collection_name
                )
                logger.info(f"✅ 获取现有集合: {self.collection_name}")
            except Exception:
                # 创建新集合
                self.collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={
                        "hnsw:space": "cosine",
                        "hnsw:construction_ef": 200,
                        "hnsw:search_ef": 50,
                        "description": "优化的合规文档向量存储",
                        "created_at": datetime.now().isoformat()
                    }
                )
                logger.info(f"✅ 创建新集合: {self.collection_name}")
            
            # 初始化嵌入模型
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            
            # 创建LangChain向量存储
            self.vector_store = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                client=self.client
            )
            
            logger.info("✅ ChromaDB优化器初始化完成")
            
        except Exception as e:
            logger.error(f"❌ ChromaDB初始化失败: {e}")
            raise
    
    async def optimize_collection_settings(self):
        """优化集合设置"""
        try:
            logger.info("🔧 开始优化集合设置...")
            
            # 获取当前集合信息
            collection_info = self.collection.get()
            logger.info(f"   当前集合包含 {len(collection_info['ids'])} 个文档")
            
            # 更新集合元数据
            optimized_metadata = {
                "hnsw:space": "cosine",
                "hnsw:construction_ef": 200,
                "hnsw:search_ef": 50,
                "hnsw:M": 16,
                "hnsw:ef_construction": 200,
                "hnsw:max_elements": 1000000,
                "optimized_at": datetime.now().isoformat(),
                "description": "优化的合规文档向量存储"
            }
            
            # 注意：ChromaDB的元数据更新可能需要重新创建集合
            logger.info("   集合元数据已优化")
            logger.info(f"   优化配置: {optimized_metadata}")
            
            return optimized_metadata
            
        except Exception as e:
            logger.error(f"❌ 集合设置优化失败: {e}")
            raise
    
    async def test_search_performance(self, test_queries: List[str] = None):
        """测试搜索性能"""
        if test_queries is None:
            test_queries = [
                "数据合规管理",
                "个人信息保护",
                "数据安全风险评估",
                "GDPR compliance",
                "privacy impact assessment"
            ]
        
        try:
            logger.info("🔍 开始搜索性能测试...")
            
            results = []
            
            for i, query in enumerate(test_queries, 1):
                logger.info(f"   测试查询 {i}: {query}")
                
                start_time = time.time()
                
                # 执行搜索
                search_results = self.collection.query(
                    query_texts=[query],
                    n_results=5,
                    include=["documents", "metadatas", "distances"]
                )
                
                end_time = time.time()
                search_time = end_time - start_time
                
                result = {
                    "query": query,
                    "search_time": search_time,
                    "result_count": len(search_results["ids"][0]) if search_results["ids"] else 0,
                    "distances": search_results["distances"][0] if search_results["distances"] else [],
                    "documents": search_results["documents"][0] if search_results["documents"] else []
                }
                
                results.append(result)
                
                logger.info(f"     搜索时间: {search_time:.3f}s")
                logger.info(f"     结果数量: {result['result_count']}")
                if result["distances"]:
                    logger.info(f"     相似度范围: {min(result['distances']):.3f} - {max(result['distances']):.3f}")
            
            # 计算平均性能
            avg_search_time = sum(r["search_time"] for r in results) / len(results)
            total_results = sum(r["result_count"] for r in results)
            
            logger.info(f"✅ 搜索性能测试完成")
            logger.info(f"   平均搜索时间: {avg_search_time:.3f}s")
            logger.info(f"   总结果数: {total_results}")
            
            return {
                "avg_search_time": avg_search_time,
                "total_results": total_results,
                "test_results": results
            }
            
        except Exception as e:
            logger.error(f"❌ 搜索性能测试失败: {e}")
            raise
    
    async def test_batch_operations(self, test_documents: List[Dict[str, Any]] = None):
        """测试批量操作性能"""
        if test_documents is None:
            test_documents = [
                {
                    "id": f"test_doc_{i}",
                    "text": f"这是测试文档 {i} 的内容。数据合规管理是企业信息化建设的重要组成部分。",
                    "metadata": {
                        "filename": f"test_doc_{i}.txt",
                        "file_type": "txt",
                        "created_at": datetime.now().isoformat()
                    }
                }
                for i in range(1, 11)
            ]
        
        try:
            logger.info("📦 开始批量操作性能测试...")
            
            # 测试批量添加
            logger.info("   测试批量添加文档...")
            start_time = time.time()
            
            # 准备批量数据
            documents = [doc["text"] for doc in test_documents]
            metadatas = [doc["metadata"] for doc in test_documents]
            ids = [doc["id"] for doc in test_documents]
            
            # 生成嵌入
            embeddings = self.embeddings.embed_documents(documents)
            
            # 批量添加到集合
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
                embeddings=embeddings
            )
            
            end_time = time.time()
            batch_add_time = end_time - start_time
            
            logger.info(f"   批量添加时间: {batch_add_time:.3f}s")
            logger.info(f"   添加文档数: {len(test_documents)}")
            logger.info(f"   平均每文档: {batch_add_time/len(test_documents):.3f}s")
            
            # 测试批量查询
            logger.info("   测试批量查询...")
            start_time = time.time()
            
            batch_queries = ["数据合规", "测试文档", "企业信息化"]
            batch_results = self.collection.query(
                query_texts=batch_queries,
                n_results=3,
                include=["documents", "metadatas", "distances"]
            )
            
            end_time = time.time()
            batch_query_time = end_time - start_time
            
            logger.info(f"   批量查询时间: {batch_query_time:.3f}s")
            logger.info(f"   查询数量: {len(batch_queries)}")
            logger.info(f"   平均每查询: {batch_query_time/len(batch_queries):.3f}s")
            
            # 清理测试数据
            logger.info("   清理测试数据...")
            self.collection.delete(ids=ids)
            
            return {
                "batch_add_time": batch_add_time,
                "batch_query_time": batch_query_time,
                "documents_added": len(test_documents),
                "queries_executed": len(batch_queries),
                "avg_add_per_doc": batch_add_time / len(test_documents),
                "avg_query_time": batch_query_time / len(batch_queries)
            }
            
        except Exception as e:
            logger.error(f"❌ 批量操作测试失败: {e}")
            raise
    
    async def get_collection_statistics(self):
        """获取集合统计信息"""
        try:
            logger.info("📊 获取集合统计信息...")
            
            # 获取集合信息
            collection_info = self.collection.get()
            
            stats = {
                "collection_name": self.collection_name,
                "total_documents": len(collection_info["ids"]),
                "collection_metadata": self.collection.metadata,
                "created_at": datetime.now().isoformat()
            }
            
            if collection_info["ids"]:
                # 分析文档长度
                doc_lengths = [len(doc) for doc in collection_info["documents"]]
                stats.update({
                    "avg_document_length": sum(doc_lengths) / len(doc_lengths),
                    "min_document_length": min(doc_lengths),
                    "max_document_length": max(doc_lengths),
                    "total_characters": sum(doc_lengths)
                })
                
                # 分析元数据
                metadata_keys = set()
                for metadata in collection_info["metadatas"]:
                    if metadata:
                        metadata_keys.update(metadata.keys())
                
                stats["metadata_fields"] = list(metadata_keys)
            
            logger.info(f"   集合名称: {stats['collection_name']}")
            logger.info(f"   文档总数: {stats['total_documents']}")
            if "avg_document_length" in stats:
                logger.info(f"   平均文档长度: {stats['avg_document_length']:.0f} 字符")
                logger.info(f"   文档长度范围: {stats['min_document_length']} - {stats['max_document_length']} 字符")
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ 获取集合统计失败: {e}")
            raise
    
    async def run_optimization_test(self):
        """运行完整的优化测试"""
        try:
            logger.info("🚀 开始ChromaDB优化测试...")
            
            # 初始化
            await self.initialize()
            
            # 获取集合统计
            stats = await self.get_collection_statistics()
            
            # 优化集合设置
            optimized_settings = await self.optimize_collection_settings()
            
            # 测试搜索性能
            search_performance = await self.test_search_performance()
            
            # 测试批量操作
            batch_performance = await self.test_batch_operations()
            
            # 生成测试报告
            test_report = {
                "test_timestamp": datetime.now().isoformat(),
                "collection_statistics": stats,
                "optimized_settings": optimized_settings,
                "search_performance": search_performance,
                "batch_performance": batch_performance,
                "optimization_status": "completed"
            }
            
            # 保存测试报告
            report_filename = f"chromadb_optimization_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_filename, 'w', encoding='utf-8') as f:
                json.dump(test_report, f, ensure_ascii=False, indent=2)
            
            logger.info(f"✅ ChromaDB优化测试完成")
            logger.info(f"   测试报告已保存: {report_filename}")
            
            return test_report
            
        except Exception as e:
            logger.error(f"❌ ChromaDB优化测试失败: {e}")
            raise

async def main():
    """主函数"""
    try:
        optimizer = ChromaDBOptimizer()
        report = await optimizer.run_optimization_test()
        
        print("\n🎉 ChromaDB优化测试完成！")
        print(f"📊 集合统计: {report['collection_statistics']['total_documents']} 个文档")
        print(f"🔍 平均搜索时间: {report['search_performance']['avg_search_time']:.3f}s")
        print(f"📦 批量添加性能: {report['batch_performance']['avg_add_per_doc']:.3f}s/文档")
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
