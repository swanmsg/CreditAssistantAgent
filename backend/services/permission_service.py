"""
权限管理服务
"""
import hashlib
import jwt
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from models.admin_schemas import (
    User, Role, UserRole, Permission, ApprovalLimit,
    AuditLog, PermissionCheckRequest, PermissionCheckResponse
)


class PermissionManager:
    """权限管理器"""
    
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.roles: Dict[UserRole, Role] = {}
        self.audit_logs: List[AuditLog] = []
        self.secret_key = "your-secret-key-here"  # 生产环境应从配置文件读取
        
        # 初始化默认角色
        self._init_default_roles()
        
        # 初始化默认管理员用户
        self._init_default_admin()
    
    def _init_default_roles(self):
        """初始化默认角色配置"""
        
        # 系统管理员 - 拥有所有权限
        admin_role = Role(
            role_name=UserRole.ADMIN,
            role_display_name="系统管理员",
            description="拥有系统所有权限，可管理用户、角色和系统配置",
            permissions=list(Permission),  # 所有权限
            approval_limits=ApprovalLimit(
                max_amount=999999999,  # 使用大数字代替无限
                max_risk_score=1.0,
                max_processing_hours=0,
                required_conditions=[]
            )
        )
        
        # 总监级别 - 最高审批权限
        director_role = Role(
            role_name=UserRole.DIRECTOR,
            role_display_name="总监",
            description="最高级别审批权限，可审批任意金额和风险等级",
            permissions=[
                Permission.VIEW_APPLICATIONS,
                Permission.EDIT_APPLICATIONS,
                Permission.DIRECTOR_APPROVE,
                Permission.OVERRIDE_MANAGER,
                Permission.OVERRIDE_SENIOR,
                Permission.OVERRIDE_JUNIOR,
                Permission.VIEW_REPORTS,
                Permission.VIEW_AUDIT_LOGS
            ],
            approval_limits=ApprovalLimit(
                max_amount=999999999,  # 使用大数字代替无限
                max_risk_score=1.0,
                max_processing_hours=168,
                required_conditions=["总监审批意见"]
            )
        )
        
        # 经理级别
        manager_role = Role(
            role_name=UserRole.MANAGER,
            role_display_name="部门经理",
            description="部门经理级别，可审批大额贷款",
            permissions=[
                Permission.VIEW_APPLICATIONS,
                Permission.EDIT_APPLICATIONS,
                Permission.MANAGER_APPROVE,
                Permission.OVERRIDE_SENIOR,
                Permission.OVERRIDE_JUNIOR,
                Permission.VIEW_REPORTS
            ],
            approval_limits=ApprovalLimit(
                max_amount=1000000,
                max_risk_score=0.8,
                max_processing_hours=72,
                required_conditions=["经理审批意见"]
            )
        )
        
        # 高级审批员
        senior_role = Role(
            role_name=UserRole.SENIOR_APPROVER,
            role_display_name="高级审批员",
            description="高级审批员，可审批中大额贷款",
            permissions=[
                Permission.VIEW_APPLICATIONS,
                Permission.SENIOR_APPROVE,
                Permission.OVERRIDE_JUNIOR,
                Permission.VIEW_REPORTS
            ],
            approval_limits=ApprovalLimit(
                max_amount=500000,
                max_risk_score=0.6,
                max_processing_hours=24,
                required_conditions=["高级审批员审核"]
            )
        )
        
        # 初级审批员
        junior_role = Role(
            role_name=UserRole.JUNIOR_APPROVER,
            role_display_name="初级审批员",
            description="初级审批员，可审批小额贷款",
            permissions=[
                Permission.VIEW_APPLICATIONS,
                Permission.JUNIOR_APPROVE,
                Permission.VIEW_REPORTS
            ],
            approval_limits=ApprovalLimit(
                max_amount=200000,
                max_risk_score=0.4,
                max_processing_hours=4,
                required_conditions=["初级审批员审核"]
            )
        )
        
        # 查看者
        viewer_role = Role(
            role_name=UserRole.VIEWER,
            role_display_name="查看者",
            description="只能查看申请和报表，无审批权限",
            permissions=[
                Permission.VIEW_APPLICATIONS,
                Permission.VIEW_REPORTS
            ]
        )
        
        # 存储角色
        self.roles = {
            UserRole.ADMIN: admin_role,
            UserRole.DIRECTOR: director_role,
            UserRole.MANAGER: manager_role,
            UserRole.SENIOR_APPROVER: senior_role,
            UserRole.JUNIOR_APPROVER: junior_role,
            UserRole.VIEWER: viewer_role
        }
    
    def _init_default_admin(self):
        """初始化默认管理员用户"""
        admin_user = User(
            user_id="admin_001",
            username="admin",
            email="admin@creditassistant.com",
            full_name="系统管理员",
            role=UserRole.ADMIN,
            permissions=list(Permission),
            approval_limits=self.roles[UserRole.ADMIN].approval_limits
        )
        self.users["admin_001"] = admin_user
    
    def create_user(self, username: str, email: str, full_name: str, 
                   role: UserRole, password: str, creator_id: str) -> User:
        """创建用户"""
        # 检查创建者权限
        if not self.check_permission(creator_id, Permission.MANAGE_USERS):
            raise PermissionError("无权限创建用户")
        
        # 生成用户ID
        user_id = f"user_{len(self.users) + 1:03d}"
        
        # 获取角色权限
        role_config = self.roles.get(role)
        if not role_config:
            raise ValueError(f"未知角色: {role}")
        
        # 创建用户
        user = User(
            user_id=user_id,
            username=username,
            email=email,
            full_name=full_name,
            role=role,
            permissions=role_config.permissions.copy(),
            approval_limits=role_config.approval_limits
        )
        
        self.users[user_id] = user
        
        # 记录审计日志
        self._log_action(
            user_id=creator_id,
            action="CREATE_USER",
            resource_type="USER",
            resource_id=user_id,
            details={"username": username, "role": role.value}
        )
        
        return user
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """用户认证"""
        # 在实际项目中，这里应该验证密码哈希
        for user in self.users.values():
            if user.username == username and user.is_active:
                # 更新最后登录时间
                user.last_login = datetime.now()
                return user
        return None
    
    def generate_token(self, user: User) -> str:
        """生成JWT令牌"""
        payload = {
            'user_id': user.user_id,
            'username': user.username,
            'role': user.role.value,
            'exp': datetime.utcnow() + timedelta(hours=24)  # 24小时过期
        }
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def verify_token(self, token: str) -> Optional[Dict]:
        """验证JWT令牌"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def check_permission(self, user_id: str, permission: Permission, 
                        amount: Optional[float] = None) -> bool:
        """检查用户权限"""
        user = self.users.get(user_id)
        if not user or not user.is_active:
            return False
        
        # 检查基础权限
        if permission not in user.permissions:
            return False
        
        # 如果是审批权限，检查金额限制
        if permission in [Permission.JUNIOR_APPROVE, Permission.SENIOR_APPROVE, 
                         Permission.MANAGER_APPROVE, Permission.DIRECTOR_APPROVE]:
            if amount and user.approval_limits:
                return amount <= user.approval_limits.max_amount
        
        return True
    
    def get_approval_level(self, user_id: str, amount: float, risk_score: float) -> Optional[str]:
        """获取用户可执行的审批级别"""
        user = self.users.get(user_id)
        if not user or not user.is_active or not user.approval_limits:
            return None
        
        # 检查金额和风险评分限制
        if (amount <= user.approval_limits.max_amount and 
            risk_score <= user.approval_limits.max_risk_score):
            
            # 根据角色返回审批级别
            role_to_level = {
                UserRole.JUNIOR_APPROVER: "junior",
                UserRole.SENIOR_APPROVER: "senior", 
                UserRole.MANAGER: "manager",
                UserRole.DIRECTOR: "director",
                UserRole.ADMIN: "director"
            }
            return role_to_level.get(user.role)
        
        return None
    
    def can_override_approval(self, user_id: str, target_level: str) -> bool:
        """检查是否可以覆盖指定级别的审批"""
        user = self.users.get(user_id)
        if not user or not user.is_active:
            return False
        
        override_permissions = {
            "auto": Permission.OVERRIDE_AUTO,
            "junior": Permission.OVERRIDE_JUNIOR,
            "senior": Permission.OVERRIDE_SENIOR,
            "manager": Permission.OVERRIDE_MANAGER
        }
        
        override_permission = override_permissions.get(target_level)
        return override_permission and override_permission in user.permissions
    
    def update_user_permissions(self, user_id: str, permissions: List[Permission], 
                               updater_id: str) -> User:
        """更新用户权限"""
        if not self.check_permission(updater_id, Permission.MANAGE_PERMISSIONS):
            raise PermissionError("无权限修改用户权限")
        
        user = self.users.get(user_id)
        if not user:
            raise ValueError("用户不存在")
        
        old_permissions = user.permissions.copy()
        user.permissions = permissions
        
        # 记录审计日志
        self._log_action(
            user_id=updater_id,
            action="UPDATE_PERMISSIONS",
            resource_type="USER",
            resource_id=user_id,
            details={
                "old_permissions": [p.value for p in old_permissions],
                "new_permissions": [p.value for p in permissions]
            }
        )
        
        return user
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        return self.users.get(user_id)
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        for user in self.users.values():
            if user.username == username:
                return user
        return None
    
    def list_users(self, requester_id: str) -> List[User]:
        """获取用户列表"""
        if not self.check_permission(requester_id, Permission.MANAGE_USERS):
            raise PermissionError("无权限查看用户列表")
        
        return list(self.users.values())
    
    def list_roles(self) -> List[Role]:
        """获取角色列表"""
        return list(self.roles.values())
    
    def _log_action(self, user_id: str, action: str, resource_type: str,
                   resource_id: str, details: Dict = None, ip_address: str = "127.0.0.1"):
        """记录审计日志"""
        user = self.users.get(user_id)
        username = user.username if user else "unknown"
        
        log = AuditLog(
            log_id=f"log_{len(self.audit_logs) + 1:06d}",
            user_id=user_id,
            username=username,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
            ip_address=ip_address
        )
        
        self.audit_logs.append(log)
    
    def get_audit_logs(self, requester_id: str, limit: int = 100) -> List[AuditLog]:
        """获取审计日志"""
        if not self.check_permission(requester_id, Permission.VIEW_AUDIT_LOGS):
            raise PermissionError("无权限查看审计日志")
        
        return sorted(self.audit_logs, key=lambda x: x.timestamp, reverse=True)[:limit]


# 全局权限管理器实例
permission_manager = PermissionManager()