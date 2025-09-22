#!/usr/bin/env python3
"""
增强的文档处理服务
实现智能文档分块、文本预处理和元数据提取
"""

import re
import logging
import asyncio
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json

logger = logging.getLogger(__name__)

@dataclass
class DocumentChunk:
    """文档分块数据结构"""
    content: str
    chunk_id: str
    start_index: int
    end_index: int
    metadata: Dict[str, Any]
    parent_chunk_id: Optional[str] = None
    child_chunk_ids: List[str] = None
    
    def __post_init__(self):
        if self.child_chunk_ids is None:
            self.child_chunk_ids = []

@dataclass
class ProcessingResult:
    """文档处理结果"""
    document_id: str
    chunks: List[DocumentChunk]
    metadata: Dict[str, Any]
    processing_time: float
    chunk_count: int
    total_words: int
    language: str

class TextPreprocessor:
    """文本预处理器"""
    
    def __init__(self):
        # 中文标点符号
        self.chinese_punctuation = r'[，。！？；：""''（）【】《》〈〉、]'
        # 英文标点符号
        self.english_punctuation = r'[,.!?;:"\'()\[\]{}<>/]'
        # 数字模式
        self.number_pattern = r'\d+'
        # 邮箱模式
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        # 电话号码模式
        self.phone_pattern = r'(\+?86)?[-\s]?1[3-9]\d{9}|(\+?86)?[-\s]?\d{3,4}[-\s]?\d{7,8}'
        # URL模式
        self.url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    
    def clean_text(self, text: str) -> str:
        """清理文本内容"""
        if not text:
            return ""
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符但保留中文、英文、数字和基本标点
        text = re.sub(r'[^\w\s\u4e00-\u9fff.,!?;:()（）【】""''""''，。！？；：]', '', text)
        
        # 标准化标点符号
        text = re.sub(r'["""]', '"', text)
        text = re.sub(r'[20182019]', "'", text)
        text = re.sub(r'[—–]', '-', text)
        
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
        entities["numbers"] = re.findall(self.number_pattern, text)
        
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

class SmartChunker:
    """智能文档分块器"""
    
    def __init__(self, 
                 chunk_size: int = 1000,
                 chunk_overlap: int = 100,
                 min_chunk_size: int = 100,
                 max_chunk_size: int = 2000):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size
        self.max_chunk_size = max_chunk_size
        self.preprocessor = TextPreprocessor()
    
    def split_by_semantic_boundaries(self, text: str) -> List[str]:
        """基于语义边界分割文本"""
        if not text:
            return []
        
        # 定义分割优先级（从高到低）
        boundaries = [
            r'\n\n\n+',  # 多个换行符（章节分隔）
            r'\n\n',     # 双换行符（段落分隔）
            r'[.!?。！？]\s+',  # 句子结束
            r'[;:；：]\s+',     # 分号、冒号
            r'[,，]\s+',        # 逗号
            r'\s+'              # 空格
        ]
        
        chunks = [text]
        
        for boundary in boundaries:
            new_chunks = []
            for chunk in chunks:
                if len(chunk) <= self.chunk_size:
                    new_chunks.append(chunk)
                else:
                    # 按边界分割
                    parts = re.split(boundary, chunk)
                    current_chunk = ""
                    
                    for part in parts:
                        if len(current_chunk + part) <= self.chunk_size:
                            current_chunk += part
                        else:
                            if current_chunk:
                                new_chunks.append(current_chunk.strip())
                            current_chunk = part
                    
                    if current_chunk:
                        new_chunks.append(current_chunk.strip())
            
            chunks = new_chunks
            
            # 如果所有块都小于chunk_size，停止分割
            if all(len(chunk) <= self.chunk_size for chunk in chunks):
                break
        
        return [chunk for chunk in chunks if len(chunk) >= self.min_chunk_size]
    
    def create_hierarchical_chunks(self, text: str, metadata: Dict[str, Any]) -> List[DocumentChunk]:
        """创建层次化分块"""
        # 首先按语义边界分割
        semantic_chunks = self.split_by_semantic_boundaries(text)
        
        chunks = []
        current_index = 0
        
        for i, chunk_text in enumerate(semantic_chunks):
            # 如果块太大，进一步分割
            if len(chunk_text) > self.max_chunk_size:
                sub_chunks = self._split_large_chunk(chunk_text, i)
                chunks.extend(sub_chunks)
            else:
                # 创建主块
                chunk_id = f"chunk_{i}_{hashlib.md5(chunk_text.encode()).hexdigest()[:8]}"
                
                chunk = DocumentChunk(
                    content=chunk_text,
                    chunk_id=chunk_id,
                    start_index=current_index,
                    end_index=current_index + len(chunk_text),
                    metadata={
                        **metadata,
                        "chunk_type": "main",
                        "chunk_index": i,
                        "chunk_size": len(chunk_text),
                        "word_count": len(chunk_text.split()),
                        "created_at": datetime.now().isoformat()
                    }
                )
                chunks.append(chunk)
            
            current_index += len(chunk_text)
        
        return chunks
    
    def _split_large_chunk(self, text: str, parent_index: int) -> List[DocumentChunk]:
        """分割大块文本"""
        chunks = []
        words = text.split()
        current_index = 0
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            chunk_id = f"chunk_{parent_index}_{i}_{hashlib.md5(chunk_text.encode()).hexdigest()[:8]}"
            
            chunk = DocumentChunk(
                content=chunk_text,
                chunk_id=chunk_id,
                start_index=current_index,
                end_index=current_index + len(chunk_text),
                metadata={
                    "chunk_type": "sub",
                    "parent_index": parent_index,
                    "chunk_index": i,
                    "chunk_size": len(chunk_text),
                    "word_count": len(chunk_words),
                    "created_at": datetime.now().isoformat()
                }
            )
            chunks.append(chunk)
            current_index += len(chunk_text)
        
        return chunks
    
    def add_overlap(self, chunks: List[DocumentChunk]) -> List[DocumentChunk]:
        """为分块添加重叠内容"""
        if len(chunks) <= 1:
            return chunks
        
        overlapped_chunks = []
        
        for i, chunk in enumerate(chunks):
            # 添加前向重叠
            if i > 0:
                prev_chunk = chunks[i - 1]
                overlap_text = prev_chunk.content[-self.chunk_overlap:]
                chunk.content = overlap_text + " " + chunk.content
                chunk.start_index -= len(overlap_text) + 1
            
            # 添加后向重叠
            if i < len(chunks) - 1:
                next_chunk = chunks[i + 1]
                overlap_text = next_chunk.content[:self.chunk_overlap]
                chunk.content = chunk.content + " " + overlap_text
                chunk.end_index += len(overlap_text) + 1
            
            overlapped_chunks.append(chunk)
        
        return overlapped_chunks

