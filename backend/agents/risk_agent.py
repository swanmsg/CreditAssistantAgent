"""
风险评估智能体
负责评估信贷申请的风险等级
"""
import json
from typing import Dict, Any, List
from datetime import datetime

from agents.base_agent import BaseAgent
from models.state import CreditApplicationState, RiskLevel
from models.schemas import RiskAssessmentResult


class RiskAssessmentAgent(BaseAgent):
    """风险评估智能体"""
    
    def __init__(self):
        super().__init__("risk_assessment_agent")
        
        # 风险评估规则配置
        self.risk_rules = {
            "income_thresholds": {
                "low": 8000,
                "medium": 15000,
                "high": 30000
            },
            "age_ranges": {
                "optimal": (25, 45),
                "acceptable": (22, 60),
                "risky": (18, 22)
            },
            "debt_to_income_ratio": {
                "excellent": 0.2,
                "good": 0.4,
                "fair": 0.6,
                "poor": 1.0
            },
            "work_years_thresholds": {
                "stable": 3,
                "moderate": 1,
                "unstable": 0
            }
        }
    
    def _get_system_prompt(self) -> str:
        """获取风险评估系统提示词"""
        return """
你是一个专业的信贷风险评估专家，负责评估贷款申请的风险等级。

你的职责：
1. 分析申请人的个人信息、财务状况和申请详情
2. 基于多个维度计算风险评分
3. 确定风险等级（低、中、高、极高）
4. 提供详细的风险分析和建议

评估维度包括：
- 收入稳定性：月收入水平和就业状态
- 信用历史：历史信用记录（如果可用）
- 债务收入比：现有债务与收入的比例
- 年龄因素：申请人年龄对还款能力的影响
- 工作年限：工作稳定性指标
- 教育程度：影响收入潜力
- 抵押担保：是否有抵押物或担保人

请以JSON格式返回评估结果，包含：
- risk_score: 风险评分（0-1，越高风险越大）
- risk_level: 风险等级（low/medium/high/very_high）
- risk_factors: 主要风险因子列表
- assessment_details: 各维度详细评分
- recommendations: 处理建议

保持专业、客观、准确的评估态度。
        """
    
    async def process(self, state: CreditApplicationState) -> Dict[str, Any]:
        """执行风险评估"""
        self._log_processing(f"开始风险评估 - 申请ID: {state['application_id']}")
        
        try:
            # 获取申请信息
            applicant_info = state["applicant_info"]
            application_details = state["application_details"]
            
            # 执行规则引擎评估
            rule_based_result = self._rule_based_assessment(applicant_info, application_details)
            
            # 构建LLM分析提示
            analysis_prompt = self._build_analysis_prompt(applicant_info, application_details, rule_based_result)
            
            # 调用LLM进行深度分析
            llm_analysis = await self._call_llm([{
                "role": "user",
                "content": analysis_prompt
            }])
            
            # 解析LLM响应
            llm_result = self._parse_llm_response(llm_analysis)
            
            # 合并规则引擎和LLM结果
            final_result = self._combine_results(rule_based_result, llm_result)
            
            self._log_processing(f"风险评估完成 - 风险等级: {final_result['risk_level']}")
            
            return {
                "success": True,
                "risk_assessment": final_result,
                "message": "风险评估完成"
            }
            
        except Exception as e:
            self._log_processing(f"风险评估失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "风险评估失败"
            }
    
    def _rule_based_assessment(self, applicant_info: Dict[str, Any], application_details: Dict[str, Any]) -> Dict[str, Any]:
        """基于规则的风险评估"""
        scores = {}
        risk_factors = []
        
        # 收入评估
        income = applicant_info.get("income", 0)
        loan_amount = application_details.get("loan_amount", 0)
        
        if income >= self.risk_rules["income_thresholds"]["high"]:
            scores["income"] = 0.9
        elif income >= self.risk_rules["income_thresholds"]["medium"]:
            scores["income"] = 0.7
        elif income >= self.risk_rules["income_thresholds"]["low"]:
            scores["income"] = 0.5
        else:
            scores["income"] = 0.2
            risk_factors.append("收入水平较低")
        
        # 债务收入比评估
        debt_to_income = loan_amount / (income * 12) if income > 0 else 1.0
        if debt_to_income <= self.risk_rules["debt_to_income_ratio"]["excellent"]:
            scores["debt_ratio"] = 0.9
        elif debt_to_income <= self.risk_rules["debt_to_income_ratio"]["good"]:
            scores["debt_ratio"] = 0.7
        elif debt_to_income <= self.risk_rules["debt_to_income_ratio"]["fair"]:
            scores["debt_ratio"] = 0.5
        else:
            scores["debt_ratio"] = 0.2
            risk_factors.append("债务收入比过高")
        
        # 年龄评估
        age = applicant_info.get("age", 0)
        if self.risk_rules["age_ranges"]["optimal"][0] <= age <= self.risk_rules["age_ranges"]["optimal"][1]:
            scores["age"] = 0.9
        elif self.risk_rules["age_ranges"]["acceptable"][0] <= age <= self.risk_rules["age_ranges"]["acceptable"][1]:
            scores["age"] = 0.7
        else:
            scores["age"] = 0.5
            risk_factors.append("年龄存在风险因素")
        
        # 工作年限评估
        work_years = applicant_info.get("work_years", 0)
        if work_years >= self.risk_rules["work_years_thresholds"]["stable"]:
            scores["work_stability"] = 0.9
        elif work_years >= self.risk_rules["work_years_thresholds"]["moderate"]:
            scores["work_stability"] = 0.6
        else:
            scores["work_stability"] = 0.3
            risk_factors.append("工作经验不足")
        
        # 就业状态评估
        employment_status = applicant_info.get("employment_status", "")
        if employment_status in ["正式员工", "公务员", "事业单位"]:
            scores["employment"] = 0.9
        elif employment_status in ["合同工", "临时工"]:
            scores["employment"] = 0.6
        else:
            scores["employment"] = 0.3
            risk_factors.append("就业状态不稳定")
        
        # 抵押物评估
        collateral_value = application_details.get("collateral_value", 0)
        if collateral_value >= loan_amount * 1.5:
            scores["collateral"] = 0.9
        elif collateral_value >= loan_amount:
            scores["collateral"] = 0.7
        elif collateral_value > 0:
            scores["collateral"] = 0.5
        else:
            scores["collateral"] = 0.2
            risk_factors.append("缺乏有效抵押担保")
        
        # 计算综合评分
        total_score = sum(scores.values()) / len(scores)
        risk_score = 1 - total_score  # 转换为风险分数
        
        # 确定风险等级
        if risk_score <= 0.3:
            risk_level = RiskLevel.LOW
        elif risk_score <= 0.6:
            risk_level = RiskLevel.MEDIUM
        elif risk_score <= 0.8:
            risk_level = RiskLevel.HIGH
        else:
            risk_level = RiskLevel.VERY_HIGH
        
        return {
            "risk_score": risk_score,
            "risk_level": risk_level.value,
            "detailed_scores": scores,
            "risk_factors": risk_factors,
            "debt_to_income_ratio": debt_to_income
        }
    
    def _build_analysis_prompt(self, applicant_info: Dict[str, Any], application_details: Dict[str, Any], rule_result: Dict[str, Any]) -> str:
        """构建LLM分析提示"""
        
        applicant_summary = self._extract_applicant_summary(applicant_info)
        application_summary = self._extract_application_summary(application_details)
        
        return f"""
请对以下信贷申请进行专业的风险评估分析：

{applicant_summary}

{application_summary}

规则引擎初步评估结果：
- 风险评分: {rule_result['risk_score']:.3f}
- 风险等级: {rule_result['risk_level']}
- 债务收入比: {rule_result['debt_to_income_ratio']:.3f}
- 识别的风险因子: {', '.join(rule_result['risk_factors']) if rule_result['risk_factors'] else '无'}

请基于以上信息进行深度分析，并以JSON格式返回评估结果：

{{
    "risk_score": "最终风险评分（0-1）",
    "risk_level": "风险等级（low/medium/high/very_high）",
    "risk_factors": ["主要风险因子列表"],
    "assessment_details": {{
        "income_stability": "收入稳定性评分",
        "credit_worthiness": "信用价值评分",
        "repayment_ability": "还款能力评分",
        "collateral_adequacy": "担保充足性评分"
    }},
    "recommendations": ["处理建议列表"],
    "analysis_summary": "风险分析总结"
}}

请确保评估客观、专业、准确。
        """
    
    def _parse_llm_response(self, llm_response: str) -> Dict[str, Any]:
        """解析LLM响应"""
        try:
            # 尝试提取JSON部分
            start_idx = llm_response.find('{')
            end_idx = llm_response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = llm_response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                raise ValueError("无法找到有效的JSON响应")
                
        except Exception as e:
            self._log_processing(f"解析LLM响应失败: {str(e)}")
            # 返回默认结果
            return {
                "risk_score": 0.5,
                "risk_level": "medium",
                "risk_factors": ["LLM分析失败"],
                "assessment_details": {
                    "income_stability": 0.5,
                    "credit_worthiness": 0.5,
                    "repayment_ability": 0.5,
                    "collateral_adequacy": 0.5
                },
                "recommendations": ["建议人工审核"],
                "analysis_summary": "自动分析异常，建议人工复审"
            }
    
    def _combine_results(self, rule_result: Dict[str, Any], llm_result: Dict[str, Any]) -> Dict[str, Any]:
        """合并规则引擎和LLM结果"""
        
        # 加权平均风险评分（规则引擎70%，LLM 30%）
        final_risk_score = (rule_result["risk_score"] * 0.7 + 
                           float(llm_result.get("risk_score", 0.5)) * 0.3)
        
        # 确定最终风险等级
        if final_risk_score <= 0.3:
            final_risk_level = RiskLevel.LOW
        elif final_risk_score <= 0.6:
            final_risk_level = RiskLevel.MEDIUM
        elif final_risk_score <= 0.8:
            final_risk_level = RiskLevel.HIGH
        else:
            final_risk_level = RiskLevel.VERY_HIGH
        
        # 合并风险因子
        combined_risk_factors = list(set(
            rule_result.get("risk_factors", []) + 
            llm_result.get("risk_factors", [])
        ))
        
        # 构建最终结果
        return {
            "risk_score": round(final_risk_score, 3),
            "risk_level": final_risk_level.value,
            "risk_factors": combined_risk_factors,
            "assessment_details": {
                **rule_result.get("detailed_scores", {}),
                **llm_result.get("assessment_details", {})
            },
            "recommendations": llm_result.get("recommendations", []),
            "rule_based_score": rule_result["risk_score"],
            "llm_based_score": llm_result.get("risk_score", 0.5),
            "analysis_summary": llm_result.get("analysis_summary", ""),
            "assessment_time": datetime.now().isoformat()
        }