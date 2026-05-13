from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.core.security import get_current_active_user, get_current_admin_user
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from app.services.category_service import CategoryService
from app.services.log_service import LogService
from app.schemas.log import LogCreate
from app.models.log import LogType
from app.models.user import User

router = APIRouter()


@router.get("", response_model=List[CategoryResponse])
def get_categories(
    skip: int = 0,
    limit: int = 100,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取菜品分类列表"""
    return CategoryService.get_categories(db, skip=skip, limit=limit, is_active=is_active)


@router.post("", response_model=CategoryResponse)
def create_category(
    request: Request,
    category_create: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """创建菜品分类（管理员）"""
    # 检查分类名是否已存在
    existing = CategoryService.get_category_by_name(db, category_create.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="分类名称已存在"
        )
    
    category = CategoryService.create_category(db, category_create)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.CREATE,
        module="categories",
        action="创建分类",
        description=f"创建分类: {category.name}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return category


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取分类详情"""
    category = CategoryService.get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    return category


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    request: Request,
    category_id: int,
    category_update: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """更新分类（管理员）"""
    category = CategoryService.get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    
    # 检查新名称是否与其他分类冲突
    if category_update.name and category_update.name != category.name:
        existing = CategoryService.get_category_by_name(db, category_update.name)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="分类名称已存在"
            )
    
    updated_category = CategoryService.update_category(db, category, category_update)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.UPDATE,
        module="categories",
        action="更新分类",
        description=f"更新分类: {category.name}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return updated_category


@router.delete("/{category_id}")
def delete_category(
    request: Request,
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """删除分类（管理员）"""
    category = CategoryService.get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    
    # 检查分类下是否有菜品
    if category.dishes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该分类下存在菜品，无法删除"
        )
    
    CategoryService.delete_category(db, category)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.DELETE,
        module="categories",
        action="删除分类",
        description=f"删除分类: {category.name}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return {"message": "分类删除成功"}