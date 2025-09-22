#!/usr/bin/env python3
"""
重新处理已上传文档的向量化
"""

import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any
from app.core.config import settings
from app.services.vector_store_optimized import optimized_vector_store_service
from app.services.document_service import DocumentService
from app.services.llm_service_enhanced import unified_llm_service

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentReprocessor:
    """文档重新处理器"""
    
    def __init__(self):
        self.document_service = DocumentService()
        self.vector_store = None
        self.processed_count = 0
        self.failed_count = 0
    
    async def initialize(self):
        """初始化处理器"""
        print("🔧 初始化文档重新处理器...")
        
        # 初始化向量存储
        await optimized_vector_store_service.initialize()
        self.vector_store = optimized_vector_store_service.vector_store
        
        if not self.vector_store:
            raise Exception("向量存储初始化失败")
        
        print("✅ 文档重新处理器初始化完成")
    
    async def find_uploaded_documents(self) -> List[Path]:
        """查找已上传的文档"""
        print("🔍 查找已上传的文档...")
        
        upload_dir = Path("/home/qwkj/drass/services/main-app/data/uploads")
        documents = []
        
        # 查找所有文档文件
        for file_path in upload_dir.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in ['.pdf', '.docx', '.doc', '.txt', '.md']:
                documents.append(file_path)
        
        print(f"✅ 找到 {len(documents)} 个文档文件")
        return documents
    
    async def process_document(self, file_path: Path) -> bool:
        """处理单个文档"""
        try:
            print(f"   处理文档: {file_path.name}")
            
            # 读取文档内容
            content = await self._read_document_content(file_path)
            if not content:
                print(f"   ❌ 无法读取文档内容: {file_path.name}")
                return False
            
            # 分块处理
            chunks = await self._chunk_document(content, file_path.name)
            if not chunks:
                print(f"   ❌ 文档分块失败: {file_path.name}")
                return False
            
            # 向量化并存储
            success = await self._vectorize_and_store(chunks, file_path.name)
            if success:
                print(f"   ✅ 文档处理成功: {file_path.name} ({len(chunks)} 个块)")
                self.processed_count += 1
            else:
                print(f"   ❌ 文档向量化失败: {file_path.name}")
                self.failed_count += 1
            
            return success
            
        except Exception as e:
            print(f"   ❌ 处理文档异常: {file_path.name} - {e}")
            self.failed_count += 1
            return False
    
    async def _read_document_content(self, file_path: Path) -> str:
        """读取文档内容"""
        try:
            if file_path.suffix.lower() == '.txt' or file_path.suffix.lower() == '.md':
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                # 对于PDF、DOCX等文件，使用简单的文本提取
                # 这里可以集成更复杂的文档解析库
                with open(file_path, 'rb') as f:
                    content = f.read()
                    # 简单的文本提取（实际项目中应该使用专门的库）
                    return content.decode('utf-8', errors='ignore')
        except Exception as e:
            logger.error(f"读取文档失败: {e}")
            return ""
    
    async def _chunk_document(self, content: str, filename: str) -> List[Dict[str, Any]]:
        """文档分块"""
        try:
            # 简单的分块策略：按段落分割
            paragraphs = content.split('\n\n')
            chunks = []
            
            for i, paragraph in enumerate(paragraphs):
                if len(paragraph.strip()) > 50:  # 过滤太短的段落
                    chunks.append({
                        'content': paragraph.strip(),
                        'metadata': {
                            'source': filename,
                            'chunk_id': i,
                            'type': 'paragraph'
                        }
                    })
            
            return chunks
            
        except Exception as e:
            logger.error(f"文档分块失败: {e}")
            return []
    
    async def _vectorize_and_store(self, chunks: List[Dict[str, Any]], filename: str) -> bool:
        """向量化并存储文档块"""
        try:
            # 准备文档数据
            texts = [chunk['content'] for chunk in chunks]
            metadatas = [chunk['metadata'] for chunk in chunks]
            
            # 添加到向量存储
            ids = self.vector_store.add_texts(texts=texts, metadatas=metadatas)
            
            if ids:
                print(f"     存储了 {len(ids)} 个文档块")
                return True
            else:
                print(f"     存储失败")
                return False
                
        except Exception as e:
            logger.error(f"向量化存储失败: {e}")
            return False
    
    async def reprocess_all_documents(self):
        """重新处理所有文档"""
        print("🚀 开始重新处理所有文档...")
        
        # 查找文档
        documents = await self.find_uploaded_documents()
        
        if not documents:
            print("❌ 未找到需要处理的文档")
            return False
        
        # 处理每个文档
        for i, doc_path in enumerate(documents, 1):
            print(f"\n[{i}/{len(documents)}] 处理文档...")
            await self.process_document(doc_path)
        
        # 输出统计信息
        print(f"\n📊 处理完成统计:")
        print(f"   总文档数: {len(documents)}")
        print(f"   成功处理: {self.processed_count}")
        print(f"   处理失败: {self.failed_count}")
        print(f"   成功率: {self.processed_count/len(documents)*100:.1f}%")
        
        return self.processed_count > 0

async def main():
    """主函数"""
    print("🚀 开始重新处理文档向量化...")
    
    try:
        # 创建处理器
        processor = DocumentReprocessor()
        
        # 初始化
        await processor.initialize()
        
        # 重新处理文档
        success = await processor.reprocess_all_documents()
        
        if success:
            print("\n🎉 文档重新处理完成！")
            print("   现在可以测试RAG检索功能")
        else:
            print("\n❌ 文档重新处理失败")
            print("   需要检查文档格式或处理逻辑")
        
        return success
        
    except Exception as e:
        print(f"\n❌ 重新处理过程中出现异常: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)

