"""
智能体基础类和通用功能
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime

from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
from langchain.prompts import ChatPromptTemplate

from models.state import CreditApplicationState, AgentMessage


class BaseAgent(ABC):
    """智能体基础类"""
    
    def __init__(self, name: str, model_name: str = "gpt-4-turbo-preview"):
        """
        初始化智能体
        
        Args:
            name: 智能体名称
            model_name: 使用的模型名称
        """
        self.name = name
        self.model_name = model_name
        try:
            self.llm = ChatOpenAI(
                model=model_name,
                temperature=0.1,
                max_tokens=2048
            )
        except Exception as e:
            print(f"警告: OpenAI初始化失败: {e}. 将使用模拟模式")
            self.llm = None
        self.system_prompt = self._get_system_prompt()
    
    @abstractmethod
    def _get_system_prompt(self) -> str:
        """获取系统提示词"""
        pass
    
    @abstractmethod
    async def process(self, state: CreditApplicationState) -> Dict[str, Any]:
        """处理业务逻辑"""
        pass
    
    async def _call_llm(self, messages: List[Dict[str, str]]) -> str:
        """调用语言模型"""
        if self.llm is None:
            # 模拟模式，返回默认响应
            return self._get_mock_response(messages)
        
        try:
            # 构建消息列表
            chat_messages = [SystemMessage(content=self.system_prompt)]
            
            for msg in messages:
                if msg["role"] == "user":
                    chat_messages.append(HumanMessage(content=msg["content"]))
            
            # 调用模型
            response = await self.llm.ainvoke(chat_messages)
            return response.content
            
        except Exception as e:
            print(f"警告: LLM调用失败: {e}. 使用模拟响应")
            return self._get_mock_response(messages)
    
    def _get_mock_response(self, messages: List[Dict[str, str]]) -> str:
        """获取模拟响应"""
        if self.name == "risk_assessment_agent":
            return '''
            {
                "risk_score": 0.3,
                "risk_level": "low",
                "risk_factors": ["\u6536\u5165\u7a33\u5b9a", "\u4fe1\u7528\u8bb0\u5f55\u826f\u597d"],
                "assessment_details": {
                    "income_stability": 0.9,
                    "credit_worthiness": 0.8,
                    "repayment_ability": 0.85,
                    "collateral_adequacy": 0.7
                },
                "recommendations": ["\u5efa\u8bae\u6279\u51c6", "\u53ef\u8003\u8651\u4f18\u60e0\u5229\u7387"],
                "analysis_summary": "\u7533\u8bf7\u4eba\u6536\u5165\u7a33\u5b9a\uff0c\u4fe1\u7528\u72b6\u51b5\u826f\u597d\uff0c\u98ce\u9669\u7b49\u7ea7\u8f83\u4f4e"
            }
            '''
        elif self.name == "approval_agent":
            return '''
            {
                "decision": "approved",
                "approval_level": "auto",
                "approved_amount": 100000,
                "approved_term": 36,
                "interest_rate": 4.5,
                "conditions": ["\u6309\u65f6\u8fd8\u6b3e", "\u4fdd\u6301\u826f\u597d\u4fe1\u7528\u8bb0\u5f55"],
                "rejection_reasons": [],
                "compliance_check": {"passed": true},
                "processing_time_estimate": 2,
                "approval_reasoning": "\u57fa\u4e8e\u4f4e\u98ce\u9669\u8bc4\u4f30\u7ed3\u679c\uff0c\u6279\u51c6\u8be5\u7533\u8bf7"
            }
            '''
        elif self.name == "customer_service_agent":
            return "感\u8c22\u60a8\u7684\u54a8\u8be2\uff01\u6211\u5df2\u7ecf\u6536\u5230\u60a8\u7684\u95ee\u9898\u5e76\u4f1a\u4e3a\u60a8\u5904\u7406\u3002\u5982\u6709\u5176\u4ed6\u9700\u8981\uff0c\u8bf7\u968f\u65f6\u544a\u8bc9\u6211\u3002"
        else:
            return "\u6a21\u62df\u54cd\u5e94"
    
    def _create_agent_message(
        self, 
        to_agent: str, 
        message_type: str, 
        content: Dict[str, Any]
    ) -> AgentMessage:
        """创建智能体消息"""
        return {
            "from_agent": self.name,
            "to_agent": to_agent,
            "message_type": message_type,
            "content": content,
            "timestamp": datetime.now(),
            "message_id": f"{self.name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        }
    
    def _extract_applicant_summary(self, applicant_info: Dict[str, Any]) -> str:
        """提取申请人信息摘要"""
        return f"""
申请人基本信息：
- 姓名: {applicant_info.get('name', 'N/A')}
- 年龄: {applicant_info.get('age', 'N/A')}
- 月收入: {applicant_info.get('income', 'N/A')}元
- 工作年限: {applicant_info.get('work_years', 'N/A')}年
- 教育程度: {applicant_info.get('education', 'N/A')}
- 就业状态: {applicant_info.get('employment_status', 'N/A')}
- 婚姻状况: {applicant_info.get('marital_status', 'N/A')}
        """.strip()
    
    def _extract_application_summary(self, application_details: Dict[str, Any]) -> str:
        """提取申请详情摘要"""
        return f"""
申请详情：
- 申请金额: {application_details.get('loan_amount', 'N/A')}元
- 贷款用途: {application_details.get('loan_purpose', 'N/A')}
- 贷款期限: {application_details.get('loan_term', 'N/A')}个月
- 抵押物类型: {application_details.get('collateral_type', '无')}
- 抵押物价值: {application_details.get('collateral_value', 'N/A')}元
        """.strip()
    
    def _log_processing(self, message: str):
        """记录处理日志"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] [{self.name}] {message}")


class AgentCoordinator:
    """智能体协调器"""
    
    def __init__(self):
        """初始化协调器"""
        self.agents = {}
        self.message_queue = []
    
    def register_agent(self, agent: BaseAgent):
        """注册智能体"""
        self.agents[agent.name] = agent
        print(f"智能体 {agent.name} 已注册")
    
    async def route_message(self, message: AgentMessage) -> Optional[Dict[str, Any]]:
        """路由消息到目标智能体"""
        target_agent = self.agents.get(message["to_agent"])
        
        if not target_agent:
            print(f"目标智能体 {message['to_agent']} 不存在")
            return None
        
        # 这里可以添加消息路由逻辑
        print(f"消息从 {message['from_agent']} 路由到 {message['to_agent']}")
        return {"status": "routed", "target": message["to_agent"]}
    
    def add_message_to_queue(self, message: AgentMessage):
        """添加消息到队列"""
        self.message_queue.append(message)
    
    async def process_message_queue(self):
        """处理消息队列"""
        while self.message_queue:
            message = self.message_queue.pop(0)
            await self.route_message(message)