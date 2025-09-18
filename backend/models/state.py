"""
信贷多智能体系统的核心状态定义
"""
from typing import TypedDict, List, Dict, Any, Optional
from enum import Enum
from datetime import datetime


class ApplicationStatus(str, Enum):
    """贷款申请状态枚举"""
    SUBMITTED = "submitted"
    RISK_ASSESSMENT = "risk_assessment"
    APPROVAL_REVIEW = "approval_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    CUSTOMER_SERVICE = "customer_service"


class RiskLevel(str, Enum):
    """风险等级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class CreditApplicationState(TypedDict):
    """信贷申请的完整状态"""
    # 申请基本信息
    application_id: str
    customer_id: str
    status: ApplicationStatus
    
    # 申请人信息
    applicant_info: Dict[str, Any]
    
    # 申请详情
    application_details: Dict[str, Any]
    
    # 风险评估结果
    risk_assessment: Optional[Dict[str, Any]]
    
    # 审批结果
    approval_result: Optional[Dict[str, Any]]
    
    # 客服交互记录
    service_interactions: List[Dict[str, Any]]
    
    # 处理消息队列
    messages: List[Dict[str, Any]]
    
    # 当前处理节点
    current_node: str
    
    # 创建和更新时间
    created_at: datetime
    updated_at: datetime
    
    # 错误信息
    errors: List[str]


class AgentMessage(TypedDict):
    """智能体间通信消息格式"""
    from_agent: str
    to_agent: str
    message_type: str
    content: Dict[str, Any]
    timestamp: datetime
    message_id: str


class WorkflowConfig:
    """工作流配置"""
    
    # 风险评估阈值
    RISK_THRESHOLDS = {
        RiskLevel.LOW: 0.3,
        RiskLevel.MEDIUM: 0.6,
        RiskLevel.HIGH: 0.8,
        RiskLevel.VERY_HIGH: 1.0
    }
    
    # 自动审批配置
    AUTO_APPROVAL_CONFIG = {
        "max_amount": 50000,  # 自动审批最大金额
        "max_risk_level": RiskLevel.LOW,  # 自动审批最高风险等级
        "required_documents": ["id_card", "income_proof"]
    }
    
    # 客服配置
    CUSTOMER_SERVICE_CONFIG = {
        "auto_response_enabled": True,
        "escalation_keywords": ["投诉", "不满", "经理", "supervisor"],
        "max_interaction_time": 30  # 分钟
    }