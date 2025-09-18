"""
客户服务智能体
负责处理客户咨询和服务请求
"""
import json
import uuid
from typing import Dict, Any, List
from datetime import datetime

from agents.base_agent import BaseAgent
from models.state import CreditApplicationState
from models.schemas import ServiceInteraction


class CustomerServiceAgent(BaseAgent):
    """客户服务智能体"""
    
    def __init__(self):
        super().__init__("customer_service_agent")
        
        # 客服配置
        self.service_config = {
            "greeting_templates": [
                "您好！我是您的专属信贷顾问，很高兴为您服务。",
                "欢迎咨询！我将为您提供专业的信贷服务支持。"
            ],
            "escalation_keywords": [
                "投诉", "不满", "经理", "supervisor", "转人工", 
                "客服主管", "处理不当", "要求退款"
            ],
            "common_questions": {
                "申请状态": "application_status",
                "审批进度": "approval_progress", 
                "利率政策": "interest_rate",
                "还款方式": "repayment_method",
                "额度调整": "credit_limit",
                "资料补充": "document_submission"
            }
        }
    
    def _get_system_prompt(self) -> str:
        """获取客服系统提示词"""
        return """
你是一位专业、友善的信贷客服专员，负责为客户提供优质的服务体验。

服务原则：
- 始终保持礼貌、耐心和专业的态度
- 提供准确、及时的信息和帮助
- 主动识别客户需求并提供解决方案
- 对于复杂问题，及时引导至专业部门

服务范围：
- 申请状态查询和说明
- 审批流程和进度解释
- 利率政策和产品介绍
- 还款方式和注意事项
- 资料补充和流程指导
- 投诉处理和问题反馈

响应格式：
请以JSON格式返回服务响应，包含：
- response: 给客户的回复内容
- action_type: 操作类型（info/guidance/escalation/followup）
- next_steps: 后续建议步骤
- satisfaction_survey: 是否需要满意度调查
- escalation_needed: 是否需要升级处理

保持温暖、专业的服务态度，确保客户获得满意的服务体验。
        """
    
    async def process(self, state: CreditApplicationState) -> Dict[str, Any]:
        """处理客户服务请求"""
        self._log_processing(f"处理客户服务 - 申请ID: {state['application_id']}")
        
        try:
            # 获取最新的服务交互
            latest_interaction = self._get_latest_interaction(state)
            
            if not latest_interaction:
                # 首次接触，提供欢迎信息
                response = await self._generate_welcome_response(state)
            else:
                # 处理客户询问
                response = await self._handle_customer_inquiry(state, latest_interaction)
            
            # 记录交互
            interaction_record = self._create_interaction_record(
                customer_message=latest_interaction.get("customer_message", "初次接触") if latest_interaction else "初次接触",
                agent_response=response["response"]
            )
            
            # 更新状态
            if "service_interactions" not in state:
                state["service_interactions"] = []
            state["service_interactions"].append(interaction_record)
            
            return {
                "success": True,
                "service_response": response,
                "interaction_record": interaction_record,
                "message": "客户服务完成"
            }
            
        except Exception as e:
            self._log_processing(f"客户服务失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "客户服务失败"
            }
    
    async def handle_chat_message(self, state: CreditApplicationState, message: str) -> Dict[str, Any]:
        """处理聊天消息"""
        self._log_processing(f"处理聊天消息: {message[:50]}...")
        
        try:
            # 分析消息意图
            intent_analysis = self._analyze_message_intent(message)
            
            # 构建上下文
            context = self._build_conversation_context(state)
            
            # 生成响应
            response = await self._generate_contextual_response(message, context, intent_analysis)
            
            # 创建交互记录
            interaction_record = self._create_interaction_record(message, response["response"])
            
            # 更新状态
            if "service_interactions" not in state:
                state["service_interactions"] = []
            state["service_interactions"].append(interaction_record)
            
            return {
                "success": True,
                "response": response["response"],
                "interaction_id": interaction_record["interaction_id"],
                "action_type": response.get("action_type", "info"),
                "escalation_needed": response.get("escalation_needed", False)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "response": "抱歉，我暂时无法处理您的问题，请稍后再试或联系人工客服。"
            }
    
    def _get_latest_interaction(self, state: CreditApplicationState) -> Dict[str, Any]:
        """获取最新的服务交互"""
        interactions = state.get("service_interactions", [])
        return interactions[-1] if interactions else None
    
    async def _generate_welcome_response(self, state: CreditApplicationState) -> Dict[str, Any]:
        """生成欢迎响应"""
        applicant_name = state["applicant_info"].get("name", "客户")
        application_status = state.get("status", "submitted")
        
        # 根据申请状态生成个性化欢迎信息
        status_info_map = {
            "submitted": "您的申请已提交，我们正在进行初步审核",
            "risk_assessment": "您的申请正在进行风险评估",
            "approval_review": "您的申请正在审批中",
            "approved": "恭喜！您的申请已获批准",
            "rejected": "很抱歉，您的申请未能通过审核"
        }
        
        status_info = status_info_map.get(application_status, "正在处理您的申请")
        
        response = f"""
您好，{applicant_name}！我是您的专属信贷顾问。

当前申请状态：{status_info}

我可以为您提供以下服务：
• 申请进度查询
• 审批流程说明
• 利率政策咨询
• 还款方式介绍
• 资料补充指导

请告诉我您需要了解什么信息，我将竭诚为您服务！
        """.strip()
        
        return {
            "response": response,
            "action_type": "info",
            "next_steps": ["等待客户提问"],
            "satisfaction_survey": False,
            "escalation_needed": False
        }
    
    async def _handle_customer_inquiry(self, state: CreditApplicationState, interaction: Dict[str, Any]) -> Dict[str, Any]:
        """处理客户询问"""
        customer_message = interaction.get("customer_message", "")
        
        # 分析客户意图
        intent = self._analyze_message_intent(customer_message)
        
        # 构建响应提示
        context = self._build_conversation_context(state)
        
        prompt = f"""
客户询问：{customer_message}

申请上下文信息：
{context}

客户意图分析：{intent}

请作为专业的信贷客服，为客户提供准确、有帮助的回复。
        """
        
        # 调用LLM生成响应
        llm_response = await self._call_llm([{
            "role": "user",
            "content": prompt
        }])
        
        # 解析响应
        parsed_response = self._parse_service_response(llm_response)
        
        return parsed_response
    
    def _analyze_message_intent(self, message: str) -> str:
        """分析消息意图"""
        message_lower = message.lower()
        
        # 检查是否包含升级关键词
        if any(keyword in message_lower for keyword in self.service_config["escalation_keywords"]):
            return "escalation_request"
        
        # 检查常见问题类型
        for question_type, intent_code in self.service_config["common_questions"].items():
            if question_type in message_lower:
                return intent_code
        
        # 默认为一般咨询
        return "general_inquiry"
    
    def _build_conversation_context(self, state: CreditApplicationState) -> str:
        """构建对话上下文"""
        context_parts = []
        
        # 申请基本信息
        applicant_info = state["applicant_info"]
        context_parts.append(f"申请人：{applicant_info.get('name')}")
        context_parts.append(f"申请金额：{state['application_details'].get('loan_amount')}元")
        context_parts.append(f"当前状态：{state.get('status')}")
        
        # 风险评估结果（如果有）
        if state.get("risk_assessment"):
            risk_level = state["risk_assessment"].get("risk_level")
            context_parts.append(f"风险等级：{risk_level}")
        
        # 审批结果（如果有）
        if state.get("approval_result"):
            decision = state["approval_result"].get("decision")
            approved_amount = state["approval_result"].get("approved_amount", 0)
            context_parts.append(f"审批决定：{decision}")
            if decision == "approved":
                context_parts.append(f"批准金额：{approved_amount}元")
        
        return "\n".join(context_parts)
    
    async def _generate_contextual_response(self, message: str, context: str, intent: str) -> Dict[str, Any]:
        """生成上下文相关的响应"""
        
        prompt = f"""
客户消息：{message}
对话上下文：{context}
识别意图：{intent}

请生成专业、友好的客服回复，并判断是否需要升级处理。
        """
        
        llm_response = await self._call_llm([{
            "role": "user", 
            "content": prompt
        }])
        
        return self._parse_service_response(llm_response)
    
    def _parse_service_response(self, llm_response: str) -> Dict[str, Any]:
        """解析服务响应"""
        try:
            # 尝试解析JSON
            start_idx = llm_response.find('{')
            end_idx = llm_response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = llm_response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # 如果没有JSON格式，直接使用文本内容
                return {
                    "response": llm_response.strip(),
                    "action_type": "info",
                    "next_steps": ["继续为客户服务"],
                    "satisfaction_survey": False,
                    "escalation_needed": False
                }
                
        except Exception as e:
            return {
                "response": "感谢您的咨询，我已收到您的问题并会为您处理。如有其他需要，请随时告诉我。",
                "action_type": "info",
                "next_steps": ["等待客户进一步询问"],
                "satisfaction_survey": False,
                "escalation_needed": False
            }
    
    def _create_interaction_record(self, customer_message: str, agent_response: str) -> Dict[str, Any]:
        """创建交互记录"""
        return {
            "interaction_id": str(uuid.uuid4()),
            "customer_message": customer_message,
            "agent_response": agent_response,
            "interaction_time": datetime.now(),
            "satisfaction_score": None
        }