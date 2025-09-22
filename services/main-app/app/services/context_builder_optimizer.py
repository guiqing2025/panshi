"""
上下文构建优化服务
实现多文档信息融合、上下文长度优化、信息去重和排序
"""

import re
import asyncio
from typing import List, Dict, Any, Optional, Tuple, Set
from dataclasses import dataclass
from datetime import datetime
import logging
from collections import Counter

logger = logging.getLogger(__name__)

@dataclass
class InformationSegment:
    """信息片段数据结构"""
    id: str
    content: str
    source_chunk_id: str
    source_document_id: str
    relevance_score: float
    importance_score: float
    metadata: Dict[str, Any]

@dataclass
class ContextSegment:
    """上下文片段数据结构"""
    id: str
    segments: List[InformationSegment]
    total_length: int
    coherence_score: float
    completeness_score: float
    created_at: datetime

class InformationExtractor:
    """智能信息提取器"""
    
    def __init__(self):
        # 关键信息模式
        self.key_patterns = {
            'definition': [
                r'定义[为是]?\s*[:：]?\s*(.+?)(?:\n|$)',
                r'是指\s*[:：]?\s*(.+?)(?:\n|$)',
                r'即\s*[:：]?\s*(.+?)(?:\n|$)',
            ],
            'requirement': [
                r'要求[为是]?\s*[:：]?\s*(.+?)(?:\n|$)',
                r'必须\s*[:：]?\s*(.+?)(?:\n|$)',
                r'应当\s*[:：]?\s*(.+?)(?:\n|$)',
                r'需要\s*[:：]?\s*(.+?)(?:\n|$)',
            ],
            'prohibition': [
                r'禁止\s*[:：]?\s*(.+?)(?:\n|$)',
                r'不得\s*[:：]?\s*(.+?)(?:\n|$)',
                r'不允许\s*[:：]?\s*(.+?)(?:\n|$)',
                r'严禁\s*[:：]?\s*(.+?)(?:\n|$)',
            ],
            'process': [
                r'流程[为是]?\s*[:：]?\s*(.+?)(?:\n|$)',
                r'步骤[为是]?\s*[:：]?\s*(.+?)(?:\n|$)',
                r'方法[为是]?\s*[:：]?\s*(.+?)(?:\n|$)',
            ],
            'consequence': [
                r'后果[为是]?\s*[:：]?\s*(.+?)(?:\n|$)',
                r'影响[为是]?\s*[:：]?\s*(.+?)(?:\n|$)',
                r'风险[为是]?\s*[:：]?\s*(.+?)(?:\n|$)',
            ]
        }
        
        # 重要性关键词
        self.importance_keywords = {
            'high': ['重要', '关键', '核心', '主要', '必须', '禁止', '严禁'],
            'medium': ['应当', '需要', '建议', '推荐', '通常'],
            'low': ['可以', '可能', '或许', '一般', '通常']
        }
    
    def extract_information(self, content: str, chunk_id: str, document_id: str) -> List[InformationSegment]:
        """从内容中提取信息片段"""
        segments = []
        
        # 按句子分割
        sentences = self._split_sentences(content)
        
        for i, sentence in enumerate(sentences):
            if not sentence.strip():
                continue
            
            # 识别信息类型
            info_type = self._classify_information_type(sentence)
            
            # 计算重要性分数
            importance_score = self._calculate_importance_score(sentence)
            
            # 创建信息片段
            segment = InformationSegment(
                id=f"{chunk_id}_seg_{i}",
                content=sentence.strip(),
                source_chunk_id=chunk_id,
                source_document_id=document_id,
                relevance_score=0.0,  # 将在后续计算
                importance_score=importance_score,
                metadata={
                    'type': info_type,
                    'sentence_index': i,
                    'length': len(sentence)
                }
            )
            segments.append(segment)
        
        return segments
    
    def _split_sentences(self, content: str) -> List[str]:
        """分割句子"""
        # 使用正则表达式分割句子
        sentences = re.split(r'[.!?。！？]\s*', content)
        return [s.strip() for s in sentences if s.strip()]
    
    def _classify_information_type(self, sentence: str) -> str:
        """分类信息类型"""
        sentence_lower = sentence.lower()
        
        for info_type, patterns in self.key_patterns.items():
            for pattern in patterns:
                if re.search(pattern, sentence_lower):
                    return info_type
        
        return 'general'
    
    def _calculate_importance_score(self, sentence: str) -> float:
        """计算重要性分数"""
        sentence_lower = sentence.lower()
        score = 0.5  # 基础分数
        
        # 根据关键词调整分数
        for level, keywords in self.importance_keywords.items():
            for keyword in keywords:
                if keyword in sentence_lower:
                    if level == 'high':
                        score += 0.3
                    elif level == 'medium':
                        score += 0.1
                    else:
                        score -= 0.1
        
        return min(max(score, 0.0), 1.0)

