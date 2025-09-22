#!/usr/bin/env python3
"""
简化的文档处理流程测试
验证文档分块、文本预处理和元数据存储的基本功能
"""

import re
import hashlib
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class DocumentChunk:
    """文档分块数据结构"""
    content: str
    chunk_id: str
    start_index: int
    end_index: int
    metadata: Dict[str, Any]

class SimpleTextPreprocessor:
    """简化的文本预处理器"""
    
    def __init__(self):
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.phone_pattern = r'(\+?86)?[-\s]?1[3-9]\d{9}|(\+?86)?[-\s]?\d{3,4}[-\s]?\d{7,8}'
        self.url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    
    def clean_text(self, text: str) -> str:
        """清理文本内容"""
        if not text:
            return ""
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符但保留中文、英文、数字和基本标点
        text = re.sub(r'[^\w\s\u4e00-\u9fff.,!?;:()（）【】""''""''，。！？；：]', '', text)
        
        return text.strip()
    
    def detect_language(self, text: str) -> str:
        """检测文本语言"""
        if not text:
            return "unknown"
        
        # 统计中文字符
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        # 统计英文字符
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        
        total_chars = chinese_chars + english_chars
        if total_chars == 0:
            return "unknown"
        
        chinese_ratio = chinese_chars / total_chars
        
        if chinese_ratio > 0.3:
            return "zh"
        elif english_chars > 0:
            return "en"
        else:
            return "unknown"
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """提取文本中的实体信息"""
        entities = {
            "emails": [],
            "phones": [],
            "urls": [],
            "numbers": []
        }
        
        # 提取邮箱
        entities["emails"] = re.findall(self.email_pattern, text)
        
        # 提取电话号码
        entities["phones"] = re.findall(self.phone_pattern, text)
        
        # 提取URL
        entities["urls"] = re.findall(self.url_pattern, text)
        
        # 提取数字
        entities["numbers"] = re.findall(r'\d+', text)
        
        return entities
    
    def calculate_text_stats(self, text: str) -> Dict[str, Any]:
        """计算文本统计信息"""
        if not text:
            return {
                "char_count": 0,
                "word_count": 0,
                "sentence_count": 0,
                "paragraph_count": 0,
                "line_count": 0
            }
        
        # 字符数
        char_count = len(text)
        
        # 词数（中文按字符计算，英文按单词计算）
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_words = len(re.findall(r'\b[a-zA-Z]+\b', text))
        word_count = chinese_chars + english_words
        
        # 句子数
        sentence_count = len(re.split(r'[.!?。！？]', text))
        
        # 段落数
        paragraph_count = len([p for p in text.split('\n\n') if p.strip()])
        
        # 行数
        line_count = len([l for l in text.split('\n') if l.strip()])
        
        return {
            "char_count": char_count,
            "word_count": word_count,
            "sentence_count": sentence_count,
            "paragraph_count": paragraph_count,
            "line_count": line_count
        }

