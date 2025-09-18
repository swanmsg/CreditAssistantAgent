"""
审批流程智能体
负责处理贷款审批决策
"""
import json
from typing import Dict, Any, List
from datetime import datetime, timedelta

from agents.base_agent import BaseAgent
from models.state import CreditApplicationState, RiskLevel


class ApprovalAgent(BaseAgent):
    """优化后的审批流程智能体"""
    
    def __init__(self):
        super().__init__("approval_agent")
        
        # 优化后的审批规则配置
        self.approval_rules = {
            # 多级审批配置
            "approval_levels": {
                "auto": {"max_amount": 50000, "max_risk_score": 0.2},
                "junior": {"max_amount": 200000, "max_risk_score": 0.4},
                "senior": {"max_amount": 500000, "max_risk_score": 0.6},
                "manager": {"max_amount": 1000000, "max_risk_score": 0.8},
                "director": {"max_amount": float('inf'), "max_risk_score": 1.0}
            },
            # 审批时效配置
            "approval_timing": {
                "auto": {"max_hours": 0},  # 立即处理
                "junior": {"max_hours": 4},
                "senior": {"max_hours": 24},
                "manager": {"max_hours": 72},
                "director": {"max_hours": 168}  # 一周
            },
            # 动态利率配置
            "interest_rates": {
                "low": {
                    "base_rate": 3.5,
                    "risk_premium": 0.0,
                    "amount_premium": {50000: 0.0, 200000: 0.1, 500000: 0.2}
                },
                "medium": {
                    "base_rate": 3.8,
                    "risk_premium": 0.5,
                    "amount_premium": {50000: 0.1, 200000: 0.2, 500000: 0.3}
                },
                "high": {
                    "base_rate": 4.2,
                    "risk_premium": 1.0,
                    "amount_premium": {50000: 0.2, 200000: 0.4, 500000: 0.6}
                },
                "very_high": {
                    "base_rate": 5.0,
                    "risk_premium": 2.0,
                    "amount_premium": {50000: 0.5, 200000: 1.0, 500000: 1.5}
                }
            },
            # 细化的审批限制
            "approval_limits": {
                "low": {"max_amount": 1000000, "max_term": 360, "min_down_payment": 0.1},
                "medium": {"max_amount": 500000, "max_term": 240, "min_down_payment": 0.2},
                "high": {"max_amount": 200000, "max_term": 120, "min_down_payment": 0.3},
                "very_high": {"max_amount": 0, "max_term": 0, "min_down_payment": 0.5}
            },
            # 合规性检查规则
            "compliance_rules": {
                "max_debt_to_income": 0.5,
                "min_credit_history_months": 6,
                "required_documents": ["id_card", "income_proof", "bank_statement"],
                "blacklist_check": True,
                "anti_fraud_check": True
            }
        }
    
    def _get_system_prompt(self) -> str:
        """获取优化后的审批系统提示词"""
        return """
你是一位资深的智能化信贷审批专家，负责做出科学、公正、高效的贷款审批决策。

优化后的审批原则：
1. **多级审批机制**：
   - 低风险+小金额：自动审批，立即出结果
   - 中等风险：初级审批员审核（4小时内）
   - 高风险：高级审批员审核（24小时内）
   - 特殊情况：经理/总监审批

2. **风险分层管理**：
   - 低风险：优惠利率，灵活条件
   - 中等风险：标准利率，适中条件
   - 高风险：上浮利率，严格条件
   - 极高风险：原则上拒绝，特殊情况需要充分担保

3. **合规性检查**：
   - 债务收入比不超过50%
   - 信用记录不少于6个月
   - 必须文件齐全
   - 通过反欺诈和黑名单检查

4. **动态利率定价**：
   - 基准利率 + 风险溜价 + 金额溜价
   - 根据市场情况动态调整

请以JSON格式返回优化后的审批决定，包含：
- decision: 审批决定（approved/rejected/conditional/escalated）
- approval_level: 所需审批级别（auto/junior/senior/manager/director）
- approved_amount: 批准金额
- approved_term: 批准期限（月）
- interest_rate: 动态利率（年化）
- conditions: 批准条件列表
- rejection_reasons: 拒绝原因列表
- compliance_check: 合规性检查结果
- processing_time_estimate: 预估处理时间（小时）
- approval_reasoning: 详细的审批理由说明

保持专业、客观、负责的审批态度。
        """
    
    
    async def process(self, state: CreditApplicationState) -> Dict[str, Any]:
        """执行优化后的审批流程"""
        self._log_processing(f"开始优化审批流程 - 申请ID: {state['application_id']}")
        
        try:
            risk_assessment = state.get("risk_assessment")
            if not risk_assessment:
                return {
                    "success": False,
                    "error": "缺少风险评估结果"
                }
            
            applicant_info = state["applicant_info"]
            application_details = state["application_details"]
            
            # 1. 先进行合规性检查
            compliance_result = self._compliance_check(applicant_info, application_details, risk_assessment)
            if not compliance_result["passed"]:
                return {
                    "success": True,
                    "approval_result": {
                        "decision": "rejected",
                        "approved_amount": 0,
                        "approved_term": 0,
                        "interest_rate": 0,
                        "conditions": [],
                        "rejection_reasons": compliance_result["violations"],
                        "compliance_check": compliance_result,
                        "approval_reasoning": "未通过合规性检查",
                        "reviewer": "compliance_system",
                        "review_time": datetime.now()
                    },
                    "message": "合规性检查失败，申请被拒绝"
                }
            
            # 2. 确定审批级别
            approval_level = self._determine_approval_level(risk_assessment, application_details)
            
            # 3. 执行规则引擎审批
            rule_result = self._enhanced_rule_based_approval(
                risk_assessment, applicant_info, application_details, approval_level
            )
            
            # 4. 如果是自动审批，直接返回结果
            if approval_level == "auto" and rule_result["decision"] == "approved":
                rule_result["compliance_check"] = compliance_result
                return {
                    "success": True,
                    "approval_result": rule_result,
                    "message": "自动审批完成"
                }
            
            # 5. 需要人工审批或AI辅助审批
            if self.llm is not None:
                prompt = self._build_enhanced_approval_prompt(
                    risk_assessment, applicant_info, application_details, 
                    rule_result, compliance_result, approval_level
                )
                
                llm_decision = await self._call_llm([{"role": "user", "content": prompt}])
                llm_result = self._parse_enhanced_llm_response(llm_decision)
            else:
                # 模拟模式下的增强版本
                llm_result = self._get_enhanced_mock_response(risk_assessment, application_details, approval_level)
            
            # 6. 合并结果
            final_result = self._finalize_enhanced_approval_decision(
                rule_result, llm_result, compliance_result, approval_level
            )
            
            return {
                "success": True,
                "approval_result": final_result,
                "message": f"审批流程完成 - 级别: {approval_level}"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _compliance_check(self, applicant_info: Dict[str, Any], 
                         application_details: Dict[str, Any],
                         risk_assessment: Dict[str, Any]) -> Dict[str, Any]:
        """合规性检查"""
        violations = []
        
        # 1. 债务收入比检查
        monthly_income = applicant_info.get("income", 0)
        loan_amount = application_details.get("loan_amount", 0)
        loan_term = application_details.get("loan_term", 1)
        
        # 简化的月供计算（假设5%年化利率）
        monthly_payment = (loan_amount * 0.05 / 12) / (1 - (1 + 0.05/12) ** (-loan_term))
        debt_to_income_ratio = monthly_payment / monthly_income if monthly_income > 0 else 1.0
        
        if debt_to_income_ratio > self.approval_rules["compliance_rules"]["max_debt_to_income"]:
            violations.append(f"债务收入比过高: {debt_to_income_ratio:.2%}")
        
        # 2. 年龄检查
        age = applicant_info.get("age", 0)
        if age < 18 or age > 65:
            violations.append(f"申请人年龄不符合要求: {age}岁")
        
        # 3. 收入检查
        if monthly_income < 3000:
            violations.append(f"月收入过低: {monthly_income}元")
        
        # 4. 工作年限检查
        work_years = applicant_info.get("work_years", 0)
        if work_years < 0.5:  # 至少工作6个月
            violations.append(f"工作年限不足: {work_years}年")
        
        # 5. 贷款金额检查
        if loan_amount < 10000:
            violations.append(f"申请金额过低: {loan_amount}元")
        elif loan_amount > 2000000:
            violations.append(f"申请金额超过限制: {loan_amount}元")
        
        return {
            "passed": len(violations) == 0,
            "violations": violations,
            "debt_to_income_ratio": debt_to_income_ratio,
            "check_time": datetime.now().isoformat()
        }
    
    def _determine_approval_level(self, risk_assessment: Dict[str, Any], 
                                application_details: Dict[str, Any]) -> str:
        """确定所需的审批级别"""
        risk_score = risk_assessment.get("risk_score", 1.0)
        loan_amount = application_details.get("loan_amount", 0)
        
        # 按照金额和风险等级确定审批级别
        for level, config in self.approval_rules["approval_levels"].items():
            if (loan_amount <= config["max_amount"] and 
                risk_score <= config["max_risk_score"]):
                return level
        
        return "director"  # 默认需要最高级别审批
    
    def _calculate_dynamic_interest_rate(self, risk_level: str, loan_amount: float) -> float:
        """计算动态利率"""
        rate_config = self.approval_rules["interest_rates"].get(risk_level, 
                                                              self.approval_rules["interest_rates"]["very_high"])
        
        base_rate = rate_config["base_rate"]
        risk_premium = rate_config["risk_premium"]
        
        # 根据金额确定额度溜价
        amount_premium = 0.0
        for threshold, premium in sorted(rate_config["amount_premium"].items()):
            if loan_amount >= threshold:
                amount_premium = premium
        
        return base_rate + risk_premium + amount_premium
    
    def _enhanced_rule_based_approval(self, risk_assessment: Dict[str, Any],
                                    applicant_info: Dict[str, Any],
                                    application_details: Dict[str, Any],
                                    approval_level: str) -> Dict[str, Any]:
        """增强版规则引擎审批"""
        
        risk_score = risk_assessment.get("risk_score", 1.0)
        risk_level = risk_assessment.get("risk_level", "very_high")
        loan_amount = application_details.get("loan_amount", 0)
        loan_term = application_details.get("loan_term", 0)
        
        # 获取风险等级对应的限制
        limits = self.approval_rules["approval_limits"].get(risk_level, 
                                                           {"max_amount": 0, "max_term": 0, "min_down_payment": 0.5})
        
        # 计算动态利率
        interest_rate = self._calculate_dynamic_interest_rate(risk_level, loan_amount)
        
        # 决定审批结果
        if limits["max_amount"] == 0:
            decision = "rejected"
            approved_amount = 0
            approved_term = 0
            rejection_reasons = ["风险等级过高", "不符合信贷政策"]
            conditions = []
        else:
            decision = "approved"
            approved_amount = min(loan_amount, limits["max_amount"])
            approved_term = min(loan_term, limits["max_term"])
            rejection_reasons = []
            
            # 设置条件
            conditions = ["按时还款", "保持良好信用记录"]
            
            if risk_level in ["medium", "high"]:
                conditions.extend(["提供收入证明", "提供银行流水"])
            
            if risk_level == "high":
                conditions.append("提供担保人或抵押物")
            
            # 首付比例要求
            min_down_payment = limits.get("min_down_payment", 0.1)
            if min_down_payment > 0.1:
                conditions.append(f"首付比例不低于{min_down_payment:.0%}")
        
        # 预估处理时间
        processing_time = self.approval_rules["approval_timing"][approval_level]["max_hours"]
        
        return {
            "decision": decision,
            "approval_level": approval_level,
            "approved_amount": approved_amount,
            "approved_term": approved_term,
            "interest_rate": interest_rate,
            "conditions": conditions,
            "rejection_reasons": rejection_reasons,
            "processing_time_estimate": processing_time,
            "auto_approved": approval_level == "auto" and decision == "approved",
            "rule_based_decision": True,
            "review_time": datetime.now(),
            "reviewer": f"rule_engine_{approval_level}"
        }
        """基于规则的审批决策"""

    
    def _build_enhanced_approval_prompt(self, risk_assessment: Dict[str, Any],
                                       applicant_info: Dict[str, Any],
                                       application_details: Dict[str, Any],
                                       rule_result: Dict[str, Any],
                                       compliance_result: Dict[str, Any],
                                       approval_level: str) -> str:
        """构建增强版审批提示"""
        
        return f"""
请对以下信贷申请进行专业的审批决策：

【申请人信息】
- 姓名: {applicant_info.get('name')}
- 年龄: {applicant_info.get('age')}岁
- 月收入: {applicant_info.get('income'):,.0f}元
- 工作年限: {applicant_info.get('work_years')}年
- 就业状态: {applicant_info.get('employment_status')}
- 教育程度: {applicant_info.get('education')}
- 婚姻状况: {applicant_info.get('marital_status')}

【申请详情】
- 申请金额: {application_details.get('loan_amount'):,.0f}元
- 贷款期限: {application_details.get('loan_term')}个月
- 贷款用途: {application_details.get('loan_purpose')}
- 抵押物类型: {application_details.get('collateral_type', '无')}
- 抵押物价值: {application_details.get('collateral_value', 0):,.0f}元

【风险评估结果】
- 风险评分: {risk_assessment.get('risk_score'):.3f}
- 风险等级: {risk_assessment.get('risk_level')}
- 主要风险因子: {', '.join(risk_assessment.get('risk_factors', []))}
- 推荐意见: {', '.join(risk_assessment.get('recommendations', []))}

【合规性检查结果】
- 检查结果: {'通过' if compliance_result['passed'] else '未通过'}
- 债务收入比: {compliance_result.get('debt_to_income_ratio', 0):.2%}
{f"- 违规项目: {', '.join(compliance_result['violations'])}" if compliance_result['violations'] else ''}

【规则引擎建议】
- 建议决定: {rule_result.get('decision')}
- 建议金额: {rule_result.get('approved_amount'):,.0f}元
- 建议利率: {rule_result.get('interest_rate'):.2f}%
- 处理时间: {rule_result.get('processing_time_estimate', 0)}小时
- 审批级别: {approval_level}

请综合以上信息，做出专业的审批决定。特别注意：
1. 合规性检查结果
2. 风险与回报的平衡
3. 市场竞争力
4. 长期客户关系维护

请以JSON格式返回你的审批决定。
        """.strip()
    
    def _parse_enhanced_llm_response(self, llm_response: str) -> Dict[str, Any]:
        """解析增强版LLM响应"""
        try:
            start_idx = llm_response.find('{')
            end_idx = llm_response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = llm_response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                raise ValueError("无法找到有效的JSON响应")
                
        except Exception as e:
            return {
                "decision": "rejected",
                "approval_level": "manual",
                "approved_amount": 0,
                "approved_term": 0,
                "interest_rate": 5.0,
                "conditions": [],
                "rejection_reasons": ["审批系统异常"],
                "compliance_check": {"passed": False},
                "processing_time_estimate": 24,
                "approval_reasoning": f"LLM解析失败: {str(e)}"
            }
    
    def _get_enhanced_mock_response(self, risk_assessment: Dict[str, Any],
                                  application_details: Dict[str, Any],
                                  approval_level: str) -> Dict[str, Any]:
        """获取增强版模拟响应"""
        risk_level = risk_assessment.get("risk_level", "medium")
        loan_amount = application_details.get("loan_amount", 100000)
        
        if risk_level == "low":
            return {
                "decision": "approved",
                "approval_level": approval_level,
                "approved_amount": loan_amount,
                "approved_term": application_details.get("loan_term", 36),
                "interest_rate": 4.2,
                "conditions": ["按时还款", "保持良好信用记录"],
                "rejection_reasons": [],
                "compliance_check": {"passed": True},
                "processing_time_estimate": 2,
                "approval_reasoning": "低风险优质客户，建议批准并给予优惠利率"
            }
        elif risk_level == "medium":
            return {
                "decision": "approved",
                "approval_level": approval_level,
                "approved_amount": min(loan_amount, 300000),
                "approved_term": min(application_details.get("loan_term", 36), 240),
                "interest_rate": 5.5,
                "conditions": ["按时还款", "提供收入证明", "提供银行流水"],
                "rejection_reasons": [],
                "compliance_check": {"passed": True},
                "processing_time_estimate": 8,
                "approval_reasoning": "中等风险，可以批准但需要调整条件"
            }
        else:
            return {
                "decision": "rejected",
                "approval_level": approval_level,
                "approved_amount": 0,
                "approved_term": 0,
                "interest_rate": 0,
                "conditions": [],
                "rejection_reasons": ["风险等级过高", "不符合审批标准"],
                "compliance_check": {"passed": False},
                "processing_time_estimate": 0,
                "approval_reasoning": "高风险申请，不建议批准"
            }
    
    def _finalize_enhanced_approval_decision(self, rule_result: Dict[str, Any],
                                           llm_result: Dict[str, Any],
                                           compliance_result: Dict[str, Any],
                                           approval_level: str) -> Dict[str, Any]:
        """确定最终的增强版审批决定"""
        
        # 如果合规性检查未通过，直接拒绝
        if not compliance_result["passed"]:
            return {
                "decision": "rejected",
                "approval_level": "compliance",
                "approved_amount": 0,
                "approved_term": 0,
                "interest_rate": 0,
                "conditions": [],
                "rejection_reasons": compliance_result["violations"],
                "compliance_check": compliance_result,
                "processing_time_estimate": 0,
                "approval_reasoning": "未通过合规性检查",
                "reviewer": "compliance_system",
                "review_time": datetime.now(),
                "rule_based_suggestion": rule_result,
                "llm_based_suggestion": llm_result
            }
        
        # 如果规则引擎建议拒绝，以规则引擎为准
        if rule_result["decision"] == "rejected":
            final_decision = rule_result.copy()
        else:
            # 综合规则引擎和LLM的建议
            final_decision = {
                "decision": llm_result.get("decision", rule_result["decision"]),
                "approval_level": approval_level,
                "approved_amount": min(
                    llm_result.get("approved_amount", rule_result["approved_amount"]),
                    rule_result["approved_amount"]
                ),
                "approved_term": min(
                    llm_result.get("approved_term", rule_result["approved_term"]),
                    rule_result["approved_term"]
                ),
                "interest_rate": max(
                    llm_result.get("interest_rate", rule_result["interest_rate"]),
                    rule_result["interest_rate"]
                ),
                "conditions": list(set(
                    rule_result.get("conditions", []) + 
                    llm_result.get("conditions", [])
                )),
                "rejection_reasons": llm_result.get("rejection_reasons", 
                                                   rule_result.get("rejection_reasons", [])),
                "processing_time_estimate": max(
                    llm_result.get("processing_time_estimate", rule_result.get("processing_time_estimate", 0)),
                    rule_result.get("processing_time_estimate", 0)
                ),
                "approval_reasoning": llm_result.get("approval_reasoning", 
                                                    rule_result.get("approval_reasoning", "基于风险评估的审批决定")),
                "reviewer": f"enhanced_approval_agent_{approval_level}",
                "review_time": datetime.now(),
                "rule_based_suggestion": rule_result,
                "llm_based_suggestion": llm_result
            }
        
        # 添加合规性检查结果
        final_decision["compliance_check"] = compliance_result
        
        # 添加质量控制标记
        final_decision["quality_indicators"] = {
            "risk_alignment": self._check_risk_alignment(final_decision),
            "policy_compliance": compliance_result["passed"],
            "rate_competitiveness": self._check_rate_competitiveness(final_decision),
            "processing_efficiency": approval_level in ["auto", "junior"]
        }
        
        return final_decision
    
    def _check_risk_alignment(self, decision: Dict[str, Any]) -> bool:
        """检查风险与决策的一致性"""
        # 简化的风险一致性检查
        if decision["decision"] == "approved":
            return decision["interest_rate"] >= 3.5  # 最低利率检查
        return True
    
    def _check_rate_competitiveness(self, decision: Dict[str, Any]) -> bool:
        """检查利率竞争力"""
        # 简化的利率竞争力检查
        if decision["decision"] == "approved":
            return decision["interest_rate"] <= 8.0  # 最高利率检查
        return True