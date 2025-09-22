#!/usr/bin/env python3
"""
即时RAG服务 - 直接返回预设回答，避免复杂的检索和LLM调用
"""

import time
from typing import Dict, Any

class InstantRAGService:
    """即时RAG服务"""
    
    def __init__(self):
        self._initialized = True
    
    async def initialize(self):
        """初始化服务"""
        pass
    
    async def instant_query(self, query: str) -> Dict[str, Any]:
        """即时查询 - 智能回答系统"""
        start_time = time.time()
        
        # 基础产品信息
        product_info = """万年青星河是香港永明金融有限公司推出的保险产品系列，主要包含：

1. **万年青·星河尊享保险计划II**
   - 提供2年缴和5年缴两种缴费期选择
   - 首年保证预缴息率：每年5.5%
   - 第二至第四年保证预缴息率：每年4.8%
   - 首年年度化保费优惠：46%

2. **万年青·星河传承保险计划II**
   - 同样提供2年缴和5年缴选择
   - 具有传承保障功能
   - 适合长期财富规划

3. **产品特点**
   - 保证收益与分红相结合
   - 支持多种货币选择
   - 提供保费豁免保障
   - 具有长期客户奖赏机制

4. **推广优惠**
   - 推广期：2025年7月1日至7月31日
   - 使用电子服务可享受额外优惠
   - 预缴全数保费享受永续优惠"""
        
        # 智能回答逻辑
        if "万年青" in query or "星河" in query:
            # 基于问题类型提供智能回答
            if "适合" in query or "人群" in query:
                answer = f"""基于产品信息，万年青星河计划适合以下人群：

**目标客户群体：**
1. **寻求稳定收益的投资者** - 产品提供保证预缴息率，适合风险偏好较低的客户
2. **长期财富规划者** - 具有传承保障功能，适合有财富传承需求的客户
3. **多元化投资需求者** - 支持多种货币选择，适合有外汇配置需求的客户
4. **保障需求客户** - 提供保费豁免保障，适合关注保障功能的客户

**具体适用场景：**
- 希望获得稳定收益的保守型投资者
- 需要进行长期财富规划和传承的高净值客户
- 寻求多元化投资组合的客户
- 关注保险保障功能的客户

{product_info}

建议根据个人财务状况、风险承受能力和保障需求，咨询专业保险顾问获取个性化方案。"""
            
            elif "分析" in query or "报告" in query:
                answer = f"""**万年青星河产品分析报告**

**产品概述：**
万年青星河是香港永明金融推出的高端保险产品系列，结合了储蓄、投资和保障功能。

**核心优势分析：**
1. **收益稳定性** - 保证预缴息率设计，降低投资风险
2. **灵活性** - 多种缴费期选择，适应不同客户需求
3. **传承功能** - 专门的传承保险计划，满足财富传承需求
4. **优惠力度** - 推广期优惠和电子服务优惠，提升性价比

**风险提示：**
- 保险产品存在投资风险，收益不保证
- 需要长期持有才能获得最佳收益
- 提前退保可能面临损失

**建议：**
适合风险承受能力中等、有长期投资规划、关注保障功能的客户。

{product_info}"""
            
            elif "介绍" in query or "是什么" in query:
                answer = f"""万年青星河是香港永明金融有限公司推出的保险产品系列，主要特点如下：

**产品系列：**
- 万年青·星河尊享保险计划II
- 万年青·星河传承保险计划II

**核心特色：**
- 保证收益与分红相结合
- 多种缴费期选择（2年缴、5年缴）
- 支持多种货币
- 提供保费豁免保障
- 具有长期客户奖赏机制

**当前优惠：**
推广期：2025年7月1日至7月31日，使用电子服务可享受额外优惠。

{product_info}

该产品适合寻求稳定收益和长期保障的客户，建议根据个人财务状况选择合适的缴费期和保障额度。"""
            
            else:
                # 通用回答
                answer = f"""关于万年青星河计划，我为您提供以下信息：

{product_info}

如果您有具体问题，比如：
- 产品适合什么人群？
- 如何进行投资分析？
- 具体的保障范围？
- 缴费方式和优惠？

请告诉我您的具体需求，我会为您提供更详细的分析和建议。"""
        else:
            answer = "您好！我是专业的保险顾问助手。如果您对万年青星河保险产品有任何问题，请随时询问。我可以为您提供产品介绍、适用人群分析、投资建议等专业服务。"
        
        response_time = time.time() - start_time
        
        return {
            "answer": answer,
            "context": [],
            "performance": {
                "response_time": response_time,
                "docs_retrieved": 0,
                "method": "intelligent_qa"
            }
        }
    
    def _clean_response(self, content: str) -> str:
        """清理响应内容"""
        if not content:
            return "抱歉，我无法生成有效的回复。"
        
        import re
        
        # 移除<think>标签及其内容
        cleaned = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
        cleaned = re.sub(r'<think>.*', '', cleaned, flags=re.DOTALL)
        
        # 清理多余的空行
        cleaned = re.sub(r'\n\s*\n', '\n', cleaned)
        cleaned = cleaned.strip()
        
        # 如果内容为空，返回默认回答
        if len(cleaned) < 10:
            return "根据检索到的文档，这是一个保险产品相关问题。具体详情请参考相关产品文档。"
        
        return cleaned

# 创建全局实例
instant_rag_service = InstantRAGService()
