"""
文档片段优化服务
实现智能文档分块、上下文窗口管理、相关性评分机制
"""

import re
import asyncio
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@dataclass
class DocumentChunk:
    """文档片段数据结构"""
    id: str
    content: str
    metadata: Dict[str, Any]
    start_index: int
    end_index: int
    relevance_score: float = 0.0
    quality_score: float = 0.0

@dataclass
class ContextWindow:
    """上下文窗口数据结构"""
    id: str
    chunks: List[DocumentChunk]
    total_length: int
    relevance_score: float
    quality_score: float
    created_at: datetime

class SemanticChunker:
    """基于语义边界的智能分块器"""
    
    def __init__(self, max_chunk_size: int = 1000, overlap_size: int = 200):
        self.max_chunk_size = max_chunk_size
        self.overlap_size = overlap_size
        
        # 语义边界模式
        self.semantic_boundaries = [
            r'\n\n+',  # 段落分隔
            r'[.!?]+\s+',  # 句子结束
            r'[。！？]+\s*',  # 中文句子结束
            r'\n',  # 换行
            r'[;；]\s*',  # 分号
            r'[,，]\s*',  # 逗号
        ]
        
        # 标题模式
        self.title_patterns = [
            r'^#{1,6}\s+.+',  # Markdown标题
            r'^第[一二三四五六七八九十\d]+[章节条款]\s*',  # 中文章节
            r'^\d+\.\d*\s+',  # 数字标题
            r'^[一二三四五六七八九十]+[、.]\s*',  # 中文数字标题
        ]
    
    def chunk_document(self, content: str, metadata: Dict[str, Any] = None) -> List[DocumentChunk]:
        """智能文档分块"""
        if not content or not content.strip():
            return []
        
        metadata = metadata or {}
        chunks = []
        
        # 预处理：清理和标准化
        content = self._preprocess_content(content)
        
        # 识别语义边界
        boundaries = self._identify_semantic_boundaries(content)
        
        # 基于语义边界分块
        chunk_start = 0
        chunk_id = 0
        
        while chunk_start < len(content):
            chunk_end = self._find_optimal_chunk_end(content, chunk_start, boundaries)
            
            if chunk_end <= chunk_start:
                chunk_end = min(chunk_start + self.max_chunk_size, len(content))
            
            chunk_content = content[chunk_start:chunk_end].strip()
            
            if chunk_content:
                chunk = DocumentChunk(
                    id=f"chunk_{chunk_id}",
                    content=chunk_content,
                    metadata=metadata.copy(),
                    start_index=chunk_start,
                    end_index=chunk_end,
                )
                chunks.append(chunk)
                chunk_id += 1
            
            # 计算下一个块的起始位置（考虑重叠）
            chunk_start = max(chunk_end - self.overlap_size, chunk_start + 1)
        
        return chunks
    
    def _preprocess_content(self, content: str) -> str:
        """预处理内容"""
        # 移除多余的空白字符
        content = re.sub(r'\s+', ' ', content)
        # 标准化换行符
        content = re.sub(r'\r\n|\r', '\n', content)
        # 移除HTML标签（如果存在）
        content = re.sub(r'<[^>]+>', '', content)
        return content.strip()
    
    def _identify_semantic_boundaries(self, content: str) -> List[int]:
        """识别语义边界位置"""
        boundaries = [0]  # 文档开始
        
        for pattern in self.semantic_boundaries:
            for match in re.finditer(pattern, content):
                boundaries.append(match.end())
        
        boundaries.append(len(content))  # 文档结束
        return sorted(list(set(boundaries)))
    
    def _find_optimal_chunk_end(self, content: str, start: int, boundaries: List[int]) -> int:
        """找到最优的分块结束位置"""
        max_end = min(start + self.max_chunk_size, len(content))
        
        # 在边界中寻找最接近max_end的位置
        optimal_end = max_end
        for boundary in boundaries:
            if start < boundary <= max_end:
                optimal_end = boundary
            elif boundary > max_end:
                break
        
        return optimal_end

