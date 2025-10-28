#!/usr/bin/env python3
"""
直接修复DOCX文档处理问题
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

class DirectDOCXFixer:
    """直接修复DOCX文档"""
    
    def __init__(self):
        self.document_service = DocumentService()
        self.vector_store_service = VectorStoreService()
        
    async def fix_docx_directly(self):
        """直接修复DOCX文档"""
        print("🔧 直接修复DOCX文档...")
        print("=" * 60)
        
        # 1. 初始化服务
        await self.initialize_services()
        
        # 2. 找到DOCX文档
        docx_doc = None
        for doc in self.document_service.documents.values():
            if doc.file_type == DocumentType.DOCX:
                docx_doc = doc
                break
        
        if not docx_doc:
            print("❌ 未找到DOCX文档")
            return
        
        print(f"📄 找到DOCX文档: {docx_doc.filename}")
        print(f"   存储路径: {docx_doc.storage_path}")
        
        # 3. 构建正确的文件路径
        # 直接使用已知的绝对路径
        full_path = "/home/qwkj/drass/services/main-app/data/uploads/test-user-id/2025/10/26/217b38d2-9eb5-428b-af50-2b531af1b5ac.docx"
        
        print(f"   完整路径: {full_path}")
        
        # 4. 检查文件是否存在
        if not os.path.exists(full_path):
            print(f"❌ 文件不存在: {full_path}")
            return
        
        # 5. 直接处理DOCX文件
        await self.process_docx_file_directly(docx_doc, full_path)
    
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
    
    async def process_docx_file_directly(self, doc: Document, file_path: str):
        """直接处理DOCX文件"""
        print(f"\n⚙️ 直接处理DOCX文件: {file_path}")
        
        try:
            # 1. 提取DOCX文本内容
            print("   📖 提取DOCX文本内容...")
            text_content = await self.extract_docx_text(file_path)
            
            if not text_content:
                print("   ❌ 无法提取文本内容")
                return
            
            print(f"   ✅ 提取成功，文本长度: {len(text_content)} 字符")
            print(f"   📝 文本预览: {text_content[:200]}...")
            
            # 2. 更新文档对象
            print("   📝 更新文档对象...")
            doc.extracted_text = text_content
            doc.status = DocumentStatus.COMPLETED
            doc.word_count = len(text_content.split())
            doc.page_count = 1  # DOCX没有明确页数
            doc.language = "zh"  # 假设是中文文档
            
            # 3. 分块处理
            print("   ✂️ 分块处理...")
            chunks = await self.create_chunks(text_content, doc.filename)
            print(f"   ✅ 创建了 {len(chunks)} 个文档块")
            
            # 4. 向量化存储
            print("   🗄️ 向量化存储...")
            vector_ids = await self.vectorize_and_store_chunks(chunks, doc)
            doc.vector_ids = vector_ids
            print(f"   ✅ 存储了 {len(vector_ids)} 个向量")
            
            # 5. 保存文档状态
            print("   💾 保存文档状态...")
            await self.document_service._save_documents()
            print("   ✅ 文档状态已保存")
            
            print(f"\n🎉 DOCX文档处理完成!")
            print(f"   📄 文件名: {doc.filename}")
            print(f"   📊 文本长度: {len(doc.extracted_text)} 字符")
            print(f"   📊 文档块数: {len(chunks)} 个")
            print(f"   📊 向量数: {len(doc.vector_ids)} 个")
            print(f"   📊 文档状态: {doc.status}")
            
        except Exception as e:
            print(f"   ❌ 处理失败: {e}")
            logger.error(f"处理DOCX文件失败: {e}", exc_info=True)
    
    async def extract_docx_text(self, file_path: str) -> str:
        """提取DOCX文本内容"""
        try:
            import io
            from docx import Document as DocxDocument
            
            with open(file_path, 'rb') as f:
                docx_file = io.BytesIO(f.read())
                docx_doc = DocxDocument(docx_file)
                
                text_content = []
                for paragraph in docx_doc.paragraphs:
                    if paragraph.text.strip():
                        text_content.append(paragraph.text.strip())
                
                return "\n\n".join(text_content)
                
        except Exception as e:
            logger.error(f"提取DOCX文本失败: {e}")
            return ""
    
    async def create_chunks(self, text: str, filename: str) -> List[Dict[str, Any]]:
        """创建文档块"""
        chunk_size = 1000
        chunk_overlap = 200
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            # 尝试在句号处分割
            if end < len(text):
                last_period = chunk_text.rfind('。')
                if last_period > chunk_size // 2:  # 如果句号在合理位置
                    chunk_text = chunk_text[:last_period + 1]
                    end = start + last_period + 1
            
            chunk = {
                'content': chunk_text,
                'metadata': {
                    'filename': filename,
                    'chunk_index': len(chunks),
                    'start_pos': start,
                    'end_pos': end
                }
            }
            chunks.append(chunk)
            
            start = end - chunk_overlap
            if start >= len(text):
                break
        
        return chunks
    
    async def vectorize_and_store_chunks(self, chunks: List[Dict[str, Any]], doc: Document) -> List[str]:
        """向量化并存储文档块"""
        try:
            texts = [chunk['content'] for chunk in chunks]
            metadatas = [chunk['metadata'] for chunk in chunks]
            
            # 添加文档级别的元数据
            for metadata in metadatas:
                metadata.update({
                    'document_id': str(doc.id),
                    'filename': doc.filename,
                    'file_type': doc.file_type.value,
                    'user_id': doc.user_id,
                    'created_at': doc.created_at.isoformat()
                })
            
            # 生成唯一的ID
            ids = [f"{doc.id}_{i}" for i in range(len(chunks))]
            
            # 存储到向量数据库
            await self.vector_store_service.add_documents(
                texts=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            return ids
            
        except Exception as e:
            logger.error(f"向量化存储失败: {e}")
            return []

async def main():
    """主函数"""
    fixer = DirectDOCXFixer()
    await fixer.fix_docx_directly()

if __name__ == "__main__":
    asyncio.run(main())