class SimpleChunker:
    """简化的文档分块器"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def create_chunks(self, text: str, metadata: Dict[str, Any]) -> List[DocumentChunk]:
        """创建文档分块"""
        if not text:
            return []
        
        chunks = []
        current_index = 0
        
        # 按句子分割
        sentences = re.split(r'[.!?。！？]', text)
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # 如果添加这个句子会超过chunk_size，创建新分块
            if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                # 创建分块
                chunk_id = f"chunk_{len(chunks)}_{hashlib.md5(current_chunk.encode()).hexdigest()[:8]}"
                chunk = DocumentChunk(
                    content=current_chunk.strip(),
                    chunk_id=chunk_id,
                    start_index=current_index,
                    end_index=current_index + len(current_chunk),
                    metadata={
                        **metadata,
                        "chunk_type": "main",
                        "chunk_index": len(chunks),
                        "chunk_size": len(current_chunk),
                        "created_at": datetime.now().isoformat()
                    }
                )
                chunks.append(chunk)
                current_index += len(current_chunk)
                current_chunk = sentence
            else:
                current_chunk += sentence + "。"
        
        # 处理最后一个分块
        if current_chunk:
            chunk_id = f"chunk_{len(chunks)}_{hashlib.md5(current_chunk.encode()).hexdigest()[:8]}"
            chunk = DocumentChunk(
                content=current_chunk.strip(),
                chunk_id=chunk_id,
                start_index=current_index,
                end_index=current_index + len(current_chunk),
                metadata={
                    **metadata,
                    "chunk_type": "main",
                    "chunk_index": len(chunks),
                    "chunk_size": len(current_chunk),
                    "created_at": datetime.now().isoformat()
                }
            )
            chunks.append(chunk)
        
        return chunks

class SimpleDocumentProcessor:
    """简化的文档处理器"""
    
    def __init__(self):
        self.preprocessor = SimpleTextPreprocessor()
        self.chunker = SimpleChunker()
    
    def process_document(self, 
                        document_id: str,
                        text: str,
                        filename: str,
                        file_type: str,
                        user_id: str,
                        chunk_size: int = 1000,
                        chunk_overlap: int = 100) -> Dict[str, Any]:
        """处理文档"""
        start_time = datetime.now()
        
        try:
            # 1. 文本预处理
            print(f"开始处理文档: {filename}")
            cleaned_text = self.preprocessor.clean_text(text)
            
            if not cleaned_text:
                raise ValueError("文档内容为空或无法提取文本")
            
            # 2. 语言检测
            language = self.preprocessor.detect_language(cleaned_text)
            print(f"检测到语言: {language}")
            
            # 3. 实体提取
            entities = self.preprocessor.extract_entities(cleaned_text)
            print(f"提取到实体: {len(entities['emails'])} 邮箱, {len(entities['phones'])} 电话, {len(entities['urls'])} URL")
            
            # 4. 文本统计
            text_stats = self.preprocessor.calculate_text_stats(cleaned_text)
            print(f"文本统计: {text_stats['word_count']} 词, {text_stats['sentence_count']} 句, {text_stats['paragraph_count']} 段")
            
            # 5. 创建分块
            self.chunker.chunk_size = chunk_size
            self.chunker.chunk_overlap = chunk_overlap
            
            base_metadata = {
                "document_id": document_id,
                "filename": filename,
                "file_type": file_type,
                "user_id": user_id,
                "language": language,
                "entities": entities,
                "text_stats": text_stats,
                "processed_at": datetime.now().isoformat()
            }
            
            chunks = self.chunker.create_chunks(cleaned_text, base_metadata)
            print(f"创建了 {len(chunks)} 个分块")
            
            # 6. 计算处理时间
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # 7. 创建结果
            result = {
                "document_id": document_id,
                "chunks": chunks,
                "metadata": {
                    **base_metadata,
                    "processing_time": processing_time,
                    "chunk_count": len(chunks),
                    "total_words": text_stats["word_count"]
                },
                "processing_time": processing_time,
                "chunk_count": len(chunks),
                "total_words": text_stats["word_count"],
                "language": language
            }
            
            print(f"文档处理完成: {filename}, 耗时: {processing_time:.2f}s")
            return result
            
        except Exception as e:
            print(f"文档处理失败: {filename}, 错误: {e}")
            raise

def test_document_processing():
    """测试文档处理功能"""
    print("=" * 60)
    print("文档处理流程优化测试")
    print("=" * 60)
    
    processor = SimpleDocumentProcessor()
    
    # 测试文档
    test_document = {
        "document_id": "test_doc_001",
        "text": """
        数据合规管理是指组织在处理、存储、传输和使用数据时，必须遵守相关法律法规、行业标准和内部政策的过程。
        
        联系信息：
        邮箱：admin@company.com
        电话：400-123-4567
        网站：https://www.company.com
        
        数据合规管理对于企业具有重要意义：
        - 法律合规：确保企业遵守相关法律法规，避免法律风险
        - 数据安全：保护用户隐私和企业敏感信息
        - 业务连续性：确保数据处理活动的合法性和可持续性
        - 声誉保护：维护企业形象和客户信任
        """,
        "filename": "test_document.txt",
        "file_type": "txt",
        "user_id": "test_user"
    }
    
    print("1. 测试文档处理...")
    result = processor.process_document(
        document_id=test_document["document_id"],
        text=test_document["text"],
        filename=test_document["filename"],
        file_type=test_document["file_type"],
        user_id=test_document["user_id"],
        chunk_size=300,
        chunk_overlap=50
    )
    
    print(f"\n处理结果:")
    print(f"  文档ID: {result['document_id']}")
    print(f"  分块数量: {result['chunk_count']}")
    print(f"  总词数: {result['total_words']}")
    print(f"  处理时间: {result['processing_time']:.3f}秒")
    print(f"  检测语言: {result['language']}")
    
    print(f"\n元数据信息:")
    metadata = result['metadata']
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
    for i, chunk in enumerate(result['chunks']):
        print(f"  分块 {i+1}:")
        print(f"    ID: {chunk.chunk_id}")
        print(f"    大小: {len(chunk.content)} 字符")
        print(f"    类型: {chunk.metadata.get('chunk_type')}")
        print(f"    内容: {chunk.content[:100]}...")
    
    print("\n" + "=" * 60)
    print("🎉 文档处理流程测试完成！")
    print("=" * 60)

if __name__ == "__main__":
    test_document_processing()
