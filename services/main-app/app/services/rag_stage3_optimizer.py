"""
RAG第三阶段优化服务
集成文档片段优化和上下文构建优化
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from .document_chunk_optimizer import document_chunk_optimizer
from .context_builder_optimizer import context_builder_optimizer

logger = logging.getLogger(__name__)

class RAGStage3Optimizer:
    """RAG第三阶段优化服务主类"""
    
    def __init__(self):
        self.document_optimizer = document_chunk_optimizer
        self.context_optimizer = context_builder_optimizer
        
        self.stats = {
            'total_optimizations': 0,
            'successful_optimizations': 0,
            'average_processing_time': 0.0,
            'average_quality_score': 0.0
        }
    
    async def optimize_document(self, content: str, metadata: Dict[str, Any] = None, query: str = None) -> Dict[str, Any]:
        """优化单个文档的完整流程"""
        start_time = datetime.now()
        
        try:
            # 1. 文档片段优化
            chunk_result = await self.document_optimizer.optimize_document(content, metadata, query)
            
            if not chunk_result.get('success', False):
                return {
                    'success': False,
                    'error': f"文档片段优化失败: {chunk_result.get('error', '未知错误')}",
                    'stage': 'document_chunking'
                }
            
            # 2. 准备上下文构建的输入
            chunks = []
            if 'chunks' in chunk_result:
                # 从chunk结果中提取chunk信息
                for chunk_info in chunk_result['chunks']:
                    chunks.append({
                        'id': chunk_info['id'],
                        'content': chunk_info['content'],
                        'metadata': metadata or {},
                        'relevance_score': chunk_info.get('relevance_score', 0.0),
                        'quality_score': chunk_info.get('quality_score', 0.0)
                    })
            
            # 3. 上下文构建优化
            context_result = await self.context_optimizer.optimize_context(chunks, query)
            
            if not context_result.get('success', False):
                return {
                    'success': False,
                    'error': f"上下文构建优化失败: {context_result.get('error', '未知错误')}",
                    'stage': 'context_building',
                    'chunk_result': chunk_result
                }
            
            # 4. 计算处理时间
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # 5. 更新统计信息
            self._update_stats(True, processing_time, context_result.get('quality_assessment', {}))
            
            # 6. 整合结果
            return {
                'success': True,
                'processing_time': processing_time,
                'document_chunking': chunk_result,
                'context_building': context_result,
                'overall_quality': context_result.get('quality_assessment', {}).get('overall_score', 0.0),
                'metadata': {
                    'query': query,
                    'processed_at': datetime.now().isoformat(),
                    'optimization_stage': 'stage3'
                }
            }
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            self._update_stats(False, processing_time, {})
            
            logger.error(f"RAG第三阶段优化失败: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'processing_time': processing_time,
                'stage': 'unknown'
            }
    
    async def optimize_batch(self, documents: List[Dict[str, Any]], query: str = None) -> Dict[str, Any]:
        """批量优化文档"""
        start_time = datetime.now()
        results = []
        successful_count = 0
        
        try:
            for i, doc in enumerate(documents):
                content = doc.get('content', '')
                metadata = doc.get('metadata', {})
                metadata['batch_index'] = i
                
                result = await self.optimize_document(content, metadata, query)
                results.append(result)
                
                if result.get('success', False):
                    successful_count += 1
            
            total_time = (datetime.now() - start_time).total_seconds()
            
            return {
                'success': True,
                'total_documents': len(documents),
                'successful_documents': successful_count,
                'success_rate': successful_count / len(documents) if documents else 0.0,
                'total_processing_time': total_time,
                'average_processing_time': total_time / len(documents) if documents else 0.0,
                'results': results,
                'stats': self.get_stats()
            }
            
        except Exception as e:
            total_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"批量优化失败: {str(e)}")
            
            return {
                'success': False,
                'error': str(e),
                'total_processing_time': total_time,
                'results': results
            }
    
    async def get_optimization_suggestions(self, content: str, query: str = None) -> Dict[str, Any]:
        """获取优化建议"""
        try:
            # 快速分析文档
            chunk_result = await self.document_optimizer.optimize_document(content, {}, query)
            
            suggestions = []
            
            if chunk_result.get('success', False):
                # 基于chunk结果生成建议
                valid_chunks = chunk_result.get('valid_chunks', 0)
                original_chunks = chunk_result.get('original_chunks', 0)
                
                if valid_chunks < original_chunks * 0.8:
                    suggestions.append("文档分块质量较低，建议优化文档结构和内容质量")
                
                context_window = chunk_result.get('context_window', {})
                if context_window.get('relevance_score', 0) < 0.5:
                    suggestions.append("文档相关性较低，建议增加与查询相关的内容")
                
                if context_window.get('quality_score', 0) < 0.6:
                    suggestions.append("文档质量需要提升，建议改进内容完整性和连贯性")
            
            return {
                'success': True,
                'suggestions': suggestions,
                'analysis': chunk_result,
                'metadata': {
                    'query': query,
                    'analyzed_at': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"获取优化建议失败: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'suggestions': []
            }
    
    def _update_stats(self, success: bool, processing_time: float, quality_assessment: Dict[str, Any]):
        """更新统计信息"""
        self.stats['total_optimizations'] += 1
        
        if success:
            self.stats['successful_optimizations'] += 1
        
        # 更新平均处理时间
        current_avg = self.stats['average_processing_time']
        count = self.stats['total_optimizations']
        new_avg = (current_avg * (count - 1) + processing_time) / count
        self.stats['average_processing_time'] = new_avg
        
        # 更新平均质量分数
        if quality_assessment:
            quality_score = quality_assessment.get('overall_score', 0.0)
            current_avg = self.stats['average_quality_score']
            new_avg = (current_avg * (count - 1) + quality_score) / count
            self.stats['average_quality_score'] = new_avg
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        stats = self.stats.copy()
        stats.update({
            'document_optimizer_stats': self.document_optimizer.get_stats(),
            'context_optimizer_stats': self.context_optimizer.get_stats()
        })
        return stats
    
    def reset_stats(self):
        """重置统计信息"""
        self.stats = {
            'total_optimizations': 0,
            'successful_optimizations': 0,
            'average_processing_time': 0.0,
            'average_quality_score': 0.0
        }
        self.document_optimizer.reset_stats()
        self.context_optimizer.reset_stats()
    
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            # 测试文档优化器
            test_content = "这是一个测试文档，用于验证RAG第三阶段优化服务的功能。"
            test_result = await self.document_optimizer.optimize_document(test_content)
            
            # 测试上下文优化器
            test_chunks = [{
                'id': 'test_chunk',
                'content': test_content,
                'metadata': {},
                'relevance_score': 0.5,
                'quality_score': 0.5
            }]
            context_result = await self.context_optimizer.optimize_context(test_chunks)
            
            return {
                'status': 'healthy',
                'document_optimizer': test_result.get('success', False),
                'context_optimizer': context_result.get('success', False),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }

# 全局实例
rag_stage3_optimizer = RAGStage3Optimizer()