class EnhancedDocumentProcessor:
    """增强的文档处理器"""
    
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.chunker = SmartChunker()
    
    async def process_document(self, 
                             document_id: str,
                             text: str,
                             filename: str,
                             file_type: str,
                             user_id: str,
                             chunk_size: int = 1000,
                             chunk_overlap: int = 100) -> ProcessingResult:
        """处理文档"""
        start_time = datetime.now()
        
        try:
            # 1. 文本预处理
            logger.info(f"开始处理文档: {filename}")
            cleaned_text = self.preprocessor.clean_text(text)
            
            if not cleaned_text:
                raise ValueError("文档内容为空或无法提取文本")
            
            # 2. 语言检测
            language = self.preprocessor.detect_language(cleaned_text)
            logger.info(f"检测到语言: {language}")
            
            # 3. 实体提取
            entities = self.preprocessor.extract_entities(cleaned_text)
            logger.info(f"提取到实体: {len(entities['emails'])} 邮箱, {len(entities['phones'])} 电话, {len(entities['urls'])} URL")
            
            # 4. 文本统计
            text_stats = self.preprocessor.calculate_text_stats(cleaned_text)
            logger.info(f"文本统计: {text_stats['word_count']} 词, {text_stats['sentence_count']} 句, {text_stats['paragraph_count']} 段")
            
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
            
            chunks = self.chunker.create_hierarchical_chunks(cleaned_text, base_metadata)
            logger.info(f"创建了 {len(chunks)} 个分块")
            
            # 6. 添加重叠
            chunks = self.chunker.add_overlap(chunks)
            
            # 7. 计算处理时间
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # 8. 创建结果
            result = ProcessingResult(
                document_id=document_id,
                chunks=chunks,
                metadata={
                    **base_metadata,
                    "processing_time": processing_time,
                    "chunk_count": len(chunks),
                    "total_words": text_stats["word_count"]
                },
                processing_time=processing_time,
                chunk_count=len(chunks),
                total_words=text_stats["word_count"],
                language=language
            )
            
            logger.info(f"文档处理完成: {filename}, 耗时: {processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"文档处理失败: {filename}, 错误: {e}")
            raise
    
    async def batch_process_documents(self, 
                                    documents: List[Dict[str, Any]],
                                    chunk_size: int = 1000,
                                    chunk_overlap: int = 100) -> List[ProcessingResult]:
        """批量处理文档"""
        results = []
        
        for doc_data in documents:
            try:
                result = await self.process_document(
                    document_id=doc_data["document_id"],
                    text=doc_data["text"],
                    filename=doc_data["filename"],
                    file_type=doc_data["file_type"],
                    user_id=doc_data["user_id"],
                    chunk_size=chunk_size,
                    chunk_overlap=chunk_overlap
                )
                results.append(result)
            except Exception as e:
                logger.error(f"批量处理文档失败: {doc_data.get('filename', 'unknown')}, 错误: {e}")
                # 创建失败结果
                results.append(ProcessingResult(
                    document_id=doc_data["document_id"],
                    chunks=[],
                    metadata={"error": str(e)},
                    processing_time=0.0,
                    chunk_count=0,
                    total_words=0,
                    language="unknown"
                ))
        
        return results
    
    def get_chunk_statistics(self, chunks: List[DocumentChunk]) -> Dict[str, Any]:
        """获取分块统计信息"""
        if not chunks:
            return {
                "total_chunks": 0,
                "avg_chunk_size": 0,
                "min_chunk_size": 0,
                "max_chunk_size": 0,
                "total_words": 0
            }
        
        chunk_sizes = [len(chunk.content) for chunk in chunks]
        word_counts = [chunk.metadata.get("word_count", 0) for chunk in chunks]
        
        return {
            "total_chunks": len(chunks),
            "avg_chunk_size": sum(chunk_sizes) / len(chunk_sizes),
            "min_chunk_size": min(chunk_sizes),
            "max_chunk_size": max(chunk_sizes),
            "total_words": sum(word_counts),
            "avg_words_per_chunk": sum(word_counts) / len(word_counts) if word_counts else 0
        }

# 全局实例
enhanced_document_processor = EnhancedDocumentProcessor()
