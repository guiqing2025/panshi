#!/usr/bin/env python3
"""
创建测试DOCX文档
"""

import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

def create_test_docx():
    """创建测试DOCX文档"""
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
        
        # 添加列表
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
        output_path = "/home/qwkj/drass/test_document.docx"
        doc.save(output_path)
        
        print(f"✅ 测试DOCX文档创建成功: {output_path}")
        print(f"   文件大小: {os.path.getsize(output_path)} 字节")
        
        return output_path
        
    except Exception as e:
        print(f"❌ 创建测试文档失败: {e}")
        return None

def test_docx_content(file_path):
    """测试DOCX文档内容"""
    try:
        from docx import Document
        
        doc = Document(file_path)
        text_content = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text.strip())
        
        result = "\n\n".join(text_content)
        print(f"\n📖 文档内容预览:")
        print(f"   文本长度: {len(result)} 字符")
        print(f"   段落数: {len(text_content)} 个")
        print(f"\n📝 内容:")
        print(result)
        
        return result
        
    except Exception as e:
        print(f"❌ 读取文档内容失败: {e}")
        return None

if __name__ == "__main__":
    # 创建测试文档
    file_path = create_test_docx()
    
    if file_path:
        # 测试文档内容
        test_docx_content(file_path)