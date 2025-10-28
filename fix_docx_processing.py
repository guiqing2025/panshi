#!/usr/bin/env python3
"""
修复DOCX文档处理问题
"""

import sys
import os
import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any
import uuid

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.core.config import settings
from app.services.document_service import DocumentService
from app.services.vector_store import VectorStoreService
from app.models.document import Document, DocumentType, DocumentStatus, DocumentProcessingRequest

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DOCXProcessor:
    """DOCX文档处理器"""
    
    def __init__(self):
        self.document_service = DocumentService()
        self.vector_store_service = VectorStoreService()
        
    async def fix_docx_processing(self):
        """修复DOCX文档处理"""
        print("🔧 开始修复DOCX文档处理...")
        print("=" * 60)
        
        # 1. 初始化服务
        await self.initialize_services()
        
        # 2. 查找待处理的DOCX文档
        pending_docs = await self.find_pending_docx_documents()
        
        if not pending_docs:
            print("❌ 未找到待处理的DOCX文档")
            return
        
        # 3. 处理每个DOCX文档
        for doc in pending_docs:
            await self.process_docx_document(doc)
        
        # 4. 验证处理结果
        await self.verify_processing_results()
    
    async def initialize_services(self):
        """初始化服务"""
        print("\n🚀 初始化服务...")
        
        try:
            await self.document_service.initialize()
            print("   ✅ 文档服务初始化成功")
        except Exception as e:
            print(f"   ❌ 文档服务初始化失败: {e}")
            raise
        
        try:
            await self.vector_store_service.initialize()
            print("   ✅ 向量存储服务初始化成功")
        except Exception as e:
            print(f"   ❌ 向量存储服务初始化失败: {e}")
            raise
    
    async def find_pending_docx_documents(self) -> List[Document]:
        """查找待处理的DOCX文档"""
        print("\n📋 查找待处理的DOCX文档...")
        
        pending_docs = []
        for doc in self.document_service.documents.values():
            if (doc.file_type == DocumentType.DOCX and 
                doc.status == DocumentStatus.PENDING):
                pending_docs.append(doc)
                print(f"   📄 找到待处理文档: {doc.filename}")
        
        print(f"   📊 共找到 {len(pending_docs)} 个待处理的DOCX文档")
        return pending_docs
    
    async def process_docx_document(self, doc: Document):
        """处理单个DOCX文档"""
        print(f"\n⚙️ 处理文档: {doc.filename}")
        
        try:
            # 创建处理请求
            processing_request = DocumentProcessingRequest(
                chunk_size=1000,
                chunk_overlap=200,
                enable_reranking=True,
                max_chunks=10
            )
            
            # 处理文档
            result = await self.document_service.process_document(
                user_id=doc.user_id,
                document_id=doc.id,
                processing_request=processing_request
            )
            
            if result.status == DocumentStatus.COMPLETED:
                print(f"   ✅ 文档处理成功")
                print(f"   📊 提取文本长度: {len(result.extracted_text) if result.extracted_text else 0} 字符")
                print(f"   📊 向量ID数量: {len(result.vector_ids) if result.vector_ids else 0} 个")
                print(f"   📊 文档状态: {result.status}")
            else:
                print(f"   ❌ 文档处理失败: 状态={result.status}")
                
        except Exception as e:
            print(f"   ❌ 处理文档异常: {e}")
            logger.error(f"处理文档 {doc.filename} 时发生异常: {e}", exc_info=True)
    
    async def verify_processing_results(self):
        """验证处理结果"""
        print("\n🔍 验证处理结果...")
        
        # 检查文档状态
        processed_docs = []
        for doc in self.document_service.documents.values():
            if (doc.file_type == DocumentType.DOCX and 
                doc.status == DocumentStatus.COMPLETED):
                processed_docs.append(doc)
        
        print(f"   📊 已处理的DOCX文档: {len(processed_docs)} 个")
        
        for doc in processed_docs:
            print(f"   📄 {doc.filename}:")
            print(f"      状态: {doc.status}")
            print(f"      文本长度: {len(doc.extracted_text) if doc.extracted_text else 0} 字符")
            print(f"      向量ID: {len(doc.vector_ids) if doc.vector_ids else 0} 个")
        
        # 测试向量检索
        if processed_docs:
            print("\n🔍 测试向量检索...")
            try:
                test_query = "综合金融服务平台"
                results = await self.vector_store_service.search(test_query, k=3)
                
                print(f"   🔍 查询: '{test_query}'")
                print(f"   📊 检索结果: {len(results)} 个")
                
                for i, result in enumerate(results, 1):
                    metadata = result.metadata if hasattr(result, 'metadata') else {}
                    score = getattr(result, 'score', 0)
                    print(f"      {i}. {metadata.get('filename', 'Unknown')} (相似度: {score:.3f})")
                    
            except Exception as e:
                print(f"   ❌ 向量检索测试失败: {e}")

async def main():
    """主函数"""
    processor = DOCXProcessor()
    await processor.fix_docx_processing()

if __name__ == "__main__":
    asyncio.run(main())