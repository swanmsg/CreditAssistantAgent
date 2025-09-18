"""
Pydantic数据模型定义
"""
from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class ApplicationStatus(str, Enum):
    """贷款申请状态"""
    SUBMITTED = "submitted"
    RISK_ASSESSMENT = "risk_assessment"
    APPROVAL_REVIEW = "approval_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    CUSTOMER_SERVICE = "customer_service"


class RiskLevel(str, Enum):
    """风险等级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class ApplicantInfo(BaseModel):
    """申请人信息"""
    name: str = Field(..., description="姓名")
    id_number: str = Field(..., description="身份证号")
    phone: str = Field(..., description="手机号")
    email: Optional[str] = Field(None, description="邮箱")
    age: int = Field(..., ge=18, le=80, description="年龄")
    income: float = Field(..., gt=0, description="月收入")
    employment_status: str = Field(..., description="就业状态")
    work_years: int = Field(..., ge=0, description="工作年限")
    education: str = Field(..., description="教育程度")
    marital_status: str = Field(..., description="婚姻状况")
    
    @validator('id_number')
    def validate_id_number(cls, v):
        if len(v) != 18:
            raise ValueError('身份证号必须是18位')
        return v
    
    @validator('phone')
    def validate_phone(cls, v):
        if not v.startswith('1') or len(v) != 11:
            raise ValueError('手机号格式不正确')
        return v
    
    @validator('email')
    def validate_email(cls, v):
        if v == '':
            return None
        return v


class ApplicationDetails(BaseModel):
    """申请详情"""
    loan_amount: float = Field(..., gt=0, description="申请金额")
    loan_purpose: str = Field(..., description="贷款用途")
    loan_term: int = Field(..., ge=1, le=360, description="贷款期限（月）")
    collateral_type: Optional[str] = Field(None, description="抵押物类型")
    collateral_value: Optional[float] = Field(None, ge=0, description="抵押物价值")
    guarantor_info: Optional[Dict[str, Any]] = Field(None, description="担保人信息")
    
    @validator('collateral_type')
    def validate_collateral_type(cls, v):
        if v == '':
            return None
        return v
    
    @validator('collateral_value')
    def validate_collateral_value(cls, v):
        if v == 0:
            return None
        return v


class RiskAssessmentResult(BaseModel):
    """风险评估结果"""
    risk_score: float = Field(..., ge=0, le=1, description="风险评分")
    risk_level: RiskLevel = Field(..., description="风险等级")
    risk_factors: List[str] = Field(default_factory=list, description="风险因子")
    assessment_details: Dict[str, Any] = Field(default_factory=dict, description="评估详情")
    recommendations: List[str] = Field(default_factory=list, description="建议")


class ApprovalResult(BaseModel):
    """审批结果"""
    decision: str = Field(..., description="审批决定")
    approved_amount: Optional[float] = Field(None, description="批准金额")
    approved_term: Optional[int] = Field(None, description="批准期限")
    interest_rate: Optional[float] = Field(None, description="利率")
    conditions: List[str] = Field(default_factory=list, description="批准条件")
    rejection_reasons: List[str] = Field(default_factory=list, description="拒绝原因")
    reviewer: str = Field(..., description="审批人")
    review_time: datetime = Field(default_factory=datetime.now, description="审批时间")


class ServiceInteraction(BaseModel):
    """客服交互记录"""
    interaction_id: str = Field(..., description="交互ID")
    customer_message: str = Field(..., description="客户消息")
    agent_response: str = Field(..., description="智能体回复")
    interaction_time: datetime = Field(default_factory=datetime.now, description="交互时间")
    satisfaction_score: Optional[int] = Field(None, ge=1, le=5, description="满意度评分")


class CreditApplication(BaseModel):
    """完整的信贷申请"""
    application_id: str = Field(..., description="申请ID")
    customer_id: str = Field(..., description="客户ID")
    status: ApplicationStatus = Field(default=ApplicationStatus.SUBMITTED, description="申请状态")
    
    applicant_info: ApplicantInfo = Field(..., description="申请人信息")
    application_details: ApplicationDetails = Field(..., description="申请详情")
    
    risk_assessment: Optional[RiskAssessmentResult] = Field(None, description="风险评估结果")
    approval_result: Optional[ApprovalResult] = Field(None, description="审批结果")
    service_interactions: List[ServiceInteraction] = Field(default_factory=list, description="客服交互记录")
    
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")


# API请求和响应模型
class CreateApplicationRequest(BaseModel):
    """创建申请请求"""
    customer_id: str
    applicant_info: ApplicantInfo
    application_details: ApplicationDetails


class ApplicationResponse(BaseModel):
    """申请响应"""
    application_id: str
    status: ApplicationStatus
    message: str


class ChatRequest(BaseModel):
    """聊天请求"""
    application_id: str
    message: str


class ChatResponse(BaseModel):
    """聊天响应"""
    response: str
    interaction_id: str