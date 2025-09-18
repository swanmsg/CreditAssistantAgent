"""
管理后台权限管理数据模型
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    """用户角色"""
    ADMIN = "admin"                    # 系统管理员
    DIRECTOR = "director"              # 总监级别
    MANAGER = "manager"                # 经理级别
    SENIOR_APPROVER = "senior"         # 高级审批员
    JUNIOR_APPROVER = "junior"         # 初级审批员
    VIEWER = "viewer"                  # 仅查看权限


class Permission(str, Enum):
    """权限枚举"""
    # 申请管理权限
    VIEW_APPLICATIONS = "view_applications"
    CREATE_APPLICATIONS = "create_applications"
    EDIT_APPLICATIONS = "edit_applications"
    DELETE_APPLICATIONS = "delete_applications"
    
    # 审批权限
    AUTO_APPROVE = "auto_approve"                    # 自动审批
    JUNIOR_APPROVE = "junior_approve"                # 初级审批
    SENIOR_APPROVE = "senior_approve"                # 高级审批
    MANAGER_APPROVE = "manager_approve"              # 经理审批
    DIRECTOR_APPROVE = "director_approve"            # 总监审批
    
    # 审批覆盖权限
    OVERRIDE_AUTO = "override_auto"                  # 覆盖自动审批
    OVERRIDE_JUNIOR = "override_junior"              # 覆盖初级审批
    OVERRIDE_SENIOR = "override_senior"              # 覆盖高级审批
    OVERRIDE_MANAGER = "override_manager"            # 覆盖经理审批
    
    # 系统配置权限
    MANAGE_USERS = "manage_users"                    # 用户管理
    MANAGE_ROLES = "manage_roles"                    # 角色管理
    MANAGE_PERMISSIONS = "manage_permissions"        # 权限管理
    CONFIGURE_APPROVAL_RULES = "configure_approval_rules"  # 配置审批规则
    
    # 报表和统计权限
    VIEW_REPORTS = "view_reports"                    # 查看报表
    EXPORT_DATA = "export_data"                      # 导出数据
    VIEW_AUDIT_LOGS = "view_audit_logs"              # 查看审计日志


class ApprovalLimit(BaseModel):
    """审批限额配置"""
    max_amount: float = Field(..., description="最大金额")
    max_risk_score: float = Field(..., description="最大风险评分")
    max_processing_hours: int = Field(..., description="最大处理时间(小时)")
    required_conditions: List[str] = Field(default_factory=list, description="必需条件")


class User(BaseModel):
    """用户信息"""
    user_id: str = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")
    full_name: str = Field(..., description="姓名")
    role: UserRole = Field(..., description="角色")
    permissions: List[Permission] = Field(default_factory=list, description="权限列表")
    approval_limits: Optional[ApprovalLimit] = Field(None, description="审批限额")
    is_active: bool = Field(default=True, description="是否激活")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    last_login: Optional[datetime] = Field(None, description="最后登录时间")


class Role(BaseModel):
    """角色定义"""
    role_name: UserRole = Field(..., description="角色名称")
    role_display_name: str = Field(..., description="角色显示名称")
    description: str = Field(..., description="角色描述")
    permissions: List[Permission] = Field(default_factory=list, description="角色权限")
    approval_limits: Optional[ApprovalLimit] = Field(None, description="默认审批限额")


class AuditLog(BaseModel):
    """审计日志"""
    log_id: str = Field(..., description="日志ID")
    user_id: str = Field(..., description="操作用户ID")
    username: str = Field(..., description="用户名")
    action: str = Field(..., description="操作动作")
    resource_type: str = Field(..., description="资源类型")
    resource_id: str = Field(..., description="资源ID")
    details: Dict[str, Any] = Field(default_factory=dict, description="操作详情")
    ip_address: str = Field(..., description="IP地址")
    timestamp: datetime = Field(default_factory=datetime.now, description="操作时间")


class ApprovalRequest(BaseModel):
    """审批请求"""
    application_id: str = Field(..., description="申请ID")
    current_user_id: str = Field(..., description="当前审批人ID")
    decision: str = Field(..., description="审批决定")
    approved_amount: Optional[float] = Field(None, description="批准金额")
    approved_term: Optional[int] = Field(None, description="批准期限")
    interest_rate: Optional[float] = Field(None, description="利率")
    conditions: List[str] = Field(default_factory=list, description="审批条件")
    rejection_reasons: List[str] = Field(default_factory=list, description="拒绝原因")
    comments: Optional[str] = Field(None, description="审批意见")


class ApprovalResponse(BaseModel):
    """审批响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="响应消息")
    approval_result: Optional[Dict[str, Any]] = Field(None, description="审批结果")


# API请求模型
class CreateUserRequest(BaseModel):
    """创建用户请求"""
    username: str
    email: str
    full_name: str
    role: UserRole
    password: str


class UpdateUserRequest(BaseModel):
    """更新用户请求"""
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    permissions: Optional[List[Permission]] = None
    approval_limits: Optional[ApprovalLimit] = None
    is_active: Optional[bool] = None


class LoginRequest(BaseModel):
    """登录请求"""
    username: str
    password: str


class LoginResponse(BaseModel):
    """登录响应"""
    access_token: str
    token_type: str = "bearer"
    user: User
    expires_in: int


class PermissionCheckRequest(BaseModel):
    """权限检查请求"""
    user_id: str
    permission: Permission
    resource_id: Optional[str] = None
    amount: Optional[float] = None


class PermissionCheckResponse(BaseModel):
    """权限检查响应"""
    has_permission: bool
    reason: Optional[str] = None
    approval_level: Optional[str] = None