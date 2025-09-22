#!/usr/bin/env python3
"""
批量向量化功能脚本
优化文档向量化处理流程，支持批量文档处理和向量存储
"""

import asyncio
import logging
import json
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

import chromadb
from chromadb.config import Settings
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BatchVectorizationService:
    """批量向量化服务"""
    
    def __init__(self, 
                 host: str = "localhost",
                 port: int = 8005,
                 collection_name: str = "batch_processed_docs"):
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.client = None
        self.collection = None
        self.vector_store = None
        self.embeddings = None
        
    async def initialize(self):
        """初始化服务"""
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
                        "description": "批量处理的文档向量存储",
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
            
            logger.info("✅ 批量向量化服务初始化完成")
            
        except Exception as e:
            logger.error(f"❌ 服务初始化失败: {e}")
            raise
    
    async def process_document_batch(self, 
                                   documents: List[Dict[str, Any]],
                                   batch_size: int = 50,
                                   chunk_size: int = 1000,
                                   chunk_overlap: int = 100) -> Dict[str, Any]:
        """批量处理文档"""
        try:
            logger.info(f"📦 开始批量处理 {len(documents)} 个文档...")
            
            start_time = time.time()
            processed_docs = []
            failed_docs = []
            
            # 分批处理文档
            for i in range(0, len(documents), batch_size):
                batch = documents[i:i + batch_size]
                logger.info(f"   处理批次 {i//batch_size + 1}: {len(batch)} 个文档")
                
                batch_start = time.time()
                
                for doc in batch:
                    try:
                        # 处理单个文档
                        processed_doc = await self._process_single_document(
                            doc, chunk_size, chunk_overlap
                        )
                        processed_docs.append(processed_doc)
                        
                    except Exception as e:
                        logger.error(f"   文档处理失败: {doc.get('filename', 'unknown')}, 错误: {e}")
                        failed_docs.append({
                            "document": doc,
                            "error": str(e)
                        })
                
                batch_time = time.time() - batch_start
                logger.info(f"   批次处理时间: {batch_time:.3f}s")
            
            # 批量向量化
            logger.info("🔢 开始批量向量化...")
            vectorization_start = time.time()
            
            vectorization_results = await self._batch_vectorize(processed_docs)
            
            vectorization_time = time.time() - vectorization_start
            
            total_time = time.time() - start_time
            
            # 生成处理报告
            report = {
                "total_documents": len(documents),
                "processed_documents": len(processed_docs),
                "failed_documents": len(failed_docs),
                "total_chunks": sum(len(doc.get("chunks", [])) for doc in processed_docs),
                "processing_time": total_time,
                "vectorization_time": vectorization_time,
                "batch_size": batch_size,
                "chunk_size": chunk_size,
                "chunk_overlap": chunk_overlap,
                "success_rate": len(processed_docs) / len(documents) * 100,
                "failed_docs": failed_docs,
                "vectorization_results": vectorization_results
            }
            
            logger.info(f"✅ 批量处理完成")
            logger.info(f"   总文档数: {report['total_documents']}")
            logger.info(f"   成功处理: {report['processed_documents']}")
            logger.info(f"   失败处理: {report['failed_documents']}")
            logger.info(f"   总分块数: {report['total_chunks']}")
            logger.info(f"   处理时间: {report['processing_time']:.3f}s")
            logger.info(f"   向量化时间: {report['vectorization_time']:.3f}s")
            logger.info(f"   成功率: {report['success_rate']:.1f}%")
            
            return report
            
        except Exception as e:
            logger.error(f"❌ 批量处理失败: {e}")
            raise
    
    async def _process_single_document(self, 
                                     doc: Dict[str, Any],
                                     chunk_size: int,
                                     chunk_overlap: int) -> Dict[str, Any]:
        """处理单个文档"""
        try:
            # 简单的文档分块逻辑
            text = doc.get("text", "")
            if not text:
                raise ValueError("文档内容为空")
            
            # 按段落分块
            paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
            chunks = []
            
            for i, paragraph in enumerate(paragraphs):
                if len(paragraph) > chunk_size:
                    # 如果段落太长，进一步分割
                    words = paragraph.split()
                    for j in range(0, len(words), chunk_size - chunk_overlap):
                        chunk_words = words[j:j + chunk_size]
                        chunk_text = ' '.join(chunk_words)
                        chunks.append({
                            "content": chunk_text,
                            "chunk_id": f"{doc['document_id']}_chunk_{i}_{j}",
                            "start_index": j,
                            "end_index": j + len(chunk_words),
                            "metadata": {
                                "document_id": doc["document_id"],
                                "filename": doc.get("filename", ""),
                                "file_type": doc.get("file_type", ""),
                                "chunk_index": i,
                                "chunk_size": len(chunk_text),
                                "created_at": datetime.now().isoformat()
                            }
                        })
                else:
                    chunks.append({
                        "content": paragraph,
                        "chunk_id": f"{doc['document_id']}_chunk_{i}",
                        "start_index": 0,
                        "end_index": len(paragraph),
                        "metadata": {
                            "document_id": doc["document_id"],
                            "filename": doc.get("filename", ""),
                            "file_type": doc.get("file_type", ""),
                            "chunk_index": i,
                            "chunk_size": len(paragraph),
                            "created_at": datetime.now().isoformat()
                        }
                    })
            
            return {
                "document_id": doc["document_id"],
                "filename": doc.get("filename", ""),
                "file_type": doc.get("file_type", ""),
                "chunks": chunks,
                "total_chunks": len(chunks),
                "total_words": len(text.split()),
                "processed_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"单文档处理失败: {doc.get('filename', 'unknown')}, 错误: {e}")
            raise
    
    async def _batch_vectorize(self, processed_docs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """批量向量化"""
        try:
            all_chunks = []
            all_metadatas = []
            all_ids = []
            
            # 收集所有分块
            for doc in processed_docs:
                for chunk in doc["chunks"]:
                    all_chunks.append(chunk["content"])
                    all_metadatas.append(chunk["metadata"])
                    all_ids.append(chunk["chunk_id"])
            
            if not all_chunks:
                logger.warning("没有分块需要向量化")
                return {"vectorized_chunks": 0, "vectorization_time": 0}
            
            logger.info(f"   准备向量化 {len(all_chunks)} 个分块...")
            
            # 批量生成嵌入
            start_time = time.time()
            embeddings = self.embeddings.embed_documents(all_chunks)
            embedding_time = time.time() - start_time
            
            # 批量添加到向量存储
            start_time = time.time()
            self.collection.add(
                documents=all_chunks,
                metadatas=all_metadatas,
                ids=all_ids,
                embeddings=embeddings
            )
            storage_time = time.time() - start_time
            
            total_time = embedding_time + storage_time
            
            logger.info(f"   嵌入生成时间: {embedding_time:.3f}s")
            logger.info(f"   向量存储时间: {storage_time:.3f}s")
            logger.info(f"   总向量化时间: {total_time:.3f}s")
            logger.info(f"   平均每分块: {total_time/len(all_chunks):.3f}s")
            
            return {
                "vectorized_chunks": len(all_chunks),
                "embedding_time": embedding_time,
                "storage_time": storage_time,
                "total_vectorization_time": total_time,
                "avg_time_per_chunk": total_time / len(all_chunks)
            }
            
        except Exception as e:
            logger.error(f"❌ 批量向量化失败: {e}")
            raise
    
    async def test_batch_vectorization(self):
        """测试批量向量化功能"""
        try:
            logger.info("🧪 开始批量向量化测试...")
            
            # 创建测试文档
            test_documents = [
                {
                    "document_id": f"test_doc_{i}",
                    "filename": f"test_document_{i}.txt",
                    "file_type": "txt",
                    "text": f"""
                    这是测试文档 {i} 的内容。
                    
                    数据合规管理是企业信息化建设的重要组成部分。随着《数据安全法》和《个人信息保护法》的实施，
                    企业需要建立完善的数据合规管理体系。
                    
                    数据合规管理的主要内容包括：
                    1. 数据分类分级管理
                    2. 数据安全风险评估
                    3. 数据保护技术措施
                    4. 数据合规审计
                    
                    企业应当根据法律法规要求，制定相应的数据合规管理制度，确保数据处理活动的合法性。
                    同时，企业还需要定期进行数据合规检查，及时发现和整改合规风险。
                    
                    联系方式：
                    邮箱：compliance{i}@company.com
                    电话：400-123-{i:04d}
                    """
                }
                for i in range(1, 21)  # 创建20个测试文档
            ]
            
            # 测试不同批次大小
            batch_sizes = [5, 10, 20]
            results = []
            
            for batch_size in batch_sizes:
                logger.info(f"\n--- 测试批次大小: {batch_size} ---")
                
                # 处理文档
                report = await self.process_document_batch(
                    documents=test_documents,
                    batch_size=batch_size,
                    chunk_size=800,
                    chunk_overlap=100
                )
                
                results.append({
                    "batch_size": batch_size,
                    "report": report
                })
                
                # 清理测试数据
                logger.info("   清理测试数据...")
                test_ids = [f"test_doc_{i}_chunk_{j}" for i in range(1, 21) for j in range(10)]
                try:
                    self.collection.delete(ids=test_ids)
                except Exception as e:
                    logger.warning(f"   清理数据时出现警告: {e}")
            
            # 生成测试报告
            test_report = {
                "test_timestamp": datetime.now().isoformat(),
                "test_documents": len(test_documents),
                "batch_sizes_tested": batch_sizes,
                "results": results,
                "recommendations": self._generate_recommendations(results)
            }
            
            # 保存测试报告
            report_filename = f"batch_vectorization_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_filename, 'w', encoding='utf-8') as f:
                json.dump(test_report, f, ensure_ascii=False, indent=2)
            
            logger.info(f"✅ 批量向量化测试完成")
            logger.info(f"   测试报告已保存: {report_filename}")
            
            return test_report
            
        except Exception as e:
            logger.error(f"❌ 批量向量化测试失败: {e}")
            raise
    
    def _generate_recommendations(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成优化建议"""
        try:
            # 分析不同批次大小的性能
            performance_data = []
            for result in results:
                report = result["report"]
                performance_data.append({
                    "batch_size": result["batch_size"],
                    "processing_time": report["processing_time"],
                    "vectorization_time": report["vectorization_time"],
                    "success_rate": report["success_rate"],
                    "avg_time_per_doc": report["processing_time"] / report["total_documents"]
                })
            
            # 找到最优批次大小
            best_batch_size = min(performance_data, key=lambda x: x["avg_time_per_doc"])
            
            recommendations = {
                "optimal_batch_size": best_batch_size["batch_size"],
                "performance_analysis": performance_data,
                "recommendations": [
                    f"推荐批次大小: {best_batch_size['batch_size']}",
                    f"平均处理时间: {best_batch_size['avg_time_per_doc']:.3f}s/文档",
                    f"成功率: {best_batch_size['success_rate']:.1f}%",
                    "建议使用较小的批次大小以提高成功率",
                    "建议在向量化前进行文档预处理优化"
                ]
            }
            
            return recommendations
            
        except Exception as e:
            logger.error(f"生成建议失败: {e}")
            return {"error": str(e)}

async def main():
    """主函数"""
    try:
        service = BatchVectorizationService()
        await service.initialize()
        
        report = await service.test_batch_vectorization()
        
        print("\n🎉 批量向量化测试完成！")
        print(f"📊 测试文档数: {report['test_documents']}")
        print(f"🔧 测试批次大小: {report['batch_sizes_tested']}")
        
        # 显示推荐配置
        if "recommendations" in report:
            rec = report["recommendations"]
            print(f"💡 推荐批次大小: {rec['optimal_batch_size']}")
            print("📋 优化建议:")
            for suggestion in rec["recommendations"]:
                print(f"   - {suggestion}")
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
