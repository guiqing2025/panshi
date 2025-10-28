#!/usr/bin/env python3
"""
DOCX文档分析和检索问题诊断脚本
"""

import sys
import os
import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.core.config import settings
from app.services.document_service import DocumentService
from app.services.vector_store import VectorStoreService
from app.services.rag_stage4_integration import RAGStage4IntegrationService

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DOCXIssueDiagnostic:
    """DOCX问题诊断器"""
    
    def __init__(self):
        self.document_service = DocumentService()
        self.vector_store_service = VectorStoreService()
        self.rag_service = RAGStage4IntegrationService()
        
    async def run_diagnosis(self):
        """运行完整诊断"""
        print("🔍 开始DOCX文档分析和检索问题诊断...")
        print("=" * 60)
        
        # 1. 检查文档上传状态
        await self.check_uploaded_documents()
        
        # 2. 检查向量存储状态
        await self.check_vector_store()
        
        # 3. 检查文档处理状态
        await self.check_document_processing()
        
        # 4. 测试RAG检索
        await self.test_rag_retrieval()
        
        # 5. 提供修复建议
        self.provide_fix_recommendations()
    
    async def check_uploaded_documents(self):
        """检查已上传的文档"""
        print("\n📁 1. 检查已上传的文档...")
        
        upload_dir = Path("/home/qwkj/drass/services/main-app/data/uploads")
        if not upload_dir.exists():
            print("   ❌ 上传目录不存在")
            return
        
        # 查找所有文档
        all_files = list(upload_dir.rglob("*"))
        docx_files = [f for f in all_files if f.suffix.lower() == '.docx']
        
        print(f"   📊 总文件数: {len(all_files)}")
        print(f"   📄 DOCX文件数: {len(docx_files)}")
        
        if docx_files:
            print("   📋 DOCX文件列表:")
            for i, file_path in enumerate(docx_files, 1):
                file_size = file_path.stat().st_size / 1024 / 1024  # MB
                print(f"      {i}. {file_path.name} ({file_size:.2f} MB)")
        else:
            print("   ⚠️  未找到DOCX文件")
    
    async def check_vector_store(self):
        """检查向量存储状态"""
        print("\n🗄️ 2. 检查向量存储状态...")
        
        try:
            await self.vector_store_service.initialize()
            
            # 检查ChromaDB连接
            if hasattr(self.vector_store_service, 'vector_store') and self.vector_store_service.vector_store:
                print("   ✅ ChromaDB连接正常")
                
                # 检查集合中的文档数量
                try:
                    collection = self.vector_store_service.vector_store._client.get_collection(
                        name=self.vector_store_service.collection_name
                    )
                    count = collection.count()
                    print(f"   📊 向量存储中的文档数量: {count}")
                    
                    if count > 0:
                        # 获取一些样本数据
                        results = collection.get(limit=3)
                        print("   📋 样本文档:")
                        for i, doc_id in enumerate(results['ids'][:3], 1):
                            metadata = results['metadatas'][i-1] if results['metadatas'] else {}
                            print(f"      {i}. ID: {doc_id}, 文件名: {metadata.get('filename', 'Unknown')}")
                    else:
                        print("   ⚠️  向量存储为空")
                        
                except Exception as e:
                    print(f"   ❌ 无法访问向量存储集合: {e}")
            else:
                print("   ❌ ChromaDB连接失败")
                
        except Exception as e:
            print(f"   ❌ 向量存储初始化失败: {e}")
    
    async def check_document_processing(self):
        """检查文档处理状态"""
        print("\n⚙️ 3. 检查文档处理状态...")
        
        try:
            await self.document_service.initialize()
            
            # 检查文档服务中的文档
            documents = list(self.document_service.documents.values())
            docx_docs = [doc for doc in documents if doc.file_type.value == 'docx']
            
            print(f"   📊 文档服务中的文档总数: {len(documents)}")
            print(f"   📄 DOCX文档数: {len(docx_docs)}")
            
            if docx_docs:
                print("   📋 DOCX文档详情:")
                for i, doc in enumerate(docx_docs, 1):
                    print(f"      {i}. {doc.filename}")
                    print(f"         状态: {doc.status}")
                    print(f"         文本长度: {len(doc.extracted_text) if doc.extracted_text else 0} 字符")
                    print(f"         向量ID: {len(doc.vector_ids) if doc.vector_ids else 0} 个")
            else:
                print("   ⚠️  文档服务中未找到DOCX文档")
                
        except Exception as e:
            print(f"   ❌ 文档服务检查失败: {e}")
    
    async def test_rag_retrieval(self):
        """测试RAG检索功能"""
        print("\n🔍 4. 测试RAG检索功能...")
        
        test_queries = [
            "综合金融服务平台",
            "系统情况说明",
            "数据合规",
            "金融服务"
        ]
        
        try:
            await self.rag_service.initialize()
            
            for query in test_queries:
                print(f"\n   🔍 测试查询: '{query}'")
                
                try:
                    result = await self.rag_service.process_query(query, user_id="test-user-id")
                    
                    if result.success:
                        print(f"      ✅ 查询成功")
                        print(f"      📊 使用RAG: {result.used_rag}")
                        print(f"      ⏱️  处理时间: {result.processing_time:.2f}秒")
                        print(f"      📝 响应长度: {len(result.response)} 字符")
                        
                        if result.used_rag and result.metadata.get('retrieved_docs'):
                            print(f"      📚 检索到文档: {len(result.metadata['retrieved_docs'])} 个")
                        else:
                            print(f"      ⚠️  未使用RAG检索")
                    else:
                        print(f"      ❌ 查询失败: {result.error}")
                        
                except Exception as e:
                    print(f"      ❌ 查询异常: {e}")
                    
        except Exception as e:
            print(f"   ❌ RAG服务初始化失败: {e}")
    
    def provide_fix_recommendations(self):
        """提供修复建议"""
        print("\n🔧 5. 修复建议...")
        print("=" * 60)
        
        print("""
基于诊断结果，可能的修复方案：

1. 📁 文档上传问题：
   - 检查前端上传功能是否正常
   - 验证文件是否成功保存到上传目录
   - 确认DOCX文件格式正确

2. ⚙️ 文档处理问题：
   - 检查文档处理服务是否正常运行
   - 验证DOCX文本提取功能
   - 确认文档分块和向量化流程

3. 🗄️ 向量存储问题：
   - 检查ChromaDB服务状态
   - 验证向量存储连接配置
   - 确认文档向量正确存储

4. 🔍 RAG检索问题：
   - 检查嵌入服务状态
   - 验证查询向量化功能
   - 确认相似度搜索配置

建议执行以下修复步骤：
1. 重新启动相关服务
2. 重新处理已上传的文档
3. 测试RAG检索功能
4. 验证端到端流程
        """)

async def main():
    """主函数"""
    diagnostic = DOCXIssueDiagnostic()
    await diagnostic.run_diagnosis()

if __name__ == "__main__":
    asyncio.run(main())