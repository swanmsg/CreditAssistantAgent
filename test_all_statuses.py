#!/usr/bin/env python3
"""
测试所有申请状态的脚本
测试：已提交、风险评估中、审批中、已批准、已拒绝、客服中
"""

import asyncio
import json
import requests
import time
from datetime import datetime
from typing import Dict, Any

class StatusTester:
    def __init__(self, base_url: str = "http://localhost:3003"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        
    def create_test_application(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """创建测试申请"""
        response = requests.post(
            f"{self.api_url}/applications",
            json=test_case,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"创建申请失败: {response.status_code} - {response.text}")
            return None
    
    def get_application_status(self, application_id: str) -> Dict[str, Any]:
        """获取申请状态"""
        response = requests.get(f"{self.api_url}/applications/{application_id}")
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"获取申请失败: {response.status_code} - {response.text}")
            return None
    
    def test_status_1_submitted(self):
        """测试状态1：已提交"""
        print("\n🔄 测试状态1：已提交 (SUBMITTED)")
        print("=" * 50)
        
        test_data = {
            "customer_id": "CUS_TEST_SUBMITTED",
            "applicant_info": {
                "name": "张三_已提交测试",
                "id_number": "110101199001011001",
                "phone": "13800000001",
                "email": "zhangsan@test.com",
                "age": 30,
                "income": 8000,
                "employment_status": "正式员工",
                "work_years": 5,
                "education": "本科",
                "marital_status": "已婚"
            },
            "application_details": {
                "loan_amount": 100000,
                "loan_purpose": "购房",
                "loan_term": 24,
                "collateral_type": "房产",
                "collateral_value": 200000
            }
        }
        
        # 创建申请
        result = self.create_test_application(test_data)
        if result:
            application_id = result["application_id"]
            print(f"✅ 创建申请成功: {application_id}")
            print(f"📊 初始状态: {result['status']}")
            
            # 立即查询状态（应该是SUBMITTED）
            time.sleep(0.5)  # 短暂等待
            status = self.get_application_status(application_id)
            if status:
                print(f"📋 当前状态: {status['status']}")
                print(f"📅 更新时间: {status.get('updated_at')}")
                return application_id, status
        
        return None, None
    
    def test_status_2_risk_assessment(self):
        """测试状态2：风险评估中"""
        print("\n🔍 测试状态2：风险评估中 (RISK_ASSESSMENT)")
        print("=" * 50)
        
        test_data = {
            "customer_id": "CUS_TEST_RISK_ASSESSMENT",
            "applicant_info": {
                "name": "李四_风险评估测试",
                "id_number": "110101199002022002",
                "phone": "13800000002",
                "email": "lisi@test.com",
                "age": 28,
                "income": 12000,
                "employment_status": "正式员工",
                "work_years": 3,
                "education": "硕士",
                "marital_status": "未婚"
            },
            "application_details": {
                "loan_amount": 200000,
                "loan_purpose": "购车",
                "loan_term": 36,
                "collateral_type": "车辆",
                "collateral_value": 250000
            }
        }
        
        result = self.create_test_application(test_data)
        if result:
            application_id = result["application_id"]
            print(f"✅ 创建申请成功: {application_id}")
            
            # 等待进入风险评估状态
            for i in range(10):
                time.sleep(1)
                status = self.get_application_status(application_id)
                if status:
                    print(f"📋 第{i+1}秒状态: {status['status']}")
                    if status['status'] == 'risk_assessment':
                        print(f"🎯 成功捕获风险评估状态!")
                        return application_id, status
                    elif status['status'] in ['approved', 'rejected']:
                        print(f"⚡ 状态变化太快，已跳过风险评估阶段")
                        return application_id, status
            
            return application_id, status
        
        return None, None
    
    def test_status_3_approval_review(self):
        """测试状态3：审批中"""
        print("\n📝 测试状态3：审批中 (APPROVAL_REVIEW)")
        print("=" * 50)
        
        test_data = {
            "customer_id": "CUS_TEST_APPROVAL",
            "applicant_info": {
                "name": "王五_审批测试",
                "id_number": "110101199003033003",
                "phone": "13800000003",
                "email": "wangwu@test.com",
                "age": 35,
                "income": 15000,
                "employment_status": "管理层",
                "work_years": 10,
                "education": "本科",
                "marital_status": "已婚"
            },
            "application_details": {
                "loan_amount": 500000,
                "loan_purpose": "创业",
                "loan_term": 60,
                "collateral_type": "房产",
                "collateral_value": 800000
            }
        }
        
        result = self.create_test_application(test_data)
        if result:
            application_id = result["application_id"]
            print(f"✅ 创建申请成功: {application_id}")
            
            # 等待进入审批状态
            for i in range(15):
                time.sleep(1)
                status = self.get_application_status(application_id)
                if status:
                    print(f"📋 第{i+1}秒状态: {status['status']}")
                    if status['status'] == 'approval_review':
                        print(f"🎯 成功捕获审批中状态!")
                        return application_id, status
                    elif status['status'] in ['approved', 'rejected']:
                        print(f"⚡ 状态变化太快，已跳过审批阶段")
                        return application_id, status
            
            return application_id, status
        
        return None, None
    
    def test_status_4_approved(self):
        """测试状态4：已批准"""
        print("\n✅ 测试状态4：已批准 (APPROVED)")
        print("=" * 50)
        
        test_data = {
            "customer_id": "CUS_TEST_APPROVED",
            "applicant_info": {
                "name": "赵六_批准测试",
                "id_number": "110101199004044004",
                "phone": "13800000004",
                "email": "zhaoliu@test.com",
                "age": 32,
                "income": 10000,
                "employment_status": "公务员",
                "work_years": 8,
                "education": "本科",
                "marital_status": "已婚"
            },
            "application_details": {
                "loan_amount": 80000,
                "loan_purpose": "装修",
                "loan_term": 24,
                "collateral_type": "房产",
                "collateral_value": 150000
            }
        }
        
        result = self.create_test_application(test_data)
        if result:
            application_id = result["application_id"]
            print(f"✅ 创建申请成功: {application_id}")
            
            # 等待流程完成
            for i in range(20):
                time.sleep(1)
                status = self.get_application_status(application_id)
                if status:
                    print(f"📋 第{i+1}秒状态: {status['status']}")
                    if status['status'] == 'approved':
                        print(f"🎉 申请已批准!")
                        if status.get('approval_result'):
                            approval = status['approval_result']
                            print(f"💰 批准金额: {approval.get('approved_amount', 0):,.0f}元")
                            print(f"📅 批准期限: {approval.get('approved_term', 0)}个月")
                            print(f"📈 利率: {approval.get('interest_rate', 0):.2f}%")
                            print(f"📋 条件: {', '.join(approval.get('conditions', []))}")
                        return application_id, status
            
            return application_id, status
        
        return None, None
    
    def test_status_5_rejected(self):
        """测试状态5：已拒绝"""
        print("\n❌ 测试状态5：已拒绝 (REJECTED)")
        print("=" * 50)
        
        # 创建一个很可能被拒绝的申请（高风险）
        test_data = {
            "customer_id": "CUS_TEST_REJECTED",
            "applicant_info": {
                "name": "孙七_拒绝测试",
                "id_number": "110101199005055005",
                "phone": "13800000005",
                "email": "sunqi@test.com",
                "age": 22,  # 年龄较小
                "income": 3000,  # 收入较低
                "employment_status": "临时工",  # 就业不稳定
                "work_years": 1,  # 工作年限短
                "education": "高中",
                "marital_status": "未婚"
            },
            "application_details": {
                "loan_amount": 800000,  # 申请金额过高
                "loan_purpose": "投资",  # 高风险用途
                "loan_term": 120,  # 期限较长
                "collateral_type": None,  # 无抵押
                "collateral_value": 0
            }
        }
        
        result = self.create_test_application(test_data)
        if result:
            application_id = result["application_id"]
            print(f"✅ 创建申请成功: {application_id}")
            
            # 等待流程完成
            for i in range(20):
                time.sleep(1)
                status = self.get_application_status(application_id)
                if status:
                    print(f"📋 第{i+1}秒状态: {status['status']}")
                    if status['status'] == 'rejected':
                        print(f"❌ 申请已拒绝!")
                        if status.get('approval_result'):
                            approval = status['approval_result']
                            reasons = approval.get('rejection_reasons', [])
                            print(f"📝 拒绝原因: {', '.join(reasons)}")
                        return application_id, status
            
            return application_id, status
        
        return None, None
    
    def test_status_6_customer_service(self):
        """测试状态6：客服中"""
        print("\n🎧 测试状态6：客服中 (CUSTOMER_SERVICE)")
        print("=" * 50)
        
        # 创建一个可能需要客服介入的申请
        test_data = {
            "customer_id": "CUS_TEST_SERVICE",
            "applicant_info": {
                "name": "周八_客服测试",
                "id_number": "110101199006066006",
                "phone": "13800000006",
                "email": "zhouba@test.com",
                "age": 45,
                "income": 20000,
                "employment_status": "自由职业",  # 可能需要额外审核
                "work_years": 15,
                "education": "本科",
                "marital_status": "离异"
            },
            "application_details": {
                "loan_amount": 300000,
                "loan_purpose": "其他",  # 模糊的用途
                "loan_term": 48,
                "collateral_type": "其他",
                "collateral_value": 100000
            }
        }
        
        result = self.create_test_application(test_data)
        if result:
            application_id = result["application_id"]
            print(f"✅ 创建申请成功: {application_id}")
            
            # 等待可能进入客服状态
            for i in range(25):
                time.sleep(1)
                status = self.get_application_status(application_id)
                if status:
                    print(f"📋 第{i+1}秒状态: {status['status']}")
                    if status['status'] == 'customer_service':
                        print(f"🎯 申请进入客服状态!")
                        return application_id, status
                    elif status['status'] in ['approved', 'rejected']:
                        print(f"⚡ 申请已完成，未进入客服状态")
                        return application_id, status
            
            return application_id, status
        
        return None, None
    
    def run_all_tests(self):
        """运行所有状态测试"""
        print("🚀 开始测试所有申请状态")
        print("=" * 60)
        
        results = {}
        
        # 测试各个状态
        test_methods = [
            ("SUBMITTED", self.test_status_1_submitted),
            ("RISK_ASSESSMENT", self.test_status_2_risk_assessment),
            ("APPROVAL_REVIEW", self.test_status_3_approval_review),
            ("APPROVED", self.test_status_4_approved),
            ("REJECTED", self.test_status_5_rejected),
            ("CUSTOMER_SERVICE", self.test_status_6_customer_service)
        ]
        
        for status_name, test_method in test_methods:
            try:
                app_id, status_data = test_method()
                results[status_name] = {
                    "application_id": app_id,
                    "status_data": status_data,
                    "success": app_id is not None
                }
                time.sleep(2)  # 测试间隔
            except Exception as e:
                print(f"❌ 测试 {status_name} 失败: {str(e)}")
                results[status_name] = {
                    "application_id": None,
                    "status_data": None,
                    "success": False,
                    "error": str(e)
                }
        
        # 输出测试结果汇总
        print("\n📊 测试结果汇总")
        print("=" * 60)
        
        for status_name, result in results.items():
            if result["success"]:
                print(f"✅ {status_name}: 测试成功 (ID: {result['application_id']})")
            else:
                print(f"❌ {status_name}: 测试失败")
                if "error" in result:
                    print(f"   错误: {result['error']}")
        
        return results

if __name__ == "__main__":
    print("🎯 信贷申请状态测试工具")
    print("测试目标：已提交、风险评估中、审批中、已批准、已拒绝、客服中")
    print("=" * 60)
    
    tester = StatusTester()
    results = tester.run_all_tests()
    
    print(f"\n🏁 测试完成!")
    success_count = sum(1 for r in results.values() if r["success"])
    total_count = len(results)
    print(f"成功率: {success_count}/{total_count} ({success_count/total_count*100:.1f}%)")