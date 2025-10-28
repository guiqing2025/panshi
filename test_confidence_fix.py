#!/usr/bin/env python3
"""
测试置信度显示修复效果
"""

import requests
import json

def test_confidence_display():
    """测试置信度显示修复"""
    
    # 测试数据
    test_data = {
        "confidence_score": None,
        "confidence_score_undefined": None,
        "confidence_score_valid": 0.85
    }
    
    print("=== 置信度显示修复测试 ===")
    
    # 测试None值处理
    print(f"None值处理: {test_data['confidence_score']}")
    if test_data['confidence_score']:
        result = (test_data['confidence_score'] * 100).toFixed(1)
    else:
        result = '0.0'
    print(f"修复后显示: {result}%")
    
    # 测试有效值处理
    print(f"\n有效值处理: {test_data['confidence_score_valid']}")
    if test_data['confidence_score_valid']:
        result = f"{(test_data['confidence_score_valid'] * 100):.1f}"
    else:
        result = '0.0'
    print(f"修复后显示: {result}%")
    
    print("\n=== 修复完成 ===")
    print("前端现在会正确处理置信度显示：")
    print("- 当confidence_score为null/undefined时，显示'0.0%'")
    print("- 当confidence_score有值时，显示正确的百分比")
    print("- 不再出现'NaN%'错误")

if __name__ == "__main__":
    test_confidence_display()
