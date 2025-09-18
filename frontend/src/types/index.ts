// 申请状态枚举
export enum ApplicationStatus {
  SUBMITTED = 'submitted',
  RISK_ASSESSMENT = 'risk_assessment',
  APPROVAL_REVIEW = 'approval_review',
  APPROVED = 'approved',
  REJECTED = 'rejected',
  CUSTOMER_SERVICE = 'customer_service'
}

// 风险等级枚举
export enum RiskLevel {
  LOW = 'low',
  MEDIUM = 'medium',
  HIGH = 'high',
  VERY_HIGH = 'very_high'
}

// 申请人信息接口
export interface ApplicantInfo {
  name: string
  id_number: string
  phone: string
  email?: string
  age: number
  income: number
  employment_status: string
  work_years: number
  education: string
  marital_status: string
}

// 申请详情接口
export interface ApplicationDetails {
  loan_amount: number
  loan_purpose: string
  loan_term: number
  collateral_type?: string
  collateral_value?: number
  guarantor_info?: Record<string, any>
}

// 风险评估结果接口
export interface RiskAssessmentResult {
  risk_score: number
  risk_level: RiskLevel
  risk_factors: string[]
  assessment_details: Record<string, any>
  recommendations: string[]
}

// 审批结果接口
export interface ApprovalResult {
  decision: string
  approved_amount?: number
  approved_term?: number
  interest_rate?: number
  conditions: string[]
  rejection_reasons: string[]
  reviewer: string
  review_time: string
}

// 客服交互记录接口
export interface ServiceInteraction {
  interaction_id: string
  customer_message: string
  agent_response: string
  interaction_time: string
  satisfaction_score?: number
}

// 完整申请接口
export interface CreditApplication {
  application_id: string
  customer_id: string
  status: ApplicationStatus
  applicant_info: ApplicantInfo
  application_details: ApplicationDetails
  risk_assessment?: RiskAssessmentResult
  approval_result?: ApprovalResult
  service_interactions: ServiceInteraction[]
  created_at: string
  updated_at: string
}

// API请求类型
export interface CreateApplicationRequest {
  customer_id: string
  applicant_info: ApplicantInfo
  application_details: ApplicationDetails
}

export interface ApplicationResponse {
  application_id: string
  status: ApplicationStatus
  message: string
}

export interface ChatRequest {
  application_id: string
  message: string
}

export interface ChatResponse {
  response: string
  interaction_id: string
}

// 申请列表项类型
export interface ApplicationListItem {
  application_id: string
  customer_id: string
  status: ApplicationStatus
  applicant_name: string
  loan_amount: number
  created_at: string
  updated_at: string
}