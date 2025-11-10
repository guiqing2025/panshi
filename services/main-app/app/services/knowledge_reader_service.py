"""
Knowledge Reader Service
直接从知识库读取文档内容，不进行向量化
"""

import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from app.core.logging import get_logger

logger = get_logger(__name__)


class KnowledgeReaderService:
    """服务：直接从知识库读取文档内容"""
    
    def read_knowledge_base_documents(
        self,
        user_id: str,
        base_id: str = "default",
        max_chars: int = 10000,
        user_query: str = None
    ) -> str:
        """
        读取知识库的所有文档内容
        
        Args:
            user_id: 用户ID
            base_id: 知识库ID，默认为"default"
            max_chars: 最大字符数限制
            
        Returns:
            合并后的文档内容
        """
        try:
            # 知识库存储路径
            import os
            base_dir = Path(os.getcwd())
            # 如果当前目录是services/main-app，需要向上两级
            if base_dir.name == "main-app" and (base_dir.parent / "main-app").exists():
                base_dir = base_dir.parent.parent
            knowledge_path = base_dir / "services" / "main-app" / "data" / "knowledge" / user_id / base_id
            
            if not knowledge_path.exists():
                logger.warning(f"知识库路径不存在: {knowledge_path}")
                return ""
            
            # 查找所有MD文件
            md_files = list(knowledge_path.glob("*.md"))
            
            if not md_files:
                logger.warning(f"知识库中没有MD文件: {knowledge_path}")
                return ""
            
            logger.info(f"找到 {len(md_files)} 个MD文件，开始读取...")
            
            # 读取所有文档内容
            # 为了控制token数量，优先读取与问题相关的文件，并限制总字符数
            all_content = []
            total_chars = 0
            
            # 如果有用户问题，优先选择相关的文档
            if user_query:
                # 提取问题中的关键词
                import re
                query_lower = user_query.lower()
                keywords = []
                
                # 提取标准编号（如JR_T_0174, JR/T0174）
                std_patterns = [
                    r'[A-Z]+_T?_\d+',  # JR_T_0174
                    r'[A-Z]+/T\d+',    # JR/T0174
                    r'[A-Z]+\s*T\s*\d+',  # JR T 0174
                ]
                for pattern in std_patterns:
                    matches = re.findall(pattern, user_query.upper())
                    keywords.extend(matches)
                
                # 提取中文关键词（2个字符以上）
                chinese_keywords = re.findall(r'[\u4e00-\u9fa5]{2,}', user_query)
                keywords.extend(chinese_keywords)
                
                # 去重并规范化关键词
                keywords = list(set([k.strip() for k in keywords if k.strip()]))
                logger.info(f"提取的关键词: {keywords}")
                
                # 计算每个文件的相关性分数（改进的评分算法）
                file_scores = []
                for md_file in md_files:
                    relevance_score = 0
                    filename_lower = md_file.name.lower()
                    file_size = md_file.stat().st_size
                    
                    # 1. 文件名匹配（最高权重）
                    for keyword in keywords:
                        kw_lower = keyword.lower()
                        # 精确匹配（最高分）
                        if kw_lower in filename_lower:
                            relevance_score += 30
                        # 部分匹配（处理下划线和连字符）
                        elif kw_lower.replace('_', '').replace('-', '').replace(' ', '') in filename_lower.replace('_', '').replace('-', '').replace(' ', ''):
                            relevance_score += 20
                        # 包含关键词的一部分
                        elif any(part in filename_lower for part in kw_lower.split() if len(part) > 2):
                            relevance_score += 10
                    
                    # 2. 文档内容匹配（读取文件开头和关键部分）
                    content_matches = 0
                    try:
                        with open(md_file, 'r', encoding='utf-8') as f:
                            # 读取前3000字符（包含标题、目录、概述等关键信息）
                            preview = f.read(3000)
                        preview_lower = preview.lower()
                        
                        # 统计关键词在内容中的出现次数和位置
                        for keyword in keywords:
                            kw_lower = keyword.lower()
                            count = preview_lower.count(kw_lower)
                            if count > 0:
                                # 出现在前500字符（通常是标题/概述）权重更高
                                if kw_lower in preview_lower[:500]:
                                    content_matches += count * 15
                                else:
                                    content_matches += count * 8
                    except Exception as e:
                        logger.debug(f"读取文件预览失败 {md_file.name}: {e}")
                    
                    relevance_score += content_matches
                    
                    # 3. 标准编号匹配（特殊处理，如JR_T_0174）
                    std_number_matches = sum(1 for kw in keywords if any(c.isdigit() for c in kw) and kw in filename_lower)
                    if std_number_matches > 0:
                        relevance_score += std_number_matches * 25  # 标准编号匹配权重很高
                    
                    # 4. 文件大小调整（小文件略加分，但相关性优先）
                    # 文件大小在5000-15000字符之间最优
                    if 5000 <= file_size <= 15000:
                        size_bonus = 5
                    elif file_size < 5000:
                        size_bonus = 3
                    else:
                        size_bonus = max(0, (20000 - file_size) / 1000)  # 大文件略减分
                    
                    total_score = relevance_score + size_bonus
                    file_scores.append((md_file, total_score, relevance_score, file_size))
                    logger.debug(f"文件 {md_file.name}: 相关性={relevance_score:.1f}, 大小奖励={size_bonus:.1f}, 总分={total_score:.1f}, 大小={file_size}字节")
                
                # 按分数排序，分数高的优先
                file_scores.sort(key=lambda x: x[1], reverse=True)
                md_files_sorted = [f[0] for f in file_scores]
                
                # 记录排序结果（更详细的日志）
                top_files = [(f[0].name, f[1], f[2]) for f in file_scores[:5]]
                top_files_info = [f"{name} (总分={score:.1f}, 相关性={rel:.1f})" for name, score, rel in top_files]
                logger.info(f"文档排序结果（前5个）: {top_files_info}")
                if file_scores:
                    top_file = file_scores[0]
                    logger.info(f"最高分文档: {top_file[0].name} (总分={top_file[1]:.2f}, 相关性={top_file[2]:.2f}, 大小={top_file[3]}字节)")
            else:
                # 没有问题时，按文件大小排序，优先读取较小的文件
                md_files_sorted = sorted(md_files, key=lambda f: f.stat().st_size)
            
            # 如果有用户问题，确保至少读取最相关的文档（即使很大）
            # 对于高相关性文档，至少读取3000字符以确保包含关键信息
            min_chars_per_doc = 3000 if user_query else 0
            
            for md_file in md_files_sorted:
                try:
                    # 读取MD文件内容
                    with open(md_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # 跳过文件头（YAML front matter）
                    if content.startswith('---'):
                        parts = content.split('---', 2)
                        if len(parts) >= 3:
                            content = parts[2].strip()
                    
                    # 添加文档标题
                    doc_title = md_file.stem
                    
                    # 检查是否超过最大字符数
                    content_size = len(content)
                    remaining = max_chars - total_chars
                    
                    # 如果文档很大，但还有足够空间，至少读取一部分
                    if content_size > remaining:
                        if remaining > min_chars_per_doc:
                            # 读取文档的关键部分（开头+中间+结尾）
                            if content_size > remaining:
                                # 优先读取开头部分（通常包含概述和目录）
                                chunk_size = remaining - 200  # 预留标题空间
                                # 尝试读取开头和关键部分
                                if chunk_size > 1000:
                                    # 读取开头60% + 结尾40%
                                    start_chunk = content[:int(chunk_size * 0.6)]
                                    end_chunk = content[-int(chunk_size * 0.4):]
                                    content = start_chunk + "\n\n...(中间内容已省略)...\n\n" + end_chunk
                                else:
                                    content = content[:chunk_size]
                            
                            formatted_content = f"\n\n## 文档: {doc_title}\n\n{content}\n\n...(文档内容已截断，因超出上下文限制)\n\n"
                            all_content.append(formatted_content)
                            total_chars += len(formatted_content)
                            logger.info(f"已读取文件 {md_file.name} 的部分内容 ({len(formatted_content)} 字符)，总字符数: {total_chars}")
                        else:
                            logger.info(f"剩余空间不足 ({remaining} 字符)，停止读取更多文档")
                            break
                    else:
                        # 文档可以完整读取
                        formatted_content = f"\n\n## 文档: {doc_title}\n\n{content}\n\n"
                        all_content.append(formatted_content)
                        total_chars += len(formatted_content)
                        logger.info(f"已完整读取文件: {md_file.name}, 字符数: {len(content)}")
                    
                    # 如果已经达到限制，停止读取
                    if total_chars >= max_chars:
                        logger.info(f"已达到字符限制 {max_chars}，停止读取更多文档")
                        break
                    
                except Exception as e:
                    logger.error(f"读取文件失败 {md_file.name}: {e}", exc_info=True)
                    continue
            
            # 合并所有内容
            combined_content = "\n".join(all_content)
            
            # 最终检查：如果仍然超过限制，进行截断
            if len(combined_content) > max_chars:
                logger.warning(f"合并后内容仍然超过限制 ({len(combined_content)} > {max_chars})，进行截断")
                combined_content = combined_content[:max_chars] + "\n\n...(内容已截断，因超出上下文限制)"
            
            logger.info(f"成功读取 {len(all_content)} 个文档，总字符数: {len(combined_content)}")
            
            return combined_content
                
        except Exception as e:
            logger.error(f"读取知识库文档失败: {e}", exc_info=True)
            return ""
    
    def read_knowledge_base_summary(
        self,
        user_id: str,
        base_id: str = "default"
    ) -> Dict[str, Any]:
        """
        获取知识库摘要信息
        
        Returns:
            包含文件列表和统计信息的字典
        """
        try:
            import os
            base_dir = Path(os.getcwd())
            if base_dir.name == "main-app" and (base_dir.parent / "main-app").exists():
                base_dir = base_dir.parent.parent
            knowledge_path = base_dir / "services" / "main-app" / "data" / "knowledge" / user_id / base_id
            
            if not knowledge_path.exists():
                return {
                    "file_count": 0,
                    "files": []
                }
            
            md_files = list(knowledge_path.glob("*.md"))
            
            return {
                "file_count": len(md_files),
                "files": [f.name for f in sorted(md_files)]
            }
        except Exception as e:
            logger.error(f"获取知识库摘要失败: {e}")
            return {
                "file_count": 0,
                "files": []
            }


# 创建单例
knowledge_reader_service = KnowledgeReaderService()

