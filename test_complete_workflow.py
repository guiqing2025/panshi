#!/usr/bin/env python3
"""
测试完整的DOCX处理工作流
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

class CompleteWorkflowTester:
    """完整工作流测试器"""
    
    def __init__(self):
        self.document_service = DocumentService()
        self.vector_store_service = VectorStoreService()
        
    async def test_complete_workflow(self):
        """测试完整工作流"""
        print("🧪 测试完整的DOCX处理工作流...")
        print("=" * 60)
        
        # 1. 初始化服务
        await self.initialize_services()
        
        # 2. 创建测试文档
        test_doc_path = await self.create_test_document()
        if not test_doc_path:
            return
        
        # 3. 上传文档
        doc_id = await self.upload_document(test_doc_path)
        if not doc_id:
            return
        
        # 4. 处理文档
        await self.process_document(doc_id)
        
        # 5. 测试检索
        await self.test_retrieval()
        
        # 6. 清理测试文件
        self.cleanup_test_files()
    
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
    
    async def create_test_document(self) -> str:
        """创建测试文档"""
        print("\n📄 创建测试文档...")
        
        try:
            from docx import Document
            
            # 创建新文档
            doc = Document()
            
            # 添加标题
            doc.add_heading('综合金融服务平台系统情况说明', 0)
            
            # 添加内容
            doc.add_heading('1. 系统概述', level=1)
            doc.add_paragraph('综合金融服务平台是一个集成了多种金融服务的综合性平台，旨在为用户提供一站式的金融服务解决方案。')
            
            doc.add_heading('2. 主要功能', level=1)
            doc.add_paragraph('平台主要包含以下功能模块：')
            doc.add_paragraph('• 账户管理：支持多账户统一管理', style='List Bullet')
            doc.add_paragraph('• 支付服务：提供安全便捷的支付功能', style='List Bullet')
            doc.add_paragraph('• 投资理财：提供多样化的投资理财产品', style='List Bullet')
            doc.add_paragraph('• 信贷服务：提供个人和企业信贷服务', style='List Bullet')
            doc.add_paragraph('• 保险服务：提供各类保险产品和服务', style='List Bullet')
            
            doc.add_heading('3. 技术架构', level=1)
            doc.add_paragraph('系统采用微服务架构，基于云原生技术构建，具有高可用、高并发、高扩展性的特点。')
            
            doc.add_heading('4. 安全措施', level=1)
            doc.add_paragraph('平台采用多层次安全防护措施，包括数据加密、身份认证、访问控制等，确保用户数据和资金安全。')
            
            doc.add_heading('5. 合规要求', level=1)
            doc.add_paragraph('平台严格遵守国家相关法律法规，包括《网络安全法》、《数据安全法》、《个人信息保护法》等，确保业务合规运营。')
            
            # 保存文档
            output_path = "/home/qwkj/drass/test_workflow_document.docx"
            doc.save(output_path)
            
            print(f"   ✅ 测试文档创建成功: {output_path}")
            print(f"   文件大小: {os.path.getsize(output_path)} 字节")
            
            return output_path
            
        except Exception as e:
            print(f"   ❌ 创建测试文档失败: {e}")
            return None
    
    async def upload_document(self, file_path: str) -> str:
        """上传文档"""
        print(f"\n📤 上传文档: {file_path}")
        
        try:
            with open(file_path, 'rb') as f:
                doc_response = await self.document_service.upload_document(
                    user_id="test-user-id",
                    file=f,
                    filename="test_workflow_document.docx",
                    content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    auto_process=False  # 手动处理
                )
            
            print(f"   ✅ 文档上传成功")
            print(f"   文档ID: {doc_response.id}")
            print(f"   文件名: {doc_response.filename}")
            print(f"   文件类型: {doc_response.file_type}")
            print(f"   文件大小: {doc_response.file_size} 字节")
            print(f"   状态: {doc_response.status}")
            
            return str(doc_response.id)
            
        except Exception as e:
            print(f"   ❌ 文档上传失败: {e}")
            return None
    
    async def process_document(self, doc_id: str):
        """处理文档"""
        print(f"\n⚙️ 处理文档: {doc_id}")
        
        try:
            # 创建处理请求
            processing_request = DocumentProcessingRequest(
                chunk_size=500,
                chunk_overlap=100,
                extract_metadata=True,
                extract_tables=True,
                language="zh"
            )
            
            # 处理文档
            result = await self.document_service.process_document(
                user_id="test-user-id",
                document_id=uuid.UUID(doc_id),
                processing_request=processing_request
            )
            
            print(f"   ✅ 文档处理完成")
            print(f"   状态: {result.status}")
            print(f"   提取文本长度: {len(result.extracted_text) if result.extracted_text else 0} 字符")
            print(f"   文档块数: {len(result.chunks)} 个")
            print(f"   向量ID数: {len(result.vector_ids)} 个")
            
            if result.extracted_text:
                print(f"   📝 文本预览: {result.extracted_text[:200]}...")
            
        except Exception as e:
            print(f"   ❌ 文档处理失败: {e}")
            logger.error(f"处理文档失败: {e}", exc_info=True)
    
    async def test_retrieval(self):
        """测试检索功能"""
        print(f"\n🔍 测试检索功能...")
        
        test_queries = [
            "综合金融服务平台",
            "系统概述",
            "主要功能",
            "技术架构",
            "安全措施",
            "合规要求"
        ]
        
        for query in test_queries:
            print(f"\n   🔍 查询: '{query}'")
            
            try:
                results = await self.vector_store_service.search(query, k=3)
                
                print(f"      📊 检索结果: {len(results)} 个")
                
                for i, result in enumerate(results, 1):
                    metadata = result.metadata if hasattr(result, 'metadata') else {}
                    score = getattr(result, 'score', 0)
                    content = result.page_content if hasattr(result, 'page_content') else str(result)
                    
                    print(f"         {i}. 文件名: {metadata.get('filename', 'Unknown')}")
                    print(f"            相似度: {score:.3f}")
                    print(f"            内容: {content[:100]}...")
                    
            except Exception as e:
                print(f"      ❌ 检索失败: {e}")
    
    def cleanup_test_files(self):
        """清理测试文件"""
        print(f"\n🧹 清理测试文件...")
        
        test_files = [
            "/home/qwkj/drass/test_workflow_document.docx"
        ]
        
        for file_path in test_files:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"   🗑️ 删除: {file_path}")

async def main():
    """主函数"""
    tester = CompleteWorkflowTester()
    await tester.test_complete_workflow()

if __name__ == "__main__":
    asyncio.run(main())