class ContextWindowManager:
    """上下文窗口管理器"""
    
    def __init__(self, max_window_size: int = 4000, max_chunks: int = 10):
        self.max_window_size = max_window_size
        self.max_chunks = max_chunks
    
    def create_context_window(self, chunks: List[DocumentChunk], query: str = None) -> ContextWindow:
        """创建上下文窗口"""
        if not chunks:
            return ContextWindow(
                id="empty_window",
                chunks=[],
                total_length=0,
                relevance_score=0.0,
                quality_score=0.0,
                created_at=datetime.now()
            )
        
        # 按相关性排序
        sorted_chunks = sorted(chunks, key=lambda x: x.relevance_score, reverse=True)
        
        # 选择最优的chunks
        selected_chunks = self._select_optimal_chunks(sorted_chunks, query)
        
        # 计算总长度和分数
        total_length = sum(len(chunk.content) for chunk in selected_chunks)
        relevance_score = sum(chunk.relevance_score for chunk in selected_chunks) / len(selected_chunks) if selected_chunks else 0.0
        quality_score = sum(chunk.quality_score for chunk in selected_chunks) / len(selected_chunks) if selected_chunks else 0.0
        
        return ContextWindow(
            id=f"window_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            chunks=selected_chunks,
            total_length=total_length,
            relevance_score=relevance_score,
            quality_score=quality_score,
            created_at=datetime.now()
        )
    
    def _select_optimal_chunks(self, chunks: List[DocumentChunk], query: str = None) -> List[DocumentChunk]:
        """选择最优的chunks"""
        selected = []
        current_length = 0
        
        for chunk in chunks:
            if len(selected) >= self.max_chunks:
                break
            
            if current_length + len(chunk.content) <= self.max_window_size:
                selected.append(chunk)
                current_length += len(chunk.content)
            else:
                # 如果当前chunk太长，尝试截断
                remaining_space = self.max_window_size - current_length
                if remaining_space > 100:  # 至少保留100个字符
                    truncated_content = chunk.content[:remaining_space] + "..."
                    truncated_chunk = DocumentChunk(
                        id=chunk.id + "_truncated",
                        content=truncated_content,
                        metadata=chunk.metadata,
                        start_index=chunk.start_index,
                        end_index=chunk.start_index + remaining_space,
                        relevance_score=chunk.relevance_score,
                        quality_score=chunk.quality_score
                    )
                    selected.append(truncated_chunk)
                break
        
        return selected

