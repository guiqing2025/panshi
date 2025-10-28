"""
Skill格式数据模型
用于将数据合规分析助手的输出优化为结构化的Skill格式
"""

from typing import List, Dict, Any, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class SkillType(str, Enum):
    """技能类型枚举"""
    ANALYSIS = "analysis"  # 分析类技能
    ASSESSMENT = "assessment"  # 评估类技能
    RECOMMENDATION = "recommendation"  # 建议类技能
    IMPLEMENTATION = "implementation"  # 实施类技能
    MONITORING = "monitoring"  # 监控类技能
    REPORTING = "reporting"  # 报告类技能


class PriorityLevel(str, Enum):
    """优先级枚举"""
    CRITICAL = "critical"  # 关键
    HIGH = "high"  # 高
    MEDIUM = "medium"  # 中
    LOW = "low"  # 低


class SkillStep(BaseModel):
    """技能步骤"""
    id: str = Field(..., description="步骤ID")
    title: str = Field(..., description="步骤标题")
    description: str = Field(..., description="步骤描述")
    action: str = Field(..., description="具体行动")
    tools: List[str] = Field(default=[], description="所需工具")
    expected_outcome: str = Field(..., description="预期结果")
    estimated_time: Optional[str] = Field(None, description="预估时间")
    dependencies: List[str] = Field(default=[], description="依赖步骤")
    priority: PriorityLevel = Field(default=PriorityLevel.MEDIUM, description="优先级")
    status: str = Field(default="pending", description="状态")


class SkillTool(BaseModel):
    """技能工具"""
    name: str = Field(..., description="工具名称")
    type: str = Field(..., description="工具类型")
    description: str = Field(..., description="工具描述")
    usage: str = Field(..., description="使用方法")
    requirements: List[str] = Field(default=[], description="使用要求")
    examples: List[str] = Field(default=[], description="使用示例")


class SkillMetric(BaseModel):
    """技能指标"""
    name: str = Field(..., description="指标名称")
    value: Union[str, int, float] = Field(..., description="指标值")
    unit: Optional[str] = Field(None, description="单位")
    target: Optional[Union[str, int, float]] = Field(None, description="目标值")
    status: str = Field(..., description="状态")
    description: str = Field(..., description="指标描述")


class SkillChecklist(BaseModel):
    """技能检查清单"""
    id: str = Field(..., description="检查项ID")
    title: str = Field(..., description="检查项标题")
    description: str = Field(..., description="检查项描述")
    required: bool = Field(default=True, description="是否必需")
    completed: bool = Field(default=False, description="是否完成")
    evidence: Optional[str] = Field(None, description="完成证据")


class SkillOutput(BaseModel):
    """技能输出主模型"""
    skill_id: str = Field(..., description="技能ID")
    skill_name: str = Field(..., description="技能名称")
    skill_type: SkillType = Field(..., description="技能类型")
    description: str = Field(..., description="技能描述")
    objective: str = Field(..., description="技能目标")
    
    # 核心内容
    steps: List[SkillStep] = Field(..., description="实施步骤")
    tools: List[SkillTool] = Field(default=[], description="所需工具")
    metrics: List[SkillMetric] = Field(default=[], description="关键指标")
    checklist: List[SkillChecklist] = Field(default=[], description="检查清单")
    
    # 元数据
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")
    version: str = Field(default="1.0", description="版本")
    author: str = Field(default="compliance-assistant", description="作者")
    
    # 上下文信息
    context: Dict[str, Any] = Field(default={}, description="上下文信息")
    sources: List[Dict[str, Any]] = Field(default=[], description="信息来源")
    tags: List[str] = Field(default=[], description="标签")
    
    # 执行信息
    estimated_duration: Optional[str] = Field(None, description="预估执行时间")
    difficulty_level: str = Field(default="medium", description="难度等级")
    prerequisites: List[str] = Field(default=[], description="前置条件")
    
    # 结果信息
    success_criteria: List[str] = Field(default=[], description="成功标准")
    risk_factors: List[str] = Field(default=[], description="风险因素")
    mitigation_strategies: List[str] = Field(default=[], description="缓解策略")


class SkillExecution(BaseModel):
    """技能执行记录"""
    execution_id: str = Field(..., description="执行ID")
    skill_id: str = Field(..., description="技能ID")
    user_id: str = Field(..., description="用户ID")
    started_at: datetime = Field(default_factory=datetime.utcnow, description="开始时间")
    completed_at: Optional[datetime] = Field(None, description="完成时间")
    status: str = Field(default="in_progress", description="执行状态")
    progress: float = Field(default=0.0, description="执行进度")
    completed_steps: List[str] = Field(default=[], description="已完成步骤")
    notes: List[str] = Field(default=[], description="执行笔记")
    results: Dict[str, Any] = Field(default={}, description="执行结果")


class SkillTemplate(BaseModel):
    """技能模板"""
    template_id: str = Field(..., description="模板ID")
    template_name: str = Field(..., description="模板名称")
    skill_type: SkillType = Field(..., description="技能类型")
    description: str = Field(..., description="模板描述")
    template_data: Dict[str, Any] = Field(..., description="模板数据")
    variables: List[str] = Field(default=[], description="模板变量")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")


class SkillFormatRequest(BaseModel):
    """Skill格式转换请求"""
    content: str = Field(..., description="原始内容")
    skill_type: Optional[SkillType] = Field(None, description="目标技能类型")
    context: Dict[str, Any] = Field(default={}, description="上下文信息")
    include_tools: bool = Field(default=True, description="是否包含工具")
    include_metrics: bool = Field(default=True, description="是否包含指标")
    include_checklist: bool = Field(default=True, description="是否包含检查清单")


class SkillFormatResponse(BaseModel):
    """Skill格式转换响应"""
    success: bool = Field(..., description="是否成功")
    skill_output: Optional[SkillOutput] = Field(None, description="技能输出")
    error: Optional[str] = Field(None, description="错误信息")
    processing_time: float = Field(..., description="处理时间")
    confidence_score: float = Field(default=0.0, description="置信度分数")