class InformationDeduplicator:
    """信息去重器"""
    
    def __init__(self, similarity_threshold: float = 0.8):
        self.similarity_threshold = similarity_threshold
    
    def deduplicate_segments(self, segments: List[InformationSegment]) -> List[InformationSegment]:
        """去重信息片段"""
        if not segments:
            return []
        
        # 按重要性排序
        sorted_segments = sorted(segments, key=lambda x: x.importance_score, reverse=True)
        
        unique_segments = []
        seen_content = set()
        
        for segment in sorted_segments:
            # 检查是否与已有内容相似
            is_duplicate = False
            for seen in seen_content:
                if self._calculate_similarity(segment.content, seen) > self.similarity_threshold:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_segments.append(segment)
                seen_content.add(segment.content)
        
        return unique_segments
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度"""
        # 简化的Jaccard相似度
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)

class ContextSegmentBuilder:
    """上下文片段构建器"""
    
    def __init__(self, max_segment_length: int = 2000, max_segments: int = 10):
        self.max_segment_length = max_segment_length
        self.max_segments = max_segments
    
    def build_context_segments(self, segments: List[InformationSegment], query: str = None) -> List[ContextSegment]:
        """构建上下文片段"""
        if not segments:
            return []
        
        # 按相关性和重要性排序
        if query:
            for segment in segments:
                segment.relevance_score = self._calculate_relevance(segment.content, query)
        
        sorted_segments = sorted(segments, key=lambda x: (x.relevance_score, x.importance_score), reverse=True)
        
        # 构建上下文片段
        context_segments = []
        current_segments = []
        current_length = 0
        
        for segment in sorted_segments:
            if len(current_segments) >= self.max_segments:
                break
            
            if current_length + len(segment.content) <= self.max_segment_length:
                current_segments.append(segment)
                current_length += len(segment.content)
            else:
                # 创建当前上下文片段
                if current_segments:
                    context_segment = self._create_context_segment(current_segments)
                    context_segments.append(context_segment)
                
                # 开始新的上下文片段
                current_segments = [segment]
                current_length = len(segment.content)
        
        # 添加最后一个上下文片段
        if current_segments:
            context_segment = self._create_context_segment(current_segments)
            context_segments.append(context_segment)
        
        return context_segments
    
    def _calculate_relevance(self, content: str, query: str) -> float:
        """计算相关性"""
        if not query:
            return 0.0
        
        content_lower = content.lower()
        query_lower = query.lower()
        
        # 计算关键词匹配
        query_words = set(query_lower.split())
        content_words = set(content_lower.split())
        
        if not query_words:
            return 0.0
        
        matches = len(query_words.intersection(content_words))
        return matches / len(query_words)
    
    def _create_context_segment(self, segments: List[InformationSegment]) -> ContextSegment:
        """创建上下文片段"""
        total_length = sum(len(segment.content) for segment in segments)
        
        # 计算连贯性分数
        coherence_score = self._calculate_coherence(segments)
        
        # 计算完整性分数
        completeness_score = self._calculate_completeness(segments)
        
        return ContextSegment(
            id=f"context_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            segments=segments,
            total_length=total_length,
            coherence_score=coherence_score,
            completeness_score=completeness_score,
            created_at=datetime.now()
        )
    
    def _calculate_coherence(self, segments: List[InformationSegment]) -> float:
        """计算连贯性分数"""
        if len(segments) <= 1:
            return 1.0
        
        # 检查信息类型的一致性
        types = [seg.metadata.get('type', 'general') for seg in segments]
        type_diversity = len(set(types)) / len(types)
        
        # 检查重要性分布
        importance_scores = [seg.importance_score for seg in segments]
        importance_variance = self._calculate_variance(importance_scores)
        
        # 连贯性分数 = 类型一致性 + 重要性稳定性
        coherence = (1 - type_diversity) * 0.6 + (1 - min(importance_variance, 1.0)) * 0.4
        return min(max(coherence, 0.0), 1.0)
    
    def _calculate_completeness(self, segments: List[InformationSegment]) -> float:
        """计算完整性分数"""
        if not segments:
            return 0.0
        
        # 检查信息类型的覆盖度
        types = [seg.metadata.get('type', 'general') for seg in segments]
        type_coverage = len(set(types)) / 5.0  # 假设有5种主要类型
        
        # 检查内容长度分布
        lengths = [len(seg.content) for seg in segments]
        avg_length = sum(lengths) / len(lengths)
        length_completeness = min(avg_length / 100.0, 1.0)  # 假设100字符为完整句子
        
        # 完整性分数 = 类型覆盖度 + 内容完整性
        completeness = type_coverage * 0.6 + length_completeness * 0.4
        return min(max(completeness, 0.0), 1.0)
    
    def _calculate_variance(self, values: List[float]) -> float:
        """计算方差"""
        if len(values) <= 1:
            return 0.0
        
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance

class ContextLengthOptimizer:
    """上下文长度优化器"""
    
    def __init__(self, target_length: int = 3000, min_length: int = 500):
        self.target_length = target_length
        self.min_length = min_length
    
    def optimize_context_length(self, context_segments: List[ContextSegment]) -> List[ContextSegment]:
        """优化上下文长度"""
        if not context_segments:
            return []
        
        optimized_segments = []
        total_length = 0
        
        for segment in context_segments:
            if total_length + segment.total_length <= self.target_length:
                optimized_segments.append(segment)
                total_length += segment.total_length
            else:
                # 尝试截断当前片段
                remaining_space = self.target_length - total_length
                if remaining_space >= self.min_length:
                    truncated_segment = self._truncate_segment(segment, remaining_space)
                    if truncated_segment:
                        optimized_segments.append(truncated_segment)
                break
        
        return optimized_segments
    
    def _truncate_segment(self, segment: ContextSegment, max_length: int) -> Optional[ContextSegment]:
        """截断片段"""
        if segment.total_length <= max_length:
            return segment
        
        # 按重要性选择要保留的segments
        sorted_segments = sorted(segment.segments, key=lambda x: x.importance_score, reverse=True)
        
        selected_segments = []
        current_length = 0
        
        for seg in sorted_segments:
            if current_length + len(seg.content) <= max_length:
                selected_segments.append(seg)
                current_length += len(seg.content)
            else:
                # 尝试截断当前segment
                remaining_space = max_length - current_length
                if remaining_space > 50:  # 至少保留50个字符
                    truncated_content = seg.content[:remaining_space] + "..."
                    truncated_segment = InformationSegment(
                        id=seg.id + "_truncated",
                        content=truncated_content,
                        source_chunk_id=seg.source_chunk_id,
                        source_document_id=seg.source_document_id,
                        relevance_score=seg.relevance_score,
                        importance_score=seg.importance_score,
                        metadata=seg.metadata
                    )
                    selected_segments.append(truncated_segment)
                break
        
        if not selected_segments:
            return None
        
        return ContextSegment(
            id=segment.id + "_optimized",
            segments=selected_segments,
            total_length=sum(len(seg.content) for seg in selected_segments),
            coherence_score=segment.coherence_score,
            completeness_score=segment.completeness_score,
            created_at=segment.created_at
        )

class ContextQualityAssessor:
    """上下文质量评估器"""
    
    def __init__(self):
        self.quality_weights = {
            'relevance': 0.3,
            'coherence': 0.25,
            'completeness': 0.25,
            'diversity': 0.2
        }
    
    def assess_context_quality(self, context_segments: List[ContextSegment], query: str = None) -> Dict[str, Any]:
        """评估上下文质量"""
        if not context_segments:
            return {
                'overall_score': 0.0,
                'relevance_score': 0.0,
                'coherence_score': 0.0,
                'completeness_score': 0.0,
                'diversity_score': 0.0,
                'recommendations': ['无上下文内容']
            }
        
        # 计算各项分数
        relevance_score = self._calculate_relevance_score(context_segments, query)
        coherence_score = self._calculate_coherence_score(context_segments)
        completeness_score = self._calculate_completeness_score(context_segments)
        diversity_score = self._calculate_diversity_score(context_segments)
        
        # 计算总体分数
        overall_score = (
            self.quality_weights['relevance'] * relevance_score +
            self.quality_weights['coherence'] * coherence_score +
            self.quality_weights['completeness'] * completeness_score +
            self.quality_weights['diversity'] * diversity_score
        )
        
        # 生成改进建议
        recommendations = self._generate_recommendations(
            relevance_score, coherence_score, completeness_score, diversity_score
        )
        
        return {
            'overall_score': overall_score,
            'relevance_score': relevance_score,
            'coherence_score': coherence_score,
            'completeness_score': completeness_score,
            'diversity_score': diversity_score,
            'recommendations': recommendations,
            'segment_count': len(context_segments),
            'total_length': sum(seg.total_length for seg in context_segments)
        }
    
    def _calculate_relevance_score(self, context_segments: List[ContextSegment], query: str = None) -> float:
        """计算相关性分数"""
        if not query:
            return 0.5  # 默认分数
        
        total_relevance = 0.0
        total_segments = 0
        
        for segment in context_segments:
            for info_segment in segment.segments:
                total_relevance += info_segment.relevance_score
                total_segments += 1
        
        return total_relevance / total_segments if total_segments > 0 else 0.0
    
    def _calculate_coherence_score(self, context_segments: List[ContextSegment]) -> float:
        """计算连贯性分数"""
        if not context_segments:
            return 0.0
        
        total_coherence = sum(seg.coherence_score for seg in context_segments)
        return total_coherence / len(context_segments)
    
    def _calculate_completeness_score(self, context_segments: List[ContextSegment]) -> float:
        """计算完整性分数"""
        if not context_segments:
            return 0.0
        
        total_completeness = sum(seg.completeness_score for seg in context_segments)
        return total_completeness / len(context_segments)
    
    def _calculate_diversity_score(self, context_segments: List[ContextSegment]) -> float:
        """计算多样性分数"""
        if not context_segments:
            return 0.0
        
        # 统计信息类型分布
        all_types = []
        for segment in context_segments:
            for info_segment in segment.segments:
                all_types.append(info_segment.metadata.get('type', 'general'))
        
        if not all_types:
            return 0.0
        
        # 计算类型多样性
        type_counts = Counter(all_types)
        diversity = len(type_counts) / len(all_types)
        
        return min(diversity, 1.0)
    
    def _generate_recommendations(self, relevance: float, coherence: float, completeness: float, diversity: float) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        if relevance < 0.5:
            recommendations.append("提高内容与查询的相关性")
        
        if coherence < 0.5:
            recommendations.append("改善上下文内容的连贯性")
        
        if completeness < 0.5:
            recommendations.append("增加上下文内容的完整性")
        
        if diversity < 0.3:
            recommendations.append("增加信息类型的多样性")
        
        if not recommendations:
            recommendations.append("上下文质量良好")
        
        return recommendations

class ContextBuilderOptimizer:
    """上下文构建优化服务主类"""
    
    def __init__(self):
        self.information_extractor = InformationExtractor()
        self.deduplicator = InformationDeduplicator()
        self.segment_builder = ContextSegmentBuilder()
        self.length_optimizer = ContextLengthOptimizer()
        self.quality_assessor = ContextQualityAssessor()
        
        self.stats = {
            'total_documents_processed': 0,
            'total_segments_created': 0,
            'total_context_segments': 0,
            'average_quality_score': 0.0,
            'average_relevance_score': 0.0
        }
    
    async def optimize_context(self, chunks: List[Dict[str, Any]], query: str = None) -> Dict[str, Any]:
        """优化上下文构建"""
        try:
            # 1. 提取信息片段
            all_segments = []
            for chunk in chunks:
                content = chunk.get('content', '')
                chunk_id = chunk.get('id', 'unknown')
                document_id = chunk.get('metadata', {}).get('document_id', 'unknown')
                
                segments = self.information_extractor.extract_information(content, chunk_id, document_id)
                all_segments.extend(segments)
            
            # 2. 去重
            unique_segments = self.deduplicator.deduplicate_segments(all_segments)
            
            # 3. 构建上下文片段
            context_segments = self.segment_builder.build_context_segments(unique_segments, query)
            
            # 4. 优化长度
            optimized_segments = self.length_optimizer.optimize_context_length(context_segments)
            
            # 5. 质量评估
            quality_assessment = self.quality_assessor.assess_context_quality(optimized_segments, query)
            
            # 6. 更新统计信息
            self._update_stats(len(all_segments), len(unique_segments), len(optimized_segments), quality_assessment)
            
            return {
                'success': True,
                'original_segments': len(all_segments),
                'unique_segments': len(unique_segments),
                'context_segments': len(optimized_segments),
                'quality_assessment': quality_assessment,
                'context_content': self._format_context_content(optimized_segments),
                'metadata': {
                    'query': query,
                    'processed_at': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"上下文构建优化失败: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'metadata': {'query': query}
            }
    
    def _format_context_content(self, context_segments: List[ContextSegment]) -> str:
        """格式化上下文内容"""
        if not context_segments:
            return ""
        
        formatted_parts = []
        for i, segment in enumerate(context_segments):
            segment_content = []
            for info_segment in segment.segments:
                segment_content.append(info_segment.content)
            
            if segment_content:
                formatted_parts.append(f"## 上下文片段 {i+1}\n" + "\n".join(segment_content))
        
        return "\n\n".join(formatted_parts)
    
    def _update_stats(self, original_segments: int, unique_segments: int, context_segments: int, quality_assessment: Dict[str, Any]):
        """更新统计信息"""
        self.stats['total_documents_processed'] += 1
        self.stats['total_segments_created'] += original_segments
        self.stats['total_context_segments'] += context_segments
        
        # 更新平均质量分数
        current_avg = self.stats['average_quality_score']
        count = self.stats['total_documents_processed']
        new_avg = (current_avg * (count - 1) + quality_assessment.get('overall_score', 0.0)) / count
        self.stats['average_quality_score'] = new_avg
        
        # 更新平均相关性分数
        current_avg = self.stats['average_relevance_score']
        new_avg = (current_avg * (count - 1) + quality_assessment.get('relevance_score', 0.0)) / count
        self.stats['average_relevance_score'] = new_avg
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return self.stats.copy()
    
    def reset_stats(self):
        """重置统计信息"""
        self.stats = {
            'total_documents_processed': 0,
            'total_segments_created': 0,
            'total_context_segments': 0,
            'average_quality_score': 0.0,
            'average_relevance_score': 0.0
        }

# 全局实例
context_builder_optimizer = ContextBuilderOptimizer()