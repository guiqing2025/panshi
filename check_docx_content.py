#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查docx文件内容中是否包含阜阳市
"""

import os
import sys
from pathlib import Path

def check_docx_content(file_path, search_term):
    """检查docx文件内容"""
    try:
        # 尝试使用python-docx库
        try:
            from docx import Document
            doc = Document(file_path)
            content = ""
            for para in doc.paragraphs:
                content += para.text + "\n"
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        content += cell.text + "\n"
            
            if search_term in content:
                print(f"\n✓ 找到: {file_path}")
                # 查找包含搜索词的段落
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if search_term in line:
                        start = max(0, i-2)
                        end = min(len(lines), i+3)
                        context = '\n'.join(lines[start:end])
                        print(f"\n上下文 ({i+1}行):")
                        print(context)
                        print("-" * 80)
                return True
        except ImportError:
            print("未安装python-docx，尝试其他方法...")
            
            # 尝试使用zipfile读取docx内容（docx是zip格式）
            import zipfile
            import xml.etree.ElementTree as ET
            
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                # 读取主文档内容
                try:
                    xml_content = zip_file.read('word/document.xml')
                    root = ET.fromstring(xml_content)
                    
                    # 提取所有文本
                    namespaces = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
                    texts = []
                    for text_elem in root.iter():
                        if text_elem.tag.endswith('}t'):  # 文本元素
                            if text_elem.text:
                                texts.append(text_elem.text)
                    
                    content = ''.join(texts)
                    
                    if search_term in content:
                        print(f"\n✓ 找到: {file_path}")
                        # 查找位置
                        pos = content.find(search_term)
                        start = max(0, pos - 100)
                        end = min(len(content), pos + len(search_term) + 100)
                        context = content[start:end]
                        print(f"\n上下文:")
                        print(context)
                        print("-" * 80)
                        return True
                except Exception as e:
                    print(f"读取docx文件时出错: {e}")
                    
    except Exception as e:
        print(f"检查文件 {file_path} 时出错: {e}")
    
    return False

def main():
    search_term = "阜阳市"
    
    # 检查所有docx文件
    docx_file = "/home/qwkj/drass/services/main-app/data/uploads/test-user-id/2025/10/26/fee6ac3f-f309-46a8-a98c-5d2919f66364.docx"
    
    if os.path.exists(docx_file):
        print(f"正在检查: {docx_file}")
        check_docx_content(docx_file, search_term)
    else:
        print(f"文件不存在: {docx_file}")
    
    # 检查所有上传的docx文件
    upload_dir = "/home/qwkj/drass/services/main-app/data/uploads"
    if os.path.exists(upload_dir):
        print(f"\n搜索目录: {upload_dir}")
        for root, dirs, files in os.walk(upload_dir):
            for file in files:
                if file.endswith('.docx'):
                    file_path = os.path.join(root, file)
                    print(f"\n检查: {file_path}")
                    found = check_docx_content(file_path, search_term)
                    if not found:
                        print("  未找到匹配")

if __name__ == "__main__":
    main()

