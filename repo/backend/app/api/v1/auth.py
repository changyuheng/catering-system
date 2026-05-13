from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from app.db.database import get_db
from app.core.security import create_access_token, get_current_active_user
from app.core.config import settings
from app.schemas.user import UserLogin, Token, UserResponse, PasswordChange
from app.services.user_service import UserService
from app.services.log_service import LogService
from app.schemas.log import LogCreate
from app.models.log import LogType
from app.models.user import User

router = APIRouter()


@router.post("/login", response_model=Token)
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """用户登录"""
    user = UserService.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号已被禁用"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    
    # 记录登录日志
    log = LogCreate(
        user_id=user.id,
        log_type=LogType.LOGIN,
        module="auth",
        action="用户登录",
        description=f"用户 {user.username} 登录系统",
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent")
    )
    LogService.create_log(db, log)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """获取当前用户信息"""
    return current_user


@router.post("/change-password")
def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """修改密码"""
    # 验证旧密码
    user = UserService.authenticate_user(db, current_user.username, password_data.old_password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码错误"
        )
    
    # 更新密码
    UserService.change_password(db, user, password_data.new_password)
    
    # 记录日志
    log = LogCreate(
        user_id=user.id,
        log_type=LogType.UPDATE,
        module="auth",
        action="修改密码",
        description=f"用户 {user.username} 修改了密码"
    )
    LogService.create_log(db, log)
    
    return {"message": "密码修改成功"}