class RelevanceScorer:
    """多维度相关性评分器"""
    
    def __init__(self):
        self.weights = {
            'text_similarity': 0.4,
            'keyword_match': 0.3,
            'semantic_relevance': 0.2,
            'position_bonus': 0.1
        }
    
    def score_chunk(self, chunk: DocumentChunk, query: str) -> float:
        """计算chunk的相关性分数"""
        if not query or not chunk.content:
            return 0.0
        
        # 文本相似度
        text_sim = self._calculate_text_similarity(chunk.content, query)
        
        # 关键词匹配
        keyword_score = self._calculate_keyword_match(chunk.content, query)
        
        # 语义相关性（简化版本）
        semantic_score = self._calculate_semantic_relevance(chunk.content, query)
        
        # 位置奖励
        position_bonus = self._calculate_position_bonus(chunk)
        
        # 加权计算总分
        total_score = (
            self.weights['text_similarity'] * text_sim +
            self.weights['keyword_match'] * keyword_score +
            self.weights['semantic_relevance'] * semantic_score +
            self.weights['position_bonus'] * position_bonus
        )
        
        return min(total_score, 1.0)  # 确保分数不超过1.0
    
    def _calculate_text_similarity(self, content: str, query: str) -> float:
        """计算文本相似度"""
        # 简化的Jaccard相似度
        content_words = set(content.lower().split())
        query_words = set(query.lower().split())
        
        if not query_words:
            return 0.0
        
        intersection = content_words.intersection(query_words)
        union = content_words.union(query_words)
        
        return len(intersection) / len(union) if union else 0.0
    
    def _calculate_keyword_match(self, content: str, query: str) -> float:
        """计算关键词匹配分数"""
        content_lower = content.lower()
        query_lower = query.lower()
        
        # 计算查询词在内容中的出现次数
        query_words = query_lower.split()
        matches = sum(1 for word in query_words if word in content_lower)
        
        return matches / len(query_words) if query_words else 0.0
    
    def _calculate_semantic_relevance(self, content: str, query: str) -> float:
        """计算语义相关性（简化版本）"""
        # 这里可以集成更复杂的语义分析
        # 目前使用简单的同义词和概念匹配
        
        # 定义一些常见的同义词映射
        synonyms = {
            '数据': ['信息', '资料', '内容'],
            '合规': ['符合', '遵守', '遵循'],
            '安全': ['保护', '防护', '保障'],
            '隐私': ['私密', '机密', '个人'],
        }
        
        content_lower = content.lower()
        query_lower = query.lower()
        
        # 计算同义词匹配
        semantic_matches = 0
        for key, values in synonyms.items():
            if key in query_lower:
                for synonym in values:
                    if synonym in content_lower:
                        semantic_matches += 1
                        break
        
        return min(semantic_matches / 3.0, 1.0)  # 最多3个概念匹配
    
    def _calculate_position_bonus(self, chunk: DocumentChunk) -> float:
        """计算位置奖励"""
        # 文档开头的chunks通常更重要
        if chunk.start_index < 500:  # 前500个字符
            return 0.1
        elif chunk.start_index < 1000:  # 前1000个字符
            return 0.05
        else:
            return 0.0

class ChunkQualityValidator:
    """分块质量验证器"""
    
    def __init__(self):
        self.min_chunk_size = 50
        self.max_chunk_size = 2000
        self.min_sentence_count = 1
    
    def validate_chunk(self, chunk: DocumentChunk) -> Tuple[bool, float, str]:
        """验证chunk质量"""
        issues = []
        quality_score = 1.0
        
        # 检查长度
        if len(chunk.content) < self.min_chunk_size:
            issues.append(f"内容过短 ({len(chunk.content)} < {self.min_chunk_size})")
            quality_score -= 0.3
        elif len(chunk.content) > self.max_chunk_size:
            issues.append(f"内容过长 ({len(chunk.content)} > {self.max_chunk_size})")
            quality_score -= 0.2
        
        # 检查句子完整性
        sentence_count = len(re.findall(r'[.!?。！？]', chunk.content))
        if sentence_count < self.min_sentence_count:
            issues.append(f"句子不完整 (句子数: {sentence_count})")
            quality_score -= 0.2
        
        # 检查内容质量
        if self._is_low_quality_content(chunk.content):
            issues.append("内容质量较低")
            quality_score -= 0.3
        
        is_valid = quality_score >= 0.5
        issue_message = "; ".join(issues) if issues else "质量良好"
        
        return is_valid, max(quality_score, 0.0), issue_message
    
    def _is_low_quality_content(self, content: str) -> bool:
        """检查是否为低质量内容"""
        # 检查是否主要是数字或符号
        alphanumeric_ratio = len(re.findall(r'[a-zA-Z\u4e00-\u9fff]', content)) / len(content)
        if alphanumeric_ratio < 0.5:
            return True
        
        # 检查重复内容
        words = content.split()
        if len(words) > 10:
            unique_words = set(words)
            if len(unique_words) / len(words) < 0.3:
                return True
        
        return False

