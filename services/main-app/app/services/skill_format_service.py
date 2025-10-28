"""
Skill格式转换服务
将数据合规分析助手的输出转换为结构化的Skill格式
"""

import re
import json
import time
from typing import Dict, Any, List, Optional
from datetime import datetime

from app.models.skill_format import (
    SkillOutput, SkillStep, SkillTool, SkillMetric, SkillChecklist,
    SkillType, PriorityLevel, SkillFormatRequest, SkillFormatResponse
)


class SkillFormatService:
    """Skill格式转换服务"""
    
    def __init__(self):
        self.skill_templates = self._load_skill_templates()
    
    def _load_skill_templates(self) -> Dict[str, Dict[str, Any]]:
        """加载技能模板"""
        return {
            "compliance_analysis": {
                "skill_type": SkillType.ANALYSIS,
                "default_steps": [
                    "数据收集与整理",
                    "合规要求识别",
                    "风险点分析",
                    "合规性评估",
                    "结果总结与建议"
                ],
                "default_tools": [
                    "数据分类工具",
                    "合规检查清单",
                    "风险评估矩阵",
                    "文档管理系统"
                ],
                "default_metrics": [
                    "合规覆盖率",
                    "风险等级分布",
                    "问题发现数量",
                    "整改完成率"
                ]
            },
            "risk_assessment": {
                "skill_type": SkillType.ASSESSMENT,
                "default_steps": [
                    "风险识别",
                    "风险分析",
                    "风险评价",
                    "风险控制",
                    "风险监控"
                ],
                "default_tools": [
                    "风险识别工具",
                    "风险矩阵",
                    "影响分析工具",
                    "监控仪表板"
                ],
                "default_metrics": [
                    "风险等级",
                    "影响程度",
                    "发生概率",
                    "控制有效性"
                ]
            },
            "implementation_plan": {
                "skill_type": SkillType.IMPLEMENTATION,
                "default_steps": [
                    "需求分析",
                    "方案设计",
                    "资源准备",
                    "实施执行",
                    "效果验证"
                ],
                "default_tools": [
                    "项目管理工具",
                    "进度跟踪系统",
                    "质量检查工具",
                    "效果评估工具"
                ],
                "default_metrics": [
                    "实施进度",
                    "质量指标",
                    "成本控制",
                    "时间效率"
                ]
            }
        }
    
    async def convert_to_skill_format(
        self, 
        request: SkillFormatRequest
    ) -> SkillFormatResponse:
        """将内容转换为Skill格式"""
        start_time = time.time()
        
        try:
            # 分析内容类型
            skill_type = self._detect_skill_type(request.content, request.skill_type)
            
            # 提取结构化信息
            steps = self._extract_steps(request.content)
            tools = self._extract_tools(request.content) if request.include_tools else []
            metrics = self._extract_metrics(request.content) if request.include_metrics else []
            checklist = self._extract_checklist(request.content) if request.include_checklist else []
            
            # 生成技能输出
            skill_output = SkillOutput(
                skill_id=f"skill_{int(time.time())}",
                skill_name=self._generate_skill_name(request.content, skill_type),
                skill_type=skill_type,
                description=self._extract_description(request.content),
                objective=self._extract_objective(request.content),
                steps=steps,
                tools=tools,
                metrics=metrics,
                checklist=checklist,
                context=request.context,
                sources=self._extract_sources(request.content),
                tags=self._extract_tags(request.content),
                estimated_duration=self._estimate_duration(steps),
                difficulty_level=self._assess_difficulty(request.content),
                prerequisites=self._extract_prerequisites(request.content),
                success_criteria=self._extract_success_criteria(request.content),
                risk_factors=self._extract_risk_factors(request.content),
                mitigation_strategies=self._extract_mitigation_strategies(request.content)
            )
            
            processing_time = time.time() - start_time
            confidence_score = self._calculate_confidence_score(skill_output)
            
            return SkillFormatResponse(
                success=True,
                skill_output=skill_output,
                processing_time=processing_time,
                confidence_score=confidence_score
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            return SkillFormatResponse(
                success=False,
                error=str(e),
                processing_time=processing_time
            )
    
    def _detect_skill_type(self, content: str, specified_type: Optional[SkillType]) -> SkillType:
        """检测技能类型"""
        if specified_type:
            return specified_type
        
        content_lower = content.lower()
        
        # 关键词匹配
        if any(keyword in content_lower for keyword in ["分析", "评估", "检查", "审查"]):
            return SkillType.ANALYSIS
        elif any(keyword in content_lower for keyword in ["风险", "威胁", "漏洞", "安全"]):
            return SkillType.ASSESSMENT
        elif any(keyword in content_lower for keyword in ["建议", "推荐", "方案", "策略"]):
            return SkillType.RECOMMENDATION
        elif any(keyword in content_lower for keyword in ["实施", "执行", "部署", "操作"]):
            return SkillType.IMPLEMENTATION
        elif any(keyword in content_lower for keyword in ["监控", "跟踪", "观察", "监督"]):
            return SkillType.MONITORING
        elif any(keyword in content_lower for keyword in ["报告", "总结", "汇报", "文档"]):
            return SkillType.REPORTING
        else:
            return SkillType.ANALYSIS  # 默认类型
    
    def _extract_steps(self, content: str) -> List[SkillStep]:
        """提取实施步骤"""
        steps = []
        
        # 查找步骤模式
        step_patterns = [
            r'(\d+[\.、])\s*([^。\n]+)',
            r'[•·]\s*([^。\n]+)',
            r'-\s*([^。\n]+)',
            r'步骤\s*(\d+)[：:]\s*([^。\n]+)',
            r'第\s*(\d+)\s*步[：:]\s*([^。\n]+)'
        ]
        
        step_id = 1
        for pattern in step_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if isinstance(match, tuple):
                    title = match[1] if len(match) > 1 else match[0]
                else:
                    title = match
                
                if len(title.strip()) > 5:  # 过滤太短的匹配
                    step = SkillStep(
                        id=f"step_{step_id}",
                        title=title.strip(),
                        description=f"执行{title.strip()}",
                        action=f"按照要求{title.strip()}",
                        expected_outcome=f"完成{title.strip()}的目标",
                        priority=self._determine_priority(title)
                    )
                    steps.append(step)
                    step_id += 1
        
        # 如果没有找到步骤，使用默认步骤
        if not steps:
            template = self.skill_templates.get("compliance_analysis", {})
            default_steps = template.get("default_steps", ["数据收集", "分析处理", "结果输出"])
            for i, step_title in enumerate(default_steps, 1):
                step = SkillStep(
                    id=f"step_{i}",
                    title=step_title,
                    description=f"执行{step_title}",
                    action=f"按照要求{step_title}",
                    expected_outcome=f"完成{step_title}的目标"
                )
                steps.append(step)
        
        return steps
    
    def _extract_tools(self, content: str) -> List[SkillTool]:
        """提取所需工具"""
        tools = []
        
        # 查找工具模式
        tool_patterns = [
            r'使用\s*([^，。\n]+)',
            r'通过\s*([^，。\n]+)',
            r'借助\s*([^，。\n]+)',
            r'工具[：:]\s*([^。\n]+)',
            r'系统[：:]\s*([^。\n]+)'
        ]
        
        for pattern in tool_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                tool_name = match.strip()
                if len(tool_name) > 2 and len(tool_name) < 50:
                    tool = SkillTool(
                        name=tool_name,
                        type="compliance_tool",
                        description=f"用于{tool_name}的工具",
                        usage=f"按照标准流程使用{tool_name}",
                        requirements=["基本操作技能", "相关权限"]
                    )
                    tools.append(tool)
        
        # 添加默认工具
        if not tools:
            template = self.skill_templates.get("compliance_analysis", {})
            default_tools = template.get("default_tools", ["合规检查工具", "文档管理系统"])
            for tool_name in default_tools:
                tool = SkillTool(
                    name=tool_name,
                    type="compliance_tool",
                    description=f"用于{tool_name}的工具",
                    usage=f"按照标准流程使用{tool_name}",
                    requirements=["基本操作技能", "相关权限"]
                )
                tools.append(tool)
        
        return tools
    
    def _extract_metrics(self, content: str) -> List[SkillMetric]:
        """提取关键指标"""
        metrics = []
        
        # 查找指标模式
        metric_patterns = [
            r'(\d+(?:\.\d+)?%?)\s*([^，。\n]+)',
            r'指标[：:]\s*([^。\n]+)',
            r'KPI[：:]\s*([^。\n]+)',
            r'目标[：:]\s*([^。\n]+)'
        ]
        
        for pattern in metric_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if isinstance(match, tuple):
                    value = match[0]
                    name = match[1]
                else:
                    value = "待定"
                    name = match
                
                metric = SkillMetric(
                    name=name.strip(),
                    value=value,
                    status="pending",
                    description=f"监控{name.strip()}的指标"
                )
                metrics.append(metric)
        
        # 添加默认指标
        if not metrics:
            template = self.skill_templates.get("compliance_analysis", {})
            default_metrics = template.get("default_metrics", ["完成率", "质量指标", "效率指标"])
            for metric_name in default_metrics:
                metric = SkillMetric(
                    name=metric_name,
                    value="待定",
                    status="pending",
                    description=f"监控{metric_name}的指标"
                )
                metrics.append(metric)
        
        return metrics
    
    def _extract_checklist(self, content: str) -> List[SkillChecklist]:
        """提取检查清单"""
        checklist = []
        
        # 查找检查项模式
        checklist_patterns = [
            r'[✓√]\s*([^。\n]+)',
            r'[☐□]\s*([^。\n]+)',
            r'检查[：:]\s*([^。\n]+)',
            r'确认[：:]\s*([^。\n]+)'
        ]
        
        item_id = 1
        for pattern in checklist_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                item = SkillChecklist(
                    id=f"check_{item_id}",
                    title=match.strip(),
                    description=f"检查{match.strip()}",
                    required=True,
                    completed=False
                )
                checklist.append(item)
                item_id += 1
        
        # 添加默认检查项
        if not checklist:
            default_items = [
                "数据完整性检查",
                "合规性验证",
                "质量审核",
                "文档归档"
            ]
            for i, item_title in enumerate(default_items, 1):
                item = SkillChecklist(
                    id=f"check_{i}",
                    title=item_title,
                    description=f"检查{item_title}",
                    required=True,
                    completed=False
                )
                checklist.append(item)
        
        return checklist
    
    def _extract_description(self, content: str) -> str:
        """提取技能描述"""
        # 查找描述模式
        desc_patterns = [
            r'描述[：:]\s*([^。\n]+)',
            r'概述[：:]\s*([^。\n]+)',
            r'简介[：:]\s*([^。\n]+)'
        ]
        
        for pattern in desc_patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1).strip()
        
        # 使用内容的前100个字符作为描述
        return content[:100].strip() + "..." if len(content) > 100 else content.strip()
    
    def _extract_objective(self, content: str) -> str:
        """提取技能目标"""
        # 查找目标模式
        obj_patterns = [
            r'目标[：:]\s*([^。\n]+)',
            r'目的[：:]\s*([^。\n]+)',
            r'目标[是]\s*([^。\n]+)'
        ]
        
        for pattern in obj_patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1).strip()
        
        return "完成数据合规分析任务"
    
    def _extract_sources(self, content: str) -> List[Dict[str, Any]]:
        """提取信息来源"""
        sources = []
        
        # 查找来源模式
        source_patterns = [
            r'来源[：:]\s*([^。\n]+)',
            r'参考[：:]\s*([^。\n]+)',
            r'依据[：:]\s*([^。\n]+)'
        ]
        
        for pattern in source_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                source = {
                    "title": match.strip(),
                    "type": "document",
                    "url": "",
                    "description": f"参考{match.strip()}"
                }
                sources.append(source)
        
        return sources
    
    def _extract_tags(self, content: str) -> List[str]:
        """提取标签"""
        tags = []
        
        # 查找标签模式
        tag_patterns = [
            r'标签[：:]\s*([^。\n]+)',
            r'关键词[：:]\s*([^。\n]+)',
            r'#([^#\s]+)'
        ]
        
        for pattern in tag_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if ',' in match:
                    tags.extend([tag.strip() for tag in match.split(',')])
                else:
                    tags.append(match.strip())
        
        # 添加默认标签
        if not tags:
            tags = ["数据合规", "分析", "评估"]
        
        return tags
    
    def _estimate_duration(self, steps: List[SkillStep]) -> str:
        """估算执行时间"""
        if not steps:
            return "1-2小时"
        
        # 根据步骤数量估算时间
        step_count = len(steps)
        if step_count <= 3:
            return "30分钟-1小时"
        elif step_count <= 5:
            return "1-2小时"
        elif step_count <= 8:
            return "2-4小时"
        else:
            return "4-8小时"
    
    def _assess_difficulty(self, content: str) -> str:
        """评估难度等级"""
        content_lower = content.lower()
        
        # 关键词匹配
        if any(keyword in content_lower for keyword in ["复杂", "高级", "专业", "专家"]):
            return "high"
        elif any(keyword in content_lower for keyword in ["简单", "基础", "入门", "基本"]):
            return "low"
        else:
            return "medium"
    
    def _extract_prerequisites(self, content: str) -> List[str]:
        """提取前置条件"""
        prerequisites = []
        
        # 查找前置条件模式
        prereq_patterns = [
            r'前置条件[：:]\s*([^。\n]+)',
            r'要求[：:]\s*([^。\n]+)',
            r'需要[：:]\s*([^。\n]+)'
        ]
        
        for pattern in prereq_patterns:
            match = re.search(pattern, content)
            if match:
                prereq_text = match.group(1).strip()
                if ',' in prereq_text:
                    prerequisites.extend([req.strip() for req in prereq_text.split(',')])
                else:
                    prerequisites.append(prereq_text)
        
        # 添加默认前置条件
        if not prerequisites:
            prerequisites = ["基本的数据合规知识", "相关权限", "必要的工具"]
        
        return prerequisites
    
    def _extract_success_criteria(self, content: str) -> List[str]:
        """提取成功标准"""
        criteria = []
        
        # 查找成功标准模式
        criteria_patterns = [
            r'成功标准[：:]\s*([^。\n]+)',
            r'完成标准[：:]\s*([^。\n]+)',
            r'验收标准[：:]\s*([^。\n]+)'
        ]
        
        for pattern in criteria_patterns:
            match = re.search(pattern, content)
            if match:
                criteria_text = match.group(1).strip()
                if ',' in criteria_text:
                    criteria.extend([criterion.strip() for criterion in criteria_text.split(',')])
                else:
                    criteria.append(criteria_text)
        
        # 添加默认成功标准
        if not criteria:
            criteria = ["任务完成", "质量达标", "时间控制"]
        
        return criteria
    
    def _extract_risk_factors(self, content: str) -> List[str]:
        """提取风险因素"""
        risks = []
        
        # 查找风险模式
        risk_patterns = [
            r'风险[：:]\s*([^。\n]+)',
            r'注意[：:]\s*([^。\n]+)',
            r'警告[：:]\s*([^。\n]+)'
        ]
        
        for pattern in risk_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                risks.append(match.strip())
        
        # 添加默认风险因素
        if not risks:
            risks = ["数据泄露风险", "合规违规风险", "操作错误风险"]
        
        return risks
    
    def _extract_mitigation_strategies(self, content: str) -> List[str]:
        """提取缓解策略"""
        strategies = []
        
        # 查找缓解策略模式
        strategy_patterns = [
            r'缓解[：:]\s*([^。\n]+)',
            r'应对[：:]\s*([^。\n]+)',
            r'预防[：:]\s*([^。\n]+)'
        ]
        
        for pattern in strategy_patterns:
            match = re.search(pattern, content)
            if match:
                strategy_text = match.group(1).strip()
                if ',' in strategy_text:
                    strategies.extend([strategy.strip() for strategy in strategy_text.split(',')])
                else:
                    strategies.append(strategy_text)
        
        # 添加默认缓解策略
        if not strategies:
            strategies = ["加强监控", "定期检查", "培训教育"]
        
        return strategies
    
    def _determine_priority(self, title: str) -> PriorityLevel:
        """确定步骤优先级"""
        title_lower = title.lower()
        
        if any(keyword in title_lower for keyword in ["关键", "重要", "核心", "必须"]):
            return PriorityLevel.CRITICAL
        elif any(keyword in title_lower for keyword in ["优先", "主要", "重点"]):
            return PriorityLevel.HIGH
        elif any(keyword in title_lower for keyword in ["可选", "次要", "辅助"]):
            return PriorityLevel.LOW
        else:
            return PriorityLevel.MEDIUM
    
    def _generate_skill_name(self, content: str, skill_type: SkillType) -> str:
        """生成技能名称"""
        # 从内容中提取关键词
        keywords = re.findall(r'[\u4e00-\u9fff]+', content)
        if keywords:
            main_keyword = keywords[0]
            return f"{main_keyword}{skill_type.value}技能"
        
        return f"数据合规{skill_type.value}技能"
    
    def _calculate_confidence_score(self, skill_output: SkillOutput) -> float:
        """计算置信度分数"""
        score = 0.0
        
        # 基于步骤数量
        if len(skill_output.steps) > 0:
            score += 0.3
        
        # 基于工具数量
        if len(skill_output.tools) > 0:
            score += 0.2
        
        # 基于指标数量
        if len(skill_output.metrics) > 0:
            score += 0.2
        
        # 基于检查清单数量
        if len(skill_output.checklist) > 0:
            score += 0.2
        
        # 基于描述质量
        if len(skill_output.description) > 20:
            score += 0.1
        
        return min(score, 1.0)


# 创建全局实例
skill_format_service = SkillFormatService()
