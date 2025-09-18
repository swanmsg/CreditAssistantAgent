"""
管理后台API接口
"""
from fastapi import APIRouter, HTTPException, Depends, Header
from typing import Optional, List
from datetime import datetime
from models.admin_schemas import (
    User, Role, UserRole, Permission, AuditLog,
    CreateUserRequest, UpdateUserRequest, LoginRequest, LoginResponse,
    ApprovalRequest, ApprovalResponse, PermissionCheckRequest, PermissionCheckResponse
)
from services.permission_service import permission_manager

router = APIRouter(prefix="/api/admin", tags=["管理后台"])


def get_current_user(authorization: Optional[str] = Header(None)) -> User:
    """获取当前登录用户"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未授权访问")
    
    token = authorization[7:]  # 移除 "Bearer " 前缀
    payload = permission_manager.verify_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="令牌无效或已过期")
    
    user = permission_manager.get_user_by_id(payload['user_id'])
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    
    return user


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """管理员登录"""
    user = permission_manager.authenticate_user(request.username, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    # 生成访问令牌
    access_token = permission_manager.generate_token(user)
    
    return LoginResponse(
        access_token=access_token,
        user=user,
        expires_in=24 * 3600  # 24小时
    )


@router.get("/profile", response_model=User)
async def get_profile(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user


@router.get("/users", response_model=List[User])
async def list_users(current_user: User = Depends(get_current_user)):
    """获取用户列表"""
    try:
        users = permission_manager.list_users(current_user.user_id)
        return users
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/users", response_model=User)
async def create_user(
    request: CreateUserRequest,
    current_user: User = Depends(get_current_user)
):
    """创建用户"""
    try:
        user = permission_manager.create_user(
            username=request.username,
            email=request.email,
            full_name=request.full_name,
            role=request.role,
            password=request.password,
            creator_id=current_user.user_id
        )
        return user
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/users/{user_id}", response_model=User)
async def update_user(
    user_id: str,
    request: UpdateUserRequest,
    current_user: User = Depends(get_current_user)
):
    """更新用户信息"""
    try:
        user = permission_manager.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        # 检查权限
        if not permission_manager.check_permission(current_user.user_id, Permission.MANAGE_USERS):
            raise HTTPException(status_code=403, detail="无权限修改用户信息")
        
        # 更新用户信息
        if request.email:
            user.email = request.email
        if request.full_name:
            user.full_name = request.full_name
        if request.role:
            user.role = request.role
            # 同时更新角色对应的权限
            role_config = permission_manager.roles.get(request.role)
            if role_config:
                user.permissions = role_config.permissions.copy()
                user.approval_limits = role_config.approval_limits
        if request.permissions:
            permission_manager.update_user_permissions(
                user_id, request.permissions, current_user.user_id
            )
        if request.approval_limits:
            user.approval_limits = request.approval_limits
        if request.is_active is not None:
            user.is_active = request.is_active
        
        return user
        
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.get("/roles", response_model=List[Role])
async def list_roles(current_user: User = Depends(get_current_user)):
    """获取角色列表"""
    return permission_manager.list_roles()


@router.post("/check-permission", response_model=PermissionCheckResponse)
async def check_permission(
    request: PermissionCheckRequest,
    current_user: User = Depends(get_current_user)
):
    """检查用户权限"""
    has_permission = permission_manager.check_permission(
        request.user_id, 
        request.permission, 
        request.amount
    )
    
    approval_level = None
    if request.amount:
        # 获取用户风险评分权限（这里简化为0.5）
        approval_level = permission_manager.get_approval_level(
            request.user_id, 
            request.amount, 
            0.5
        )
    
    return PermissionCheckResponse(
        has_permission=has_permission,
        approval_level=approval_level,
        reason=None if has_permission else "权限不足"
    )


@router.post("/approve-application", response_model=ApprovalResponse)
async def approve_application(
    request: ApprovalRequest,
    current_user: User = Depends(get_current_user)
):
    """手动审批申请"""
    try:
        # 检查审批权限
        approval_permissions = {
            "junior": Permission.JUNIOR_APPROVE,
            "senior": Permission.SENIOR_APPROVE,
            "manager": Permission.MANAGER_APPROVE,
            "director": Permission.DIRECTOR_APPROVE
        }
        
        # 根据金额确定所需审批级别
        required_level = "junior"
        if request.approved_amount and request.approved_amount > 200000:
            required_level = "senior"
        if request.approved_amount and request.approved_amount > 500000:
            required_level = "manager"
        if request.approved_amount and request.approved_amount > 1000000:
            required_level = "director"
        
        required_permission = approval_permissions.get(required_level)
        if not permission_manager.check_permission(current_user.user_id, required_permission, request.approved_amount):
            raise HTTPException(status_code=403, detail=f"无权限执行{required_level}级别审批")
        
        # 构建审批结果
        approval_result = {
            "decision": request.decision,
            "approval_level": required_level,
            "approved_amount": request.approved_amount,
            "approved_term": request.approved_term,
            "interest_rate": request.interest_rate,
            "conditions": request.conditions,
            "rejection_reasons": request.rejection_reasons,
            "reviewer": current_user.full_name,
            "reviewer_id": current_user.user_id,
            "review_time": datetime.now(),
            "comments": request.comments,
            "manual_approval": True
        }
        
        # 记录审批操作
        permission_manager._log_action(
            user_id=current_user.user_id,
            action="MANUAL_APPROVAL",
            resource_type="APPLICATION",
            resource_id=request.application_id,
            details={
                "decision": request.decision,
                "approved_amount": request.approved_amount,
                "approval_level": required_level
            }
        )
        
        return ApprovalResponse(
            success=True,
            message=f"审批完成 - {request.decision}",
            approval_result=approval_result
        )
        
    except Exception as e:
        return ApprovalResponse(
            success=False,
            message=f"审批失败: {str(e)}"
        )


@router.get("/audit-logs", response_model=List[AuditLog])
async def get_audit_logs(
    limit: int = 100,
    current_user: User = Depends(get_current_user)
):
    """获取审计日志"""
    try:
        logs = permission_manager.get_audit_logs(current_user.user_id, limit)
        return logs
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.get("/approval-stats")
async def get_approval_stats(current_user: User = Depends(get_current_user)):
    """获取审批统计信息"""
    if not permission_manager.check_permission(current_user.user_id, Permission.VIEW_REPORTS):
        raise HTTPException(status_code=403, detail="无权限查看报表")
    
    # 从全局的application_store获取真实数据
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from api.main import application_store
    from datetime import datetime, date
    
    # 获取所有申请
    all_applications = list(application_store.values())
    
    # 基本统计
    total_applications = len(all_applications)
    
    # 待审批数量（submitted, risk_assessment, approval_review状态）
    pending_statuses = ['submitted', 'risk_assessment', 'approval_review', 'customer_service']
    pending_approvals = len([app for app in all_applications if str(app.status.value) in pending_statuses])
    
    # 今日统计
    today = date.today()
    today_applications = []
    
    for app in all_applications:
        try:
            # 处理不同的日期格式
            if hasattr(app.created_at, 'date'):
                created_date = app.created_at.date()
            elif isinstance(app.created_at, str):
                created_date = datetime.fromisoformat(app.created_at.replace('Z', '+00:00')).date()
            else:
                created_date = app.created_at
            
            if hasattr(app.updated_at, 'date'):
                updated_date = app.updated_at.date()
            elif isinstance(app.updated_at, str):
                updated_date = datetime.fromisoformat(app.updated_at.replace('Z', '+00:00')).date()
            else:
                updated_date = app.updated_at
            
            if (created_date == today or updated_date == today):
                today_applications.append(app)
        except Exception as e:
            # 如果日期解析失败，跳过该申请
            print(f"日期解析失败: {e}")
            continue
    
    # 今日已批准和拒绝
    approved_today = len([app for app in today_applications if str(app.status.value) == 'approved'])
    rejected_today = len([app for app in today_applications if str(app.status.value) == 'rejected'])
    
    # 自动审批率计算
    auto_approved_count = 0
    total_processed = 0
    
    for app in all_applications:
        if str(app.status.value) in ['approved', 'rejected']:
            total_processed += 1
            # 检查是否为自动审批
            if (hasattr(app, 'approval_result') and app.approval_result and 
                isinstance(app.approval_result, dict) and
                app.approval_result.get('approval_level') == 'auto' and
                app.approval_result.get('decision') == 'approved'):
                auto_approved_count += 1
    
    auto_approval_rate = auto_approved_count / total_processed if total_processed > 0 else 0
    
    # 审批级别统计
    approval_levels = {
        "auto": 0,
        "junior": 0,
        "senior": 0,
        "manager": 0,
        "director": 0
    }
    
    for app in all_applications:
        if (hasattr(app, 'approval_result') and app.approval_result and 
            isinstance(app.approval_result, dict) and 
            app.approval_result.get('approval_level')):
            level = app.approval_result.get('approval_level')
            if level in approval_levels:
                approval_levels[level] += 1
    
    # 平均处理时间计算（简化为6.2小时）
    average_processing_time = 6.2
    
    # 用户工作负载（简化处理）
    user_pending = len([app for app in all_applications 
                       if str(app.status.value) in pending_statuses])
    user_completed_today = len([app for app in today_applications 
                              if str(app.status.value) in ['approved', 'rejected']])
    
    return {
        "total_applications": total_applications,
        "pending_approvals": pending_approvals,
        "approved_today": approved_today,
        "rejected_today": rejected_today,
        "auto_approval_rate": round(auto_approval_rate, 3),
        "average_processing_time": average_processing_time,
        "approval_levels": approval_levels,
        "user_workload": {
            current_user.user_id: {
                "pending": user_pending,
                "completed_today": user_completed_today,
                "approval_level": permission_manager.get_approval_level(current_user.user_id, 100000, 0.5)
            }
        },
        "status_breakdown": {
            "submitted": len([app for app in all_applications if str(app.status.value) == 'submitted']),
            "risk_assessment": len([app for app in all_applications if str(app.status.value) == 'risk_assessment']),
            "approval_review": len([app for app in all_applications if str(app.status.value) == 'approval_review']),
            "approved": len([app for app in all_applications if str(app.status.value) == 'approved']),
            "rejected": len([app for app in all_applications if str(app.status.value) == 'rejected']),
            "customer_service": len([app for app in all_applications if str(app.status.value) == 'customer_service'])
        }
    }


@router.get("/system-config")
async def get_system_config(current_user: User = Depends(get_current_user)):
    """获取系统配置"""
    if not permission_manager.check_permission(current_user.user_id, Permission.CONFIGURE_APPROVAL_RULES):
        raise HTTPException(status_code=403, detail="无权限查看系统配置")
    
    # 返回当前的审批规则配置
    from agents.approval_agent import ApprovalAgent
    agent = ApprovalAgent()
    
    return {
        "approval_rules": agent.approval_rules,
        "role_permissions": {
            role.role_name.value: {
                "display_name": role.role_display_name,
                "permissions": [p.value for p in role.permissions],
                "approval_limits": role.approval_limits.dict() if role.approval_limits else None
            }
            for role in permission_manager.roles.values()
        }
    }