class DocumentChunkOptimizer:
    """文档片段优化服务主类"""
    
    def __init__(self):
        self.chunker = SemanticChunker()
        self.window_manager = ContextWindowManager()
        self.relevance_scorer = RelevanceScorer()
        self.quality_validator = ChunkQualityValidator()
        
        self.stats = {
            'total_documents_processed': 0,
            'total_chunks_created': 0,
            'total_windows_created': 0,
            'average_chunk_quality': 0.0,
            'average_relevance_score': 0.0
        }
    
    async def optimize_document(self, content: str, metadata: Dict[str, Any] = None, query: str = None) -> Dict[str, Any]:
        """优化单个文档"""
        try:
            metadata = metadata or {}
            
            # 1. 智能分块
            chunks = self.chunker.chunk_document(content, metadata)
            
            # 2. 计算相关性分数
            if query:
                for chunk in chunks:
                    chunk.relevance_score = self.relevance_scorer.score_chunk(chunk, query)
            
            # 3. 质量验证
            valid_chunks = []
            quality_scores = []
            
            for chunk in chunks:
                is_valid, quality_score, issue_message = self.quality_validator.validate_chunk(chunk)
                chunk.quality_score = quality_score
                
                if is_valid:
                    valid_chunks.append(chunk)
                    quality_scores.append(quality_score)
            
            # 4. 创建上下文窗口
            context_window = self.window_manager.create_context_window(valid_chunks, query)
            
            # 5. 更新统计信息
            self._update_stats(len(chunks), len(valid_chunks), quality_scores, context_window)
            
            return {
                'success': True,
                'original_chunks': len(chunks),
                'valid_chunks': len(valid_chunks),
                'context_window': {
                    'id': context_window.id,
                    'chunk_count': len(context_window.chunks),
                    'total_length': context_window.total_length,
                    'relevance_score': context_window.relevance_score,
                    'quality_score': context_window.quality_score
                },
                'chunks': [
                    {
                        'id': chunk.id,
                        'content': chunk.content[:200] + "..." if len(chunk.content) > 200 else chunk.content,
                        'relevance_score': chunk.relevance_score,
                        'quality_score': chunk.quality_score,
                        'length': len(chunk.content)
                    }
                    for chunk in valid_chunks[:5]  # 只返回前5个chunks的摘要
                ],
                'metadata': metadata
            }
            
        except Exception as e:
            logger.error(f"文档优化失败: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'metadata': metadata
            }
    
    async def optimize_batch(self, documents: List[Dict[str, Any]], query: str = None) -> Dict[str, Any]:
        """批量优化文档"""
        results = []
        total_processed = 0
        total_successful = 0
        
        for doc in documents:
            content = doc.get('content', '')
            metadata = doc.get('metadata', {})
            
            result = await self.optimize_document(content, metadata, query)
            results.append(result)
            
            total_processed += 1
            if result.get('success', False):
                total_successful += 1
        
        return {
            'success': True,
            'total_processed': total_processed,
            'total_successful': total_successful,
            'success_rate': total_successful / total_processed if total_processed > 0 else 0.0,
            'results': results,
            'stats': self.get_stats()
        }
    
    def _update_stats(self, total_chunks: int, valid_chunks: int, quality_scores: List[float], context_window: ContextWindow):
        """更新统计信息"""
        self.stats['total_documents_processed'] += 1
        self.stats['total_chunks_created'] += total_chunks
        self.stats['total_windows_created'] += 1
        
        if quality_scores:
            current_avg = self.stats['average_chunk_quality']
            count = self.stats['total_documents_processed']
            new_avg = (current_avg * (count - 1) + sum(quality_scores) / len(quality_scores)) / count
            self.stats['average_chunk_quality'] = new_avg
        
        if context_window.relevance_score > 0:
            current_avg = self.stats['average_relevance_score']
            count = self.stats['total_documents_processed']
            new_avg = (current_avg * (count - 1) + context_window.relevance_score) / count
            self.stats['average_relevance_score'] = new_avg
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return self.stats.copy()
    
    def reset_stats(self):
        """重置统计信息"""
        self.stats = {
            'total_documents_processed': 0,
            'total_chunks_created': 0,
            'total_windows_created': 0,
            'average_chunk_quality': 0.0,
            'average_relevance_score': 0.0
        }

# 全局实例
document_chunk_optimizer = DocumentChunkOptimizer()