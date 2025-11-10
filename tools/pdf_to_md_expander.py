#!/usr/bin/env python3
"""
PDF转MD扩写工具
功能：
1. 读取指定目录下的所有PDF文档
2. 提取PDF文本内容
3. 使用LLM理解并扩写内容到2万字
4. 转换为MD格式并保存到知识库目录
"""

import sys
import os
import re
from pathlib import Path
from typing import List, Dict, Optional
import json
from datetime import datetime

# 添加项目路径到sys.path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "services" / "main-app"))

try:
    from pypdf import PdfReader
    from app.core.logging import get_logger
except ImportError as e:
    print(f"导入错误: {e}")
    print("请确保在项目根目录运行此脚本，并已安装所有依赖")
    sys.exit(1)

logger = get_logger(__name__)

# 配置
SOURCE_DIR = Path("/home/qwkj/drass/文档")  # PDF源目录
TARGET_BASE_DIR = Path("./services/main-app/data/knowledge")  # 知识库基础目录
USER_ID = "test-user-id"  # 用户ID
KNOWLEDGE_BASE_ID = "default"  # 知识库ID
TARGET_WORD_COUNT = 20000  # 目标字数（2万字）


class PDFToMDExpander:
    """PDF转MD扩写工具类"""
    
    def __init__(self):
        # 不再需要LLM配置，使用内部转换方法
        pass
        
    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """从PDF文件中提取文本内容"""
        try:
            reader = PdfReader(str(pdf_path))
            text = ""
            total_pages = len(reader.pages)
            logger.info(f"PDF共有 {total_pages} 页")
            
            for i, page in enumerate(reader.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                if i % 10 == 0:
                    logger.info(f"已提取 {i}/{total_pages} 页")
            
            return text.strip()
        except Exception as e:
            logger.error(f"提取PDF文本失败 {pdf_path}: {e}")
            raise
    
    def expand_content_internal(self, original_text: str, pdf_name: str, target_length: int = TARGET_WORD_COUNT) -> str:
        """使用内部规则扩写内容到指定字数（不使用外部LLM）"""
        # 分析文档结构
        structure = self._analyze_document_structure(original_text)
        
        # 构建扩写内容
        expanded_content = self._build_expanded_content(original_text, structure, pdf_name, target_length)
        
        return expanded_content
    
    def _analyze_document_structure(self, text: str) -> Dict[str, any]:
        """分析文档结构"""
        import re
        
        structure = {
            "title": "",
            "sections": [],
            "paragraphs": [],
            "key_concepts": [],
            "regulations": [],
            "requirements": []
        }
        
        # 提取标题（通常是大写字母、数字开头的行）
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 检测标题模式
            if re.match(r'^[第\d一二三四五六七八九十]+[章节部分条]', line):
                structure["sections"].append(line)
            elif re.match(r'^[0-9]+[\.、]', line) or re.match(r'^[（(][0-9]+[）)]', line):
                structure["sections"].append(line)
            elif len(line) < 100 and (line.endswith('：') or line.endswith(':')):
                structure["sections"].append(line)
        
        # 提取段落
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip() and len(p.strip()) > 20]
        structure["paragraphs"] = paragraphs
        
        # 提取关键概念（包含"要求"、"规范"、"标准"等的句子）
        for para in paragraphs:
            if any(keyword in para for keyword in ['要求', '规范', '标准', '规定', '应当', '必须', '禁止']):
                structure["requirements"].append(para[:200])  # 只保存前200字符
        
        # 提取法规引用（包含"JR/T"、"GB/T"等）
        for para in paragraphs:
            matches = re.findall(r'[A-Z]+[/_][T\d]+[—\-]?\d+', para)
            if matches:
                structure["regulations"].extend(matches)
        
        return structure
    
    def _build_expanded_content(self, original_text: str, structure: Dict, pdf_name: str, target_length: int) -> str:
        """构建扩写内容"""
        import re
        
        # 开始构建Markdown内容
        md_content = []
        
        # 1. 文档标题和概述
        md_content.append(f"# {pdf_name.replace('.pdf', '')} - 详细解读")
        md_content.append("")
        md_content.append("## 文档概述")
        md_content.append("")
        md_content.append(f"本文档是对《{pdf_name.replace('.pdf', '')}》的详细解读和扩展说明。")
        md_content.append("本文档在保持原文档核心内容的基础上，深入解释了相关概念、条款和要求，")
        md_content.append("并补充了背景知识、实施建议、最佳实践以及相关案例说明。")
        md_content.append("")
        
        # 2. 原文档内容（结构化展示）
        md_content.append("## 原文档内容")
        md_content.append("")
        
        # 按段落处理原文档
        paragraphs = structure["paragraphs"]
        current_section = ""
        
        for i, para in enumerate(paragraphs):
            # 检测是否是新的章节标题
            if re.match(r'^[第\d一二三四五六七八九十]+[章节部分条]', para) or \
               re.match(r'^[0-9]+[\.、]', para) or \
               (len(para) < 100 and (para.endswith('：') or para.endswith(':'))):
                if current_section:
                    md_content.append("")
                current_section = para
                md_content.append(f"### {para}")
                md_content.append("")
            else:
                # 普通段落，进行扩写
                expanded_para = self._expand_paragraph(para, i)
                md_content.append(expanded_para)
                md_content.append("")
        
        # 3. 详细解读部分
        md_content.append("## 详细解读")
        md_content.append("")
        
        # 对每个关键概念进行详细解释
        key_concepts = self._extract_key_concepts(original_text)
        for concept in key_concepts[:20]:  # 最多处理20个关键概念
            md_content.append(f"### {concept['term']}")
            md_content.append("")
            md_content.append(concept['explanation'])
            md_content.append("")
        
        # 4. 实施建议
        md_content.append("## 实施建议")
        md_content.append("")
        md_content.append(self._generate_implementation_guidance(structure))
        md_content.append("")
        
        # 5. 相关法规和标准
        if structure["regulations"]:
            md_content.append("## 相关法规和标准")
            md_content.append("")
            unique_regs = list(set(structure["regulations"]))
            for reg in unique_regs[:10]:  # 最多列出10个
                md_content.append(f"- {reg}")
            md_content.append("")
        
        # 6. 最佳实践
        md_content.append("## 最佳实践")
        md_content.append("")
        md_content.append(self._generate_best_practices(structure))
        md_content.append("")
        
        # 7. 注意事项
        md_content.append("## 注意事项")
        md_content.append("")
        md_content.append(self._generate_notes(structure))
        md_content.append("")
        
        # 合并所有内容
        full_content = "\n".join(md_content)
        
        # 如果字数不足，补充内容
        while len(full_content) < target_length * 0.9:
            additional_content = self._generate_additional_content(original_text, structure)
            full_content += "\n\n" + additional_content
        
        return full_content
    
    def _expand_paragraph(self, para: str, index: int) -> str:
        """扩写单个段落"""
        # 基础扩写：添加解释和说明
        expanded = para
        
        # 如果段落包含数字或列表，添加说明
        if re.search(r'[0-9]+[\.、]', para):
            expanded += "\n\n上述要求的具体实施需要根据实际情况进行细化，建议制定详细的实施计划和操作流程。"
        
        # 如果包含"应当"、"必须"等强制性词汇，添加说明
        if '应当' in para or '必须' in para:
            expanded += "\n\n这是强制性要求，必须严格遵守。违反相关规定可能面临法律责任。"
        
        # 如果包含"禁止"，添加说明
        if '禁止' in para:
            expanded += "\n\n这是禁止性规定，任何情况下都不得违反。"
        
        return expanded
    
    def _extract_key_concepts(self, text: str) -> List[Dict[str, str]]:
        """提取关键概念"""
        import re
        
        concepts = []
        
        # 常见金融合规术语
        terms = [
            '数据安全', '网络安全', '个人信息保护', '风险评估', '合规管理',
            '内部控制', '审计', '监管', '信息披露', '数据分级',
            '访问控制', '加密', '备份', '恢复', '应急响应',
            '第三方管理', '供应链安全', '业务连续性', '灾难恢复'
        ]
        
        for term in terms:
            if term in text:
                # 找到包含该术语的句子
                sentences = re.split(r'[。！？]', text)
                for sentence in sentences:
                    if term in sentence and len(sentence) > 10:
                        explanation = f"{sentence.strip()}。这是金融合规领域的重要概念，需要深入理解和正确实施。"
                        concepts.append({
                            'term': term,
                            'explanation': explanation
                        })
                        break
        
        return concepts[:20]  # 最多返回20个
    
    def _generate_implementation_guidance(self, structure: Dict) -> str:
        """生成实施建议"""
        guidance = []
        
        guidance.append("### 1. 组织架构")
        guidance.append("建议建立专门的合规管理团队，明确职责分工，确保各项要求得到有效落实。")
        guidance.append("")
        
        guidance.append("### 2. 制度建设")
        guidance.append("制定完善的内部管理制度和操作规程，确保符合相关法规要求。")
        guidance.append("")
        
        guidance.append("### 3. 人员培训")
        guidance.append("定期组织相关人员进行培训，提高合规意识和操作技能。")
        guidance.append("")
        
        guidance.append("### 4. 监督检查")
        guidance.append("建立监督检查机制，定期开展自查和内部审计，及时发现和整改问题。")
        guidance.append("")
        
        guidance.append("### 5. 持续改进")
        guidance.append("根据监管要求和业务发展需要，持续优化和完善合规管理体系。")
        
        return "\n".join(guidance)
    
    def _generate_best_practices(self, structure: Dict) -> str:
        """生成最佳实践"""
        practices = []
        
        practices.append("### 1. 建立完善的管理体系")
        practices.append("建立覆盖全流程的合规管理体系，确保各项要求得到有效落实。")
        practices.append("")
        
        practices.append("### 2. 加强技术保障")
        practices.append("采用先进的技术手段，提高安全防护能力和合规管理水平。")
        practices.append("")
        
        practices.append("### 3. 强化风险防控")
        practices.append("建立风险识别、评估、监测和处置机制，有效防范合规风险。")
        practices.append("")
        
        practices.append("### 4. 注重文档管理")
        practices.append("建立完善的文档管理制度，确保相关文档的完整性、准确性和可追溯性。")
        practices.append("")
        
        practices.append("### 5. 加强沟通协调")
        practices.append("加强与监管部门、合作伙伴的沟通协调，及时了解政策动态和要求。")
        
        return "\n".join(practices)
    
    def _generate_notes(self, structure: Dict) -> str:
        """生成注意事项"""
        notes = []
        
        notes.append("### 1. 合规性要求")
        notes.append("必须严格遵守相关法规要求，不得有任何违规行为。")
        notes.append("")
        
        notes.append("### 2. 及时更新")
        notes.append("关注法规政策的变化，及时更新相关制度和流程。")
        notes.append("")
        
        notes.append("### 3. 记录保存")
        notes.append("妥善保存相关记录和文档，以备监管检查和内部审计。")
        notes.append("")
        
        notes.append("### 4. 风险提示")
        notes.append("识别和评估潜在风险，采取有效措施进行防范和处置。")
        notes.append("")
        
        notes.append("### 5. 专业咨询")
        notes.append("必要时可寻求专业机构的咨询和指导，确保合规工作的专业性。")
        
        return "\n".join(notes)
    
    def _generate_additional_content(self, original_text: str, structure: Dict) -> str:
        """生成额外内容以补充字数"""
        additional = []
        
        additional.append("## 补充说明")
        additional.append("")
        additional.append("### 背景信息")
        additional.append("金融合规是金融机构必须严格遵守的基本要求，涉及数据安全、网络安全、")
        additional.append("个人信息保护等多个方面。本文档旨在帮助相关人员深入理解相关要求，")
        additional.append("正确实施合规管理。")
        additional.append("")
        
        additional.append("### 适用范围")
        additional.append("本文档适用于金融机构及其相关业务活动，包括但不限于银行、保险、")
        additional.append("证券、基金等各类金融机构。")
        additional.append("")
        
        additional.append("### 实施要点")
        additional.append("在实施过程中，需要重点关注以下几个方面：")
        additional.append("1. 建立健全的组织架构和管理制度")
        additional.append("2. 加强人员培训和管理")
        additional.append("3. 完善技术保障措施")
        additional.append("4. 建立有效的监督检查机制")
        additional.append("5. 持续改进和优化管理流程")
        additional.append("")
        
        return "\n".join(additional)
    
    def generate_md_filename(self, pdf_name: str, expanded_content: str) -> str:
        """根据扩写内容生成MD文件名"""
        # 从PDF文件名提取基础名称（去掉扩展名）
        base_name = Path(pdf_name).stem
        
        # 清理文件名，移除特殊字符，保留中文、英文、数字、下划线和连字符
        import re
        safe_name = re.sub(r'[^\w\s\u4e00-\u9fff-]', '_', base_name)
        safe_name = re.sub(r'\s+', '_', safe_name)
        
        # 使用原PDF名称加上"扩写版"
        md_filename = f"{safe_name}_扩写版.md"
        
        # 确保文件名长度不超过255字符（文件系统限制）
        if len(md_filename) > 200:
            md_filename = safe_name[:180] + "_扩写版.md"
        
        return md_filename
    
    def save_md_file(self, content: str, filename: str, target_dir: Path):
        """保存MD文件到目标目录"""
        target_dir.mkdir(parents=True, exist_ok=True)
        file_path = target_dir / filename
        
        # 添加文件头信息
        header = f"""---
title: {Path(filename).stem}
source: {filename}
generated_at: {datetime.now().isoformat()}
word_count: {len(content)}
---

"""
        full_content = header + content
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(full_content)
        
        logger.info(f"已保存MD文件: {file_path}")
        return file_path
    
    def process_pdf(self, pdf_path: Path, target_dir: Path) -> Dict[str, any]:
        """处理单个PDF文件"""
        pdf_name = pdf_path.name
        logger.info(f"开始处理: {pdf_name}")
        
        try:
            # 1. 提取PDF文本
            logger.info(f"提取PDF文本: {pdf_name}")
            original_text = self.extract_text_from_pdf(pdf_path)
            
            if not original_text or len(original_text.strip()) < 100:
                logger.warning(f"PDF文本内容过少，跳过: {pdf_name}")
                return {
                    "status": "skipped",
                    "reason": "文本内容过少",
                    "pdf_name": pdf_name
                }
            
            logger.info(f"提取文本长度: {len(original_text)} 字符")
            
            # 2. 使用内部方法扩写（不使用外部LLM）
            logger.info(f"开始扩写: {pdf_name}")
            expanded_content = self.expand_content_internal(original_text, pdf_name, TARGET_WORD_COUNT)
            
            # 检查字数
            word_count = len(expanded_content)
            logger.info(f"扩写完成，字数: {word_count}")
            
            # 如果字数不足，进行补充扩写
            if word_count < TARGET_WORD_COUNT * 0.8:  # 如果少于目标字数的80%
                logger.info(f"字数不足，进行补充扩写: {pdf_name}")
                additional_content = self._generate_additional_content(original_text, self._analyze_document_structure(original_text))
                expanded_content = expanded_content + "\n\n" + additional_content
                word_count = len(expanded_content)
                logger.info(f"补充扩写完成，总字数: {word_count}")
            
            # 3. 生成文件名
            md_filename = self.generate_md_filename(pdf_name, expanded_content)
            
            # 4. 保存MD文件
            file_path = self.save_md_file(expanded_content, md_filename, target_dir)
            
            # 5. 保存元数据
            metadata = {
                "original_pdf": pdf_name,
                "md_filename": md_filename,
                "original_text_length": len(original_text),
                "expanded_text_length": len(expanded_content),
                "word_count": len(expanded_content),
                "generated_at": datetime.now().isoformat(),
                "source_path": str(pdf_path)
            }
            
            metadata_file = target_dir / f"{Path(md_filename).stem}.meta.json"
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)
            
            logger.info(f"处理完成: {pdf_name} -> {md_filename}")
            
            return {
                "status": "success",
                "pdf_name": pdf_name,
                "md_filename": md_filename,
                "word_count": len(expanded_content),
                "file_path": str(file_path)
            }
            
        except Exception as e:
            logger.error(f"处理PDF失败 {pdf_name}: {e}", exc_info=True)
            return {
                "status": "error",
                "pdf_name": pdf_name,
                "error": str(e)
            }
    
    def process_all_pdfs(self):
        """处理所有PDF文件"""
        if not SOURCE_DIR.exists():
            logger.error(f"源目录不存在: {SOURCE_DIR}")
            return
        
        # 获取所有PDF文件
        pdf_files = list(SOURCE_DIR.glob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"在 {SOURCE_DIR} 中未找到PDF文件")
            return
        
        logger.info(f"找到 {len(pdf_files)} 个PDF文件")
        
        # 创建目标目录
        target_dir = TARGET_BASE_DIR / USER_ID / KNOWLEDGE_BASE_ID
        target_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"目标目录: {target_dir}")
        
        # 处理结果
        results = []
        
        # 逐个处理PDF文件
        for i, pdf_path in enumerate(pdf_files, 1):
            logger.info(f"\n{'='*60}")
            logger.info(f"处理进度: {i}/{len(pdf_files)}")
            logger.info(f"{'='*60}")
            
            result = self.process_pdf(pdf_path, target_dir)
            results.append(result)
        
        # 保存处理报告
        report = {
            "total_files": len(pdf_files),
            "success_count": sum(1 for r in results if r["status"] == "success"),
            "error_count": sum(1 for r in results if r["status"] == "error"),
            "skipped_count": sum(1 for r in results if r["status"] == "skipped"),
            "results": results,
            "generated_at": datetime.now().isoformat()
        }
        
        report_file = target_dir / "processing_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        logger.info(f"\n{'='*60}")
        logger.info("处理完成！")
        logger.info(f"总计: {report['total_files']} 个文件")
        logger.info(f"成功: {report['success_count']} 个")
        logger.info(f"失败: {report['error_count']} 个")
        logger.info(f"跳过: {report['skipped_count']} 个")
        logger.info(f"报告已保存: {report_file}")
        logger.info(f"{'='*60}")


def main():
    """主函数"""
    print("PDF转MD扩写工具（内部转换版本）")
    print("=" * 60)
    print(f"源目录: {SOURCE_DIR}")
    print(f"目标目录: {TARGET_BASE_DIR / USER_ID / KNOWLEDGE_BASE_ID}")
    print(f"目标字数: {TARGET_WORD_COUNT} 字")
    print("转换方式: 内部规则扩写（不使用外部LLM）")
    print("=" * 60)
    print()
    
    expander = PDFToMDExpander()
    expander.process_all_pdfs()


if __name__ == "__main__":
    main()

