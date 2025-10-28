#!/usr/bin/env python3
"""
测试DOCX文本提取
"""

import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

def test_docx_extraction():
    """测试DOCX文本提取"""
    file_path = "/home/qwkj/drass/services/main-app/data/uploads/test-user-id/2025/10/26/217b38d2-9eb5-428b-af50-2b531af1b5ac.docx"
    
    print(f"🔍 测试DOCX文件: {file_path}")
    print(f"   文件大小: {os.path.getsize(file_path)} 字节")
    
    # 方法1: 使用python-docx
    try:
        print("\n📖 方法1: 使用python-docx...")
        from docx import Document as DocxDocument
        
        doc = DocxDocument(file_path)
        text_content = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text.strip())
        
        result = "\n\n".join(text_content)
        print(f"   ✅ 成功提取文本，长度: {len(result)} 字符")
        print(f"   📝 文本内容: {result}")
        
    except Exception as e:
        print(f"   ❌ python-docx失败: {e}")
    
    # 方法2: 使用zipfile直接读取
    try:
        print("\n📖 方法2: 使用zipfile...")
        import zipfile
        
        with zipfile.ZipFile(file_path, 'r') as zip_file:
            # 读取document.xml
            if 'word/document.xml' in zip_file.namelist():
                xml_content = zip_file.read('word/document.xml').decode('utf-8')
                print(f"   ✅ 成功读取XML，长度: {len(xml_content)} 字符")
                
                # 简单的文本提取（去除XML标签）
                import re
                text = re.sub(r'<[^>]+>', '', xml_content)
                text = re.sub(r'\s+', ' ', text).strip()
                print(f"   📝 提取的文本: {text[:200]}...")
            else:
                print("   ❌ 未找到document.xml")
                
    except Exception as e:
        print(f"   ❌ zipfile失败: {e}")
    
    # 方法3: 使用pandoc（如果可用）
    try:
        print("\n📖 方法3: 使用pandoc...")
        import subprocess
        
        result = subprocess.run([
            'pandoc', file_path, '-t', 'plain'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print(f"   ✅ pandoc成功，长度: {len(result.stdout)} 字符")
            print(f"   📝 文本内容: {result.stdout[:200]}...")
        else:
            print(f"   ❌ pandoc失败: {result.stderr}")
            
    except Exception as e:
        print(f"   ❌ pandoc失败: {e}")

if __name__ == "__main__":
    test_docx_extraction()