#!/usr/bin/env python3
"""
简化版安全功能测试
直接测试安全服务类，不依赖HTTP API
"""

import asyncio
import json
import sys
import os
from datetime import datetime
from typing import Dict, Any, List

# 添加项目路径
sys.path.append('/home/qwkj/drass/services/main-app')

class SimpleSecurityTest:
    """简化版安全功能测试"""
    
    def __init__(self):
        self.test_results = []
        
    async def run_all_tests(self):
        """运行所有安全测试"""
        print("🔒 开始简化版安全功能测试")
        print("=" * 50)
        
        # 1. 测试数据敏感级别分类
        await self.test_data_sensitivity_classification()
        
        # 2. 测试数据加密功能
        await self.test_data_encryption()
        
        # 3. 测试访问控制
        await self.test_access_control()
        
        # 4. 生成测试报告
        self.generate_test_report()
        
    async def test_data_sensitivity_classification(self):
        """测试数据敏感级别分类功能"""
        print("\n📊 测试数据敏感级别分类功能...")
        
        try:
            # 导入安全服务
            from app.services.enhanced_compliance_security_service import compliance_security_service, DataSensitivityLevel
            
            test_cases = [
                {
                    "name": "公开信息",
                    "content": "这是一份公开的合规政策文档",
                    "expected_level": DataSensitivityLevel.PUBLIC
                },
                {
                    "name": "内部信息", 
                    "content": "这是公司内部的员工手册",
                    "expected_level": DataSensitivityLevel.INTERNAL
                },
                {
                    "name": "机密信息",
                    "content": "包含客户个人信息：张三，身份证号：110101199001011234",
                    "expected_level": DataSensitivityLevel.CONFIDENTIAL
                },
                {
                    "name": "秘密信息",
                    "content": "包含金融敏感信息：银行账户：6222021234567890123",
                    "expected_level": DataSensitivityLevel.SECRET
                },
                {
                    "name": "绝密信息",
                    "content": "包含健康敏感信息：病历号：M2024001，诊断：高血压",
                    "expected_level": DataSensitivityLevel.TOP_SECRET
                }
            ]
            
            results = []
            for case in test_cases:
                try:
                    sensitivity_level = await compliance_security_service.classify_data_sensitivity(case["content"])
                    success = sensitivity_level == case["expected_level"]
                    
                    results.append({
                        "test_case": case["name"],
                        "expected": case["expected_level"].value,
                        "actual": sensitivity_level.value,
                        "success": success
                    })
                    
                    status = "✅ 通过" if success else "❌ 失败"
                    print(f"  {status} {case['name']}: {sensitivity_level.value}")
                    
                except Exception as e:
                    results.append({
                        "test_case": case["name"],
                        "expected": case["expected_level"].value,
                        "actual": "error",
                        "success": False,
                        "error": str(e)
                    })
                    print(f"  ❌ 失败 {case['name']}: {str(e)}")
            
            success_count = sum(1 for r in results if r["success"])
            total_count = len(results)
            print(f"  结果: {success_count}/{total_count} 测试通过")
            
            self.test_results.append({
                "test_name": "数据敏感级别分类",
                "success_count": success_count,
                "total_count": total_count,
                "success_rate": success_count / total_count if total_count > 0 else 0,
                "results": results
            })
            
        except Exception as e:
            print(f"  ❌ 导入失败: {str(e)}")
            self.test_results.append({
                "test_name": "数据敏感级别分类",
                "success_count": 0,
                "total_count": 5,
                "success_rate": 0,
                "results": [{"error": str(e)}]
            })
            
    async def test_data_encryption(self):
        """测试数据加密功能"""
        print("\n🔐 测试数据加密功能...")
        
        try:
            from app.services.enhanced_compliance_security_service import compliance_security_service, DataSensitivityLevel
            
            test_cases = [
                {
                    "name": "公开数据加密",
                    "data": "这是公开信息",
                    "sensitivity_level": DataSensitivityLevel.PUBLIC
                },
                {
                    "name": "机密数据加密",
                    "data": "包含个人信息：张三，身份证号：110101199001011234",
                    "sensitivity_level": DataSensitivityLevel.CONFIDENTIAL
                },
                {
                    "name": "秘密数据加密",
                    "data": "包含金融信息：银行账户：6222021234567890123",
                    "sensitivity_level": DataSensitivityLevel.SECRET
                }
            ]
            
            results = []
            for case in test_cases:
                try:
                    # 测试加密
                    encrypt_result = await compliance_security_service.encrypt_sensitive_data(
                        case["data"], case["sensitivity_level"]
                    )
                    
                    encrypted_data = encrypt_result.get("encrypted_data")
                    algorithm = encrypt_result.get("algorithm")
                    
                    # 测试解密
                    decrypted_data = await compliance_security_service.decrypt_sensitive_data(
                        encrypted_data, case["sensitivity_level"]
                    )
                    
                    success = decrypted_data == case["data"]
                    
                    results.append({
                        "test_case": case["name"],
                        "encryption_success": True,
                        "decryption_success": True,
                        "data_integrity": success,
                        "algorithm": algorithm
                    })
                    
                    status = "✅ 通过" if success else "❌ 失败"
                    print(f"  {status} {case['name']}: 算法={algorithm}")
                    
                except Exception as e:
                    results.append({
                        "test_case": case["name"],
                        "encryption_success": False,
                        "decryption_success": False,
                        "data_integrity": False,
                        "error": str(e)
                    })
                    print(f"  ❌ 失败 {case['name']}: {str(e)}")
            
            success_count = sum(1 for r in results if r.get("data_integrity", False))
            total_count = len(results)
            print(f"  结果: {success_count}/{total_count} 测试通过")
            
            self.test_results.append({
                "test_name": "数据加密功能",
                "success_count": success_count,
                "total_count": total_count,
                "success_rate": success_count / total_count if total_count > 0 else 0,
                "results": results
            })
            
        except Exception as e:
            print(f"  ❌ 导入失败: {str(e)}")
            self.test_results.append({
                "test_name": "数据加密功能",
                "success_count": 0,
                "total_count": 3,
                "success_rate": 0,
                "results": [{"error": str(e)}]
            })
            
    async def test_access_control(self):
        """测试访问控制功能"""
        print("\n🔑 测试访问控制功能...")
        
        try:
            from app.services.role_based_access_control import rbac_service, Role, Resource, Action
            from app.services.enhanced_compliance_security_service import DataSensitivityLevel
            
            test_cases = [
                {
                    "name": "管理员权限",
                    "user_id": "admin-user",
                    "user_roles": [Role.ADMIN],
                    "resource": Resource.COMPLIANCE_ANALYSIS,
                    "action": Action.ANALYZE,
                    "data_sensitivity": DataSensitivityLevel.CONFIDENTIAL.value,
                    "expected": True
                },
                {
                    "name": "合规官员权限",
                    "user_id": "compliance-officer",
                    "user_roles": [Role.COMPLIANCE_MANAGER],
                    "resource": Resource.COMPLIANCE_ANALYSIS,
                    "action": Action.ANALYZE,
                    "data_sensitivity": DataSensitivityLevel.CONFIDENTIAL.value,
                    "expected": True
                },
                {
                    "name": "数据分析师权限",
                    "user_id": "data-analyst",
                    "user_roles": [Role.COMPLIANCE_ANALYST],
                    "resource": Resource.COMPLIANCE_ANALYSIS,
                    "action": Action.ANALYZE,
                    "data_sensitivity": DataSensitivityLevel.INTERNAL.value,
                    "expected": True
                },
                {
                    "name": "数据分析师限制权限",
                    "user_id": "data-analyst",
                    "user_roles": [Role.COMPLIANCE_ANALYST],
                    "resource": Resource.COMPLIANCE_ANALYSIS,
                    "action": Action.ANALYZE,
                    "data_sensitivity": DataSensitivityLevel.TOP_SECRET.value,
                    "expected": False
                },
                {
                    "name": "访客权限",
                    "user_id": "guest-user",
                    "user_roles": [Role.GUEST],
                    "resource": Resource.COMPLIANCE_ANALYSIS,
                    "action": Action.ANALYZE,
                    "data_sensitivity": DataSensitivityLevel.PUBLIC.value,
                    "expected": False
                }
            ]
            
            results = []
            for case in test_cases:
                try:
                    has_permission = await rbac_service.check_permission(
                        case["user_id"], case["user_roles"], case["resource"], case["action"], case["data_sensitivity"]
                    )
                    
                    success = has_permission == case["expected"]
                    
                    results.append({
                        "test_case": case["name"],
                        "expected": case["expected"],
                        "actual": has_permission,
                        "success": success
                    })
                    
                    status = "✅ 通过" if success else "❌ 失败"
                    print(f"  {status} {case['name']}: 权限={has_permission}")
                    
                except Exception as e:
                    results.append({
                        "test_case": case["name"],
                        "expected": case["expected"],
                        "actual": "error",
                        "success": False,
                        "error": str(e)
                    })
                    print(f"  ❌ 失败 {case['name']}: {str(e)}")
            
            success_count = sum(1 for r in results if r["success"])
            total_count = len(results)
            print(f"  结果: {success_count}/{total_count} 测试通过")
            
            self.test_results.append({
                "test_name": "访问控制功能",
                "success_count": success_count,
                "total_count": total_count,
                "success_rate": success_count / total_count if total_count > 0 else 0,
                "results": results
            })
            
        except Exception as e:
            print(f"  ❌ 导入失败: {str(e)}")
            self.test_results.append({
                "test_name": "访问控制功能",
                "success_count": 0,
                "total_count": 5,
                "success_rate": 0,
                "results": [{"error": str(e)}]
            })
            
    def generate_test_report(self):
        """生成测试报告"""
        print("\n" + "=" * 50)
        print("📊 简化版安全功能测试报告")
        print("=" * 50)
        
        total_tests = sum(result["total_count"] for result in self.test_results)
        total_success = sum(result["success_count"] for result in self.test_results)
        overall_success_rate = total_success / total_tests if total_tests > 0 else 0
        
        print(f"总体测试结果: {total_success}/{total_tests} ({overall_success_rate:.1%})")
        print()
        
        for result in self.test_results:
            print(f"📋 {result['test_name']}")
            print(f"  通过率: {result['success_count']}/{result['total_count']} ({result['success_rate']:.1%})")
            
            # 显示失败的测试用例
            failed_tests = [r for r in result["results"] if not r.get("success", False)]
            if failed_tests:
                print("  失败的测试用例:")
                for failed in failed_tests:
                    error = failed.get("error", "未知错误")
                    print(f"    - {failed.get('test_case', 'Unknown')}: {error}")
            print()
        
        # 保存详细报告
        report_data = {
            "test_timestamp": datetime.now().isoformat(),
            "overall_success_rate": overall_success_rate,
            "total_tests": total_tests,
            "total_success": total_success,
            "test_results": self.test_results
        }
        
        report_filename = f"simple_security_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_filename, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        print(f"📄 详细测试报告已保存: {report_filename}")
        
        # 总结
        if overall_success_rate >= 0.8:
            print("🎉 安全功能测试总体通过！")
        elif overall_success_rate >= 0.6:
            print("⚠️ 安全功能测试部分通过，需要改进")
        else:
            print("❌ 安全功能测试失败，需要修复")

async def main():
    """主函数"""
    test_suite = SimpleSecurityTest()
    await test_suite.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
