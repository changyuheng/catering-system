from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.core.security import get_current_active_user, get_current_admin_user, get_current_system_admin
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.services.user_service import UserService
from app.services.log_service import LogService
from app.schemas.log import LogCreate
from app.models.log import LogType
from app.models.user import User, UserRole

router = APIRouter()


@router.get("/departments")
def get_departments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取所有部门列表"""
    return UserService.get_departments(db)


@router.get("", response_model=List[UserResponse])
def get_users(
    skip: int = 0,
    limit: int = 100,
    role: Optional[UserRole] = None,
    department: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取用户列表（管理员）"""
    return UserService.get_users(db, skip=skip, limit=limit, role=role, department=department)


@router.post("", response_model=UserResponse)
def create_user(
    request: Request,
    user_create: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """创建用户（管理员）"""
    # 检查用户名是否已存在
    existing_user = UserService.get_user_by_username(db, user_create.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    user = UserService.create_user(db, user_create)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.CREATE,
        module="users",
        action="创建用户",
        description=f"创建用户: {user.username}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return user


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取用户详情（管理员）"""
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    return user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    request: Request,
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """更新用户信息（管理员）"""
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 不能修改自己的角色
    if user.id == current_user.id and user_update.role and user_update.role != current_user.role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能修改自己的角色"
        )
    
    updated_user = UserService.update_user(db, user, user_update)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.UPDATE,
        module="users",
        action="更新用户",
        description=f"更新用户: {user.username}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return updated_user


@router.delete("/{user_id}")
def delete_user(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_system_admin)
):
    """删除用户（系统管理员）"""
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 不能删除自己
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己"
        )
    
    UserService.delete_user(db, user)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.DELETE,
        module="users",
        action="删除用户",
        description=f"删除用户: {user.username}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return {"message": "用户删除成功"}