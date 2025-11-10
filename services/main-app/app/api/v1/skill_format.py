"""
Skill格式API端点
提供Skill格式转换和管理功能
"""

from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse

from app.models.skill_format import (
    SkillFormatRequest, SkillFormatResponse, SkillOutput, 
    SkillExecution, SkillTemplate, SkillType
)
from app.services.skill_format_service import skill_format_service
<<<<<<< HEAD
from app.api.dependencies import get_current_active_user
=======
from app.core.auth import get_current_active_user
>>>>>>> archive

router = APIRouter(prefix="/skill-format", tags=["skill-format"])


@router.post("/convert", response_model=SkillFormatResponse)
async def convert_to_skill_format(
    request: SkillFormatRequest,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    将内容转换为Skill格式
    """
    try:
        result = await skill_format_service.convert_to_skill_format(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")


@router.post("/convert-chat-response")
async def convert_chat_response_to_skill(
    chat_response: str,
    skill_type: str = "analysis",
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    将聊天响应转换为Skill格式
    """
    try:
        # 确定技能类型
        skill_type_enum = SkillType(skill_type) if skill_type in [t.value for t in SkillType] else SkillType.ANALYSIS
        
        # 创建转换请求
        request = SkillFormatRequest(
            content=chat_response,
            skill_type=skill_type_enum,
            context={"source": "chat_response", "user_id": current_user.get("id")},
            include_tools=True,
            include_metrics=True,
            include_checklist=True
        )
        
        # 执行转换
        result = await skill_format_service.convert_to_skill_format(request)
        
        if result.success:
            return {
                "status": "success",
                "skill_output": result.skill_output.dict(),
                "processing_time": result.processing_time,
                "confidence_score": result.confidence_score
            }
        else:
            return {
                "status": "error",
                "message": result.error,
                "processing_time": result.processing_time
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")


@router.get("/templates")
async def get_skill_templates(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取技能模板列表
    """
    try:
        templates = []
        for template_id, template_data in skill_format_service.skill_templates.items():
            template = SkillTemplate(
                template_id=template_id,
                template_name=template_data.get("skill_type", {}).get("value", template_id),
                skill_type=template_data.get("skill_type", SkillType.ANALYSIS),
                description=f"{template_id}技能模板",
                template_data=template_data,
                variables=list(template_data.keys())
            )
            templates.append(template.dict())
        
        return {
            "status": "success",
            "templates": templates
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模板失败: {str(e)}")


@router.get("/types")
async def get_skill_types(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    获取技能类型列表
    """
    try:
        skill_types = [
            {
                "value": skill_type.value,
                "label": skill_type.value,
                "description": f"{skill_type.value}类技能"
            }
            for skill_type in SkillType
        ]
        
        return {
            "status": "success",
            "skill_types": skill_types
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取技能类型失败: {str(e)}")


@router.post("/analyze-content")
async def analyze_content_for_skill_format(
    content: str,
    current_user: Dict[str, Any] = Depends(get_current_active_user)
):
    """
    分析内容并推荐最适合的Skill格式
    """
    try:
        # 分析内容特征
        analysis_result = {
            "content_length": len(content),
            "has_steps": "步骤" in content or "第" in content and "步" in content,
            "has_tools": "工具" in content or "使用" in content,
            "has_metrics": "指标" in content or "%" in content,
            "has_checklist": "检查" in content or "确认" in content,
            "suggested_skill_type": skill_format_service._detect_skill_type(content, None).value,
            "complexity_level": skill_format_service._assess_difficulty(content),
            "estimated_duration": skill_format_service._estimate_duration([])
        }
        
        # 生成建议
        suggestions = []
        if not analysis_result["has_steps"]:
            suggestions.append("建议添加具体的实施步骤")
        if not analysis_result["has_tools"]:
            suggestions.append("建议明确所需的工具和资源")
        if not analysis_result["has_metrics"]:
            suggestions.append("建议添加可衡量的指标")
        if not analysis_result["has_checklist"]:
            suggestions.append("建议添加检查清单")
        
        return {
            "status": "success",
            "analysis": analysis_result,
            "suggestions": suggestions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.get("/health")
async def health_check():
    """
    健康检查
    """
    return {
        "status": "healthy",
        "service": "skill-format",
        "version": "1.0.0"
    }
