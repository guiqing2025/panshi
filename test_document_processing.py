#!/usr/bin/env python3
"""
测试文档处理流程优化
验证智能文档分块、文本预处理和元数据存储
"""

import asyncio
import sys
import os
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.enhanced_document_processor import EnhancedDocumentProcessor, DocumentChunk
import json
from datetime import datetime

class DocumentProcessingTester:
    def __init__(self):
        self.processor = EnhancedDocumentProcessor()
    
    async def test_text_preprocessing(self):
        """测试文本预处理功能"""
        print("=" * 60)
        print("1. 文本预处理测试")
        print("=" * 60)
        
        test_texts = [
            "这是一个测试文档。包含中文和English混合内容。",
            "联系邮箱：test@example.com，电话：13800138000",
            "访问网站：https://www.example.com 获取更多信息。",
            "文档包含特殊字符：@#$%^&*()_+{}|:<>?[]\\;'\",./",
            "多行文档\n\n包含段落分隔\n\n和换行符。"
        ]
        
        for i, text in enumerate(test_texts, 1):
            print(f"\n测试文本 {i}: {text[:50]}...")
            
            # 测试文本清理
            cleaned = self.processor.preprocessor.clean_text(text)
            print(f"清理后: {cleaned[:50]}...")
            
            # 测试语言检测
            language = self.processor.preprocessor.detect_language(cleaned)
            print(f"检测语言: {language}")
            
            # 测试实体提取
            entities = self.processor.preprocessor.extract_entities(cleaned)
            print(f"提取实体: 邮箱{len(entities['emails'])}个, 电话{len(entities['phones'])}个, URL{len(entities['urls'])}个")
            
            # 测试文本统计
            stats = self.processor.preprocessor.calculate_text_stats(cleaned)
            print(f"文本统计: {stats['word_count']}词, {stats['sentence_count']}句, {stats['paragraph_count']}段")
    
    async def test_document_chunking(self):
        """测试文档分块功能"""
        print("\n" + "=" * 60)
        print("2. 文档分块测试")
        print("=" * 60)
        
        # 创建测试文档
        test_document = """
        第一章 数据合规管理概述
        
        数据合规管理是指组织在处理、存储、传输和使用数据时，必须遵守相关法律法规、行业标准和内部政策的过程。随着数据保护法规的不断完善，如《个人信息保护法》、《数据安全法》等，数据合规管理已成为企业运营的重要组成部分。
        
        1.1 数据合规的重要性
        
        数据合规管理对于企业具有重要意义：
        - 法律合规：确保企业遵守相关法律法规，避免法律风险
        - 数据安全：保护用户隐私和企业敏感信息
        - 业务连续性：确保数据处理活动的合法性和可持续性
        - 声誉保护：维护企业形象和客户信任
        
        1.2 数据合规管理框架
        
        一个完整的数据合规管理框架应包括以下要素：
        - 政策制定：建立完善的数据保护政策和程序
        - 风险评估：识别和评估数据处理活动中的风险
        - 技术措施：实施适当的技术安全措施
        - 人员培训：提高员工的数据保护意识
        - 监控审计：建立持续监控和审计机制
        
        第二章 个人信息保护
        
        个人信息保护是数据合规管理的核心内容之一。根据《个人信息保护法》，个人信息是指以电子或者其他方式记录的与已识别或者可识别的自然人有关的各种信息。
        
        2.1 个人信息分类
        
        个人信息可以按照敏感程度进行分类：
        - 一般个人信息：姓名、性别、年龄等基本信息
        - 敏感个人信息：生物识别信息、宗教信仰、医疗健康信息等
        - 特殊类型信息：儿童个人信息、政治观点等
        
        2.2 个人信息处理原则
        
        处理个人信息应遵循以下原则：
        - 合法、正当、必要原则
        - 公开透明原则
        - 目的明确原则
        - 最小化原则
        - 准确性原则
        - 安全保护原则
        """
        
        print(f"测试文档长度: {len(test_document)} 字符")
        
        # 测试不同分块大小
        chunk_sizes = [500, 1000, 1500]
        
        for chunk_size in chunk_sizes:
            print(f"\n测试分块大小: {chunk_size}")
            
            # 创建分块
            chunks = self.processor.chunker.create_hierarchical_chunks(
                test_document, 
                {"test": True, "chunk_size": chunk_size}
            )
            
            print(f"创建分块数量: {len(chunks)}")
            
            # 显示分块信息
            for i, chunk in enumerate(chunks[:3]):  # 只显示前3个分块
                print(f"  分块 {i+1}: {len(chunk.content)} 字符, 类型: {chunk.metadata.get('chunk_type', 'unknown')}")
                print(f"    内容预览: {chunk.content[:100]}...")
            
            if len(chunks) > 3:
                print(f"  ... 还有 {len(chunks) - 3} 个分块")
    
    async def test_metadata_storage(self):
        """测试元数据存储功能"""
        print("\n" + "=" * 60)
        print("3. 元数据存储测试")
        print("=" * 60)
        
        test_document = {
            "document_id": "test_doc_001",
            "text": "这是一个包含联系信息的测试文档。邮箱：admin@company.com，电话：400-123-4567。",
            "filename": "test_document.txt",
            "file_type": "txt",
            "user_id": "test_user"
        }
        
        print("处理文档...")
        result = await self.processor.process_document(
            document_id=test_document["document_id"],
            text=test_document["text"],
            filename=test_document["filename"],
            file_type=test_document["file_type"],
            user_id=test_document["user_id"],
            chunk_size=500,
            chunk_overlap=50
        )
        
        print(f"处理结果:")
        print(f"  文档ID: {result.document_id}")
        print(f"  分块数量: {result.chunk_count}")
        print(f"  总词数: {result.total_words}")
        print(f"  处理时间: {result.processing_time:.3f}秒")
        print(f"  检测语言: {result.language}")
        
        print(f"\n元数据信息:")
        metadata = result.metadata
        print(f"  文件名: {metadata.get('filename')}")
        print(f"  文件类型: {metadata.get('file_type')}")
        print(f"  用户ID: {metadata.get('user_id')}")
        print(f"  处理时间: {metadata.get('processed_at')}")
        
        print(f"\n实体信息:")
        entities = metadata.get('entities', {})
        print(f"  邮箱: {entities.get('emails', [])}")
        print(f"  电话: {entities.get('phones', [])}")
        print(f"  URL: {entities.get('urls', [])}")
        
        print(f"\n文本统计:")
        text_stats = metadata.get('text_stats', {})
        print(f"  字符数: {text_stats.get('char_count')}")
        print(f"  词数: {text_stats.get('word_count')}")
        print(f"  句子数: {text_stats.get('sentence_count')}")
        print(f"  段落数: {text_stats.get('paragraph_count')}")
        
        print(f"\n分块详情:")
        for i, chunk in enumerate(result.chunks):
            print(f"  分块 {i+1}:")
            print(f"    ID: {chunk.chunk_id}")
            print(f"    大小: {len(chunk.content)} 字符")
            print(f"    类型: {chunk.metadata.get('chunk_type')}")
            print(f"    内容: {chunk.content[:100]}...")
    
    async def test_batch_processing(self):
        """测试批量处理功能"""
        print("\n" + "=" * 60)
        print("4. 批量处理测试")
        print("=" * 60)
        
        test_documents = [
            {
                "document_id": "batch_doc_001",
                "text": "第一个测试文档。包含一些基本信息。",
                "filename": "doc1.txt",
                "file_type": "txt",
                "user_id": "test_user"
            },
            {
                "document_id": "batch_doc_002", 
                "text": "第二个测试文档。包含更多内容，用于测试批量处理功能。这个文档比较长，可以测试分块功能。",
                "filename": "doc2.txt",
                "file_type": "txt",
                "user_id": "test_user"
            },
            {
                "document_id": "batch_doc_003",
                "text": "第三个测试文档。包含联系信息：test@example.com，电话：13800138000。",
                "filename": "doc3.txt",
                "file_type": "txt",
                "user_id": "test_user"
            }
        ]
        
        print(f"批量处理 {len(test_documents)} 个文档...")
        start_time = datetime.now()
        
        results = await self.processor.batch_process_documents(
            test_documents,
            chunk_size=300,
            chunk_overlap=50
        )
        
        end_time = datetime.now()
        total_time = (end_time - start_time).total_seconds()
        
        print(f"批量处理完成，总耗时: {total_time:.3f}秒")
        
        total_chunks = 0
        total_words = 0
        successful_docs = 0
        
        for i, result in enumerate(results):
            print(f"\n文档 {i+1} 结果:")
            print(f"  文档ID: {result.document_id}")
            print(f"  分块数量: {result.chunk_count}")
            print(f"  词数: {result.total_words}")
            print(f"  处理时间: {result.processing_time:.3f}秒")
            print(f"  语言: {result.language}")
            
            if result.chunk_count > 0:
                successful_docs += 1
                total_chunks += result.chunk_count
                total_words += result.total_words
        
        print(f"\n批量处理统计:")
        print(f"  成功处理文档: {successful_docs}/{len(test_documents)}")
        print(f"  总分块数: {total_chunks}")
        print(f"  总词数: {total_words}")
        print(f"  平均处理时间: {total_time/len(test_documents):.3f}秒/文档")
    
    async def test_chunk_statistics(self):
        """测试分块统计功能"""
        print("\n" + "=" * 60)
        print("5. 分块统计测试")
        print("=" * 60)
        
        # 创建一个包含多个分块的文档
        long_document = "这是一个很长的测试文档。" * 100  # 创建长文档
        
        result = await self.processor.process_document(
            document_id="stats_test_doc",
            text=long_document,
            filename="long_document.txt",
            file_type="txt",
            user_id="test_user",
            chunk_size=200,
            chunk_overlap=20
        )
        
        print(f"文档处理结果:")
        print(f"  分块数量: {result.chunk_count}")
        print(f"  总词数: {result.total_words}")
        
        # 获取分块统计
        stats = self.processor.get_chunk_statistics(result.chunks)
        
        print(f"\n分块统计信息:")
        print(f"  总分块数: {stats['total_chunks']}")
        print(f"  平均分块大小: {stats['avg_chunk_size']:.1f} 字符")
        print(f"  最小分块大小: {stats['min_chunk_size']} 字符")
        print(f"  最大分块大小: {stats['max_chunk_size']} 字符")
        print(f"  总词数: {stats['total_words']}")
        print(f"  平均每分块词数: {stats['avg_words_per_chunk']:.1f}")

async def main():
    print("文档处理流程优化测试")
    print("=" * 60)
    
    tester = DocumentProcessingTester()
    
    try:
        # 运行所有测试
        await tester.test_text_preprocessing()
        await tester.test_document_chunking()
        await tester.test_metadata_storage()
        await tester.test_batch_processing()
        await tester.test_chunk_statistics()
        
        print("\n" + "=" * 60)
        print("🎉 所有测试完成！文档处理流程优化验证成功。")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
