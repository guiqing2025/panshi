#!/usr/bin/env python3
"""
测试增强的文档处理功能
"""

import asyncio
import sys
import os
import json
from datetime import datetime

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

from app.services.enhanced_document_processor_fixed import enhanced_document_processor

async def test_document_processing():
    """测试文档处理功能"""
    print("🧪 开始测试增强的文档处理功能")
    
    # 测试文档1：中文文档
    chinese_doc = """
    数据合规管理是企业信息化建设的重要组成部分。随着《数据安全法》和《个人信息保护法》的实施，
    企业需要建立完善的数据合规管理体系。
    
    数据合规管理的主要内容包括：
    1. 数据分类分级管理
    2. 数据安全风险评估
    3. 数据保护技术措施
    4. 数据合规审计
    
    企业应当根据法律法规要求，制定相应的数据合规管理制度，确保数据处理活动的合法性。
    同时，企业还需要定期进行数据合规检查，及时发现和整改合规风险。
    
    联系方式：
    邮箱：compliance@company.com
    电话：400-123-4567
    网址：https://www.company.com
    """
    
    # 测试文档2：英文文档
    english_doc = """
    Data compliance management is a critical component of enterprise information governance.
    With the implementation of GDPR, CCPA, and other data protection regulations,
    organizations must establish comprehensive data compliance frameworks.
    
    Key aspects of data compliance include:
    1. Data classification and categorization
    2. Privacy impact assessments
    3. Data protection by design and by default
    4. Regular compliance audits
    
    Organizations should implement appropriate technical and organizational measures
    to ensure data processing activities comply with applicable laws and regulations.
    Regular monitoring and assessment of compliance programs is essential for
    maintaining effective data governance.
    
    Contact Information:
    Email: privacy@organization.com
    Phone: +1-555-123-4567
    Website: https://www.organization.com
    """
    
    # 测试文档3：混合语言文档
    mixed_doc = """
    数据合规管理 Data Compliance Management
    
    随着全球数据保护法规的不断完善，企业需要建立comprehensive data governance framework。
    
    主要挑战包括：
    1. 数据分类分级 Data Classification
    2. 隐私影响评估 Privacy Impact Assessment
    3. 技术保护措施 Technical Safeguards
    4. 合规审计 Compliance Auditing
    
    企业应当implement appropriate measures to ensure compliance with applicable regulations。
    同时需要conduct regular assessments to identify and mitigate compliance risks。
    
    联系方式 Contact:
    邮箱 Email: info@company.com
    电话 Phone: 86-21-12345678
    """
    
    test_documents = [
        {
            "document_id": "doc_001",
            "text": chinese_doc,
            "filename": "数据合规管理指南.md",
            "file_type": "markdown",
            "user_id": "test_user"
        },
        {
            "document_id": "doc_002", 
            "text": english_doc,
            "filename": "Data_Compliance_Guide.md",
            "file_type": "markdown",
            "user_id": "test_user"
        },
        {
            "document_id": "doc_003",
            "text": mixed_doc,
            "filename": "混合语言文档.md",
            "file_type": "markdown", 
            "user_id": "test_user"
        }
    ]
    
    print(f"📄 准备处理 {len(test_documents)} 个测试文档")
    
    # 测试单个文档处理
    print("\n🔍 测试单个文档处理...")
    for i, doc_data in enumerate(test_documents, 1):
        print(f"\n--- 测试文档 {i}: {doc_data['filename']} ---")
        
        try:
            result = await enhanced_document_processor.process_document(
                document_id=doc_data["document_id"],
                text=doc_data["text"],
                filename=doc_data["filename"],
                file_type=doc_data["file_type"],
                user_id=doc_data["user_id"],
                chunk_size=500,
                chunk_overlap=50
            )
            
            print(f"✅ 处理成功")
            print(f"   语言: {result.language}")
            print(f"   分块数: {result.chunk_count}")
            print(f"   总词数: {result.total_words}")
            print(f"   处理时间: {result.processing_time:.3f}s")
            
            # 显示分块统计
            chunk_stats = enhanced_document_processor.get_chunk_statistics(result.chunks)
            print(f"   平均分块大小: {chunk_stats['avg_chunk_size']:.0f} 字符")
            print(f"   分块大小范围: {chunk_stats['min_chunk_size']} - {chunk_stats['max_chunk_size']} 字符")
            
            # 显示前几个分块的内容
            print(f"   前3个分块预览:")
            for j, chunk in enumerate(result.chunks[:3]):
                preview = chunk.content[:100] + "..." if len(chunk.content) > 100 else chunk.content
                print(f"     分块 {j+1}: {preview}")
            
            # 显示提取的实体
            entities = result.metadata.get("entities", {})
            if any(entities.values()):
                print(f"   提取的实体:")
                for entity_type, entity_list in entities.items():
                    if entity_list:
                        print(f"     {entity_type}: {entity_list}")
            
        except Exception as e:
            print(f"❌ 处理失败: {e}")
    
    # 测试批量处理
    print(f"\n🔄 测试批量文档处理...")
    try:
        batch_results = await enhanced_document_processor.batch_process_documents(
            documents=test_documents,
            chunk_size=800,
            chunk_overlap=100
        )
        
        print(f"✅ 批量处理完成")
        print(f"   成功处理: {len([r for r in batch_results if r.chunk_count > 0])} 个文档")
        print(f"   失败处理: {len([r for r in batch_results if r.chunk_count == 0])} 个文档")
        
        total_chunks = sum(r.chunk_count for r in batch_results)
        total_words = sum(r.total_words for r in batch_results)
        total_time = sum(r.processing_time for r in batch_results)
        
        print(f"   总分块数: {total_chunks}")
        print(f"   总词数: {total_words}")
        print(f"   总处理时间: {total_time:.3f}s")
        print(f"   平均处理时间: {total_time/len(batch_results):.3f}s/文档")
        
    except Exception as e:
        print(f"❌ 批量处理失败: {e}")
    
    # 测试不同分块参数
    print(f"\n⚙️ 测试不同分块参数...")
    test_doc = test_documents[0]
    
    chunk_configs = [
        {"chunk_size": 300, "chunk_overlap": 30, "name": "小分块"},
        {"chunk_size": 1000, "chunk_overlap": 100, "name": "中等分块"},
        {"chunk_size": 2000, "chunk_overlap": 200, "name": "大分块"}
    ]
    
    for config in chunk_configs:
        print(f"\n--- {config['name']} (大小: {config['chunk_size']}, 重叠: {config['chunk_overlap']}) ---")
        
        try:
            result = await enhanced_document_processor.process_document(
                document_id=f"test_{config['name']}",
                text=test_doc["text"],
                filename=test_doc["filename"],
                file_type=test_doc["file_type"],
                user_id=test_doc["user_id"],
                chunk_size=config["chunk_size"],
                chunk_overlap=config["chunk_overlap"]
            )
            
            chunk_stats = enhanced_document_processor.get_chunk_statistics(result.chunks)
            print(f"   分块数: {result.chunk_count}")
            print(f"   平均大小: {chunk_stats['avg_chunk_size']:.0f} 字符")
            print(f"   大小范围: {chunk_stats['min_chunk_size']} - {chunk_stats['max_chunk_size']} 字符")
            print(f"   处理时间: {result.processing_time:.3f}s")
            
        except Exception as e:
            print(f"❌ 测试失败: {e}")
    
    print(f"\n🎉 增强文档处理功能测试完成！")

async def main():
    """主函数"""
    try:
        await test_document_processing()
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
