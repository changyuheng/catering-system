from fastapi import APIRouter, Depends, HTTPException, status, Request, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
import uuid

from app.db.database import get_db
from app.core.security import get_current_active_user, get_current_admin_user
from app.core.config import settings
from app.schemas.dish import DishCreate, DishUpdate, DishResponse
from app.services.dish_service import DishService
from app.services.category_service import CategoryService
from app.services.log_service import LogService
from app.schemas.log import LogCreate
from app.models.log import LogType
from app.models.user import User

router = APIRouter()


# 确保上传目录存在
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


@router.get("", response_model=List[DishResponse])
def get_dishes(
    skip: int = 0,
    limit: int = 100,
    category_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取菜品列表"""
    dishes = DishService.get_dishes(db, skip=skip, limit=limit, category_id=category_id, is_active=is_active)
    
    # 添加分类名称
    result = []
    for dish in dishes:
        dish_dict = {
            "id": dish.id,
            "name": dish.name,
            "price": dish.price,
            "image_url": dish.image_url,
            "ingredients": dish.ingredients,
            "description": dish.description,
            "category_id": dish.category_id,
            "category_name": dish.category.name if dish.category else None,
            "stock": dish.stock,
            "is_active": dish.is_active,
            "created_at": dish.created_at,
            "updated_at": dish.updated_at
        }
        result.append(dish_dict)
    
    return result


@router.post("", response_model=DishResponse)
def create_dish(
    request: Request,
    dish_create: DishCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """创建菜品（管理员）"""
    # 检查分类是否存在
    category = CategoryService.get_category_by_id(db, dish_create.category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="菜品分类不存在"
        )
    
    dish = DishService.create_dish(db, dish_create)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.CREATE,
        module="dishes",
        action="创建菜品",
        description=f"创建菜品: {dish.name}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return {
        "id": dish.id,
        "name": dish.name,
        "price": dish.price,
        "image_url": dish.image_url,
        "ingredients": dish.ingredients,
        "description": dish.description,
        "category_id": dish.category_id,
        "category_name": category.name,
        "stock": dish.stock,
        "is_active": dish.is_active,
        "created_at": dish.created_at,
        "updated_at": dish.updated_at
    }


@router.get("/{dish_id}", response_model=DishResponse)
def get_dish(
    dish_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取菜品详情"""
    dish = DishService.get_dish_by_id(db, dish_id)
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜品不存在"
        )
    
    return {
        "id": dish.id,
        "name": dish.name,
        "price": dish.price,
        "image_url": dish.image_url,
        "ingredients": dish.ingredients,
        "description": dish.description,
        "category_id": dish.category_id,
        "category_name": dish.category.name if dish.category else None,
        "stock": dish.stock,
        "is_active": dish.is_active,
        "created_at": dish.created_at,
        "updated_at": dish.updated_at
    }


@router.put("/{dish_id}", response_model=DishResponse)
def update_dish(
    request: Request,
    dish_id: int,
    dish_update: DishUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """更新菜品（管理员）"""
    dish = DishService.get_dish_by_id(db, dish_id)
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜品不存在"
        )
    
    # 检查新分类是否存在
    if dish_update.category_id:
        category = CategoryService.get_category_by_id(db, dish_update.category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="菜品分类不存在"
            )
    
    updated_dish = DishService.update_dish(db, dish, dish_update)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.UPDATE,
        module="dishes",
        action="更新菜品",
        description=f"更新菜品: {dish.name}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return {
        "id": updated_dish.id,
        "name": updated_dish.name,
        "price": updated_dish.price,
        "image_url": updated_dish.image_url,
        "ingredients": updated_dish.ingredients,
        "description": updated_dish.description,
        "category_id": updated_dish.category_id,
        "category_name": updated_dish.category.name if updated_dish.category else None,
        "stock": updated_dish.stock,
        "is_active": updated_dish.is_active,
        "created_at": updated_dish.created_at,
        "updated_at": updated_dish.updated_at
    }


@router.delete("/{dish_id}")
def delete_dish(
    request: Request,
    dish_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """删除菜品（管理员）"""
    dish = DishService.get_dish_by_id(db, dish_id)
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜品不存在"
        )
    
    DishService.delete_dish(db, dish)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.DELETE,
        module="dishes",
        action="删除菜品",
        description=f"删除菜品: {dish.name}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return {"message": "菜品删除成功"}


@router.post("/{dish_id}/upload-image")
def upload_dish_image(
    dish_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """上传菜品图片（管理员）"""
    dish = DishService.get_dish_by_id(db, dish_id)
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜品不存在"
        )
    
    # 检查文件类型
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只支持 JPEG, PNG, GIF, WebP 格式的图片"
        )
    
    # 生成唯一文件名
    file_ext = os.path.splitext(file.filename)[1].lower()
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    # 保存文件
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 更新菜品图片URL
    image_url = f"/uploads/{unique_filename}"
    dish_update = DishUpdate(image_url=image_url)
    updated_dish = DishService.update_dish(db, dish, dish_update)
    
    return {"image_url": image_url}