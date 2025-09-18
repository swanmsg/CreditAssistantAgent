"""
工具函数
"""
import uuid
import hashlib
from datetime import datetime, timedelta
from typing import Any, Dict, Optional
from jose import JWTError, jwt
from passlib.context import CryptContext

from utils.config import settings

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def generate_application_id() -> str:
    """生成申请ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = str(uuid.uuid4()).replace("-", "")[:8]
    return f"APP{timestamp}{random_part}".upper()


def generate_customer_id() -> str:
    """生成客户ID"""
    timestamp = datetime.now().strftime("%Y%m%d")
    random_part = str(uuid.uuid4()).replace("-", "")[:12]
    return f"CUS{timestamp}{random_part}".upper()


def hash_password(password: str) -> str:
    """密码哈希"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """验证令牌"""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None


def calculate_hash(data: str) -> str:
    """计算数据哈希值"""
    return hashlib.sha256(data.encode()).hexdigest()


def format_currency(amount: float) -> str:
    """格式化货币显示"""
    return f"¥{amount:,.2f}"


def calculate_monthly_payment(principal: float, annual_rate: float, term_months: int) -> float:
    """计算月供"""
    if annual_rate == 0:
        return principal / term_months
    
    monthly_rate = annual_rate / 12 / 100
    monthly_payment = principal * (monthly_rate * (1 + monthly_rate) ** term_months) / \
                     ((1 + monthly_rate) ** term_months - 1)
    return round(monthly_payment, 2)


def validate_id_number(id_number: str) -> bool:
    """验证身份证号码"""
    if len(id_number) != 18:
        return False
    
    # 简单验证（实际应该包含更复杂的校验逻辑）
    return id_number[:17].isdigit() and (id_number[17].isdigit() or id_number[17].upper() == 'X')


def validate_phone_number(phone: str) -> bool:
    """验证手机号码"""
    return len(phone) == 11 and phone.startswith('1') and phone.isdigit()


def mask_sensitive_info(info: str, mask_char: str = "*", visible_chars: int = 4) -> str:
    """脱敏处理"""
    if len(info) <= visible_chars:
        return mask_char * len(info)
    
    visible_part = info[:visible_chars // 2] + info[-(visible_chars // 2):]
    masked_part = mask_char * (len(info) - visible_chars)
    return info[:visible_chars // 2] + masked_part + info[-(visible_chars // 2):]