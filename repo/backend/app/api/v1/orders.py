from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime

from app.db.database import get_db
from app.core.security import get_current_active_user, get_current_admin_user
from app.schemas.order import OrderCreate, OrderUpdate, OrderCancel, OrderResponse, OrderQuery
from app.models.order import OrderStatus
from app.services.order_service import OrderService
from app.services.log_service import LogService
from app.schemas.log import LogCreate
from app.models.log import LogType
from app.models.user import User

router = APIRouter()


def enrich_order_response(order: OrderResponse, db: Session) -> dict:
    """丰富订单响应数据"""
    return {
        "id": order.id,
        "order_no": order.order_no,
        "user_id": order.user_id,
        "user_name": order.user.name if order.user else None,
        "department": order.user.department if order.user else None,
        "dish_id": order.dish_id,
        "dish_name": order.dish.name if order.dish else None,
        "dish_price": order.dish.price if order.dish else None,
        "quantity": order.quantity,
        "total_price": order.total_price,
        "dining_date": order.dining_date,
        "status": order.status,
        "remark": order.remark,
        "verified_at": order.verified_at,
        "verified_by": order.verified_by,
        "verifier_name": order.verifier.name if order.verifier else None,
        "cancelled_at": order.cancelled_at,
        "cancel_reason": order.cancel_reason,
        "created_at": order.created_at,
        "updated_at": order.updated_at
    }


@router.get("/my", response_model=List[OrderResponse])
def get_my_orders(
    status: Optional[OrderStatus] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取我的订单"""
    orders = OrderService.get_orders(
        db, 
        skip=skip, 
        limit=limit, 
        user_id=current_user.id,
        status=status,
        start_date=start_date,
        end_date=end_date
    )
    return [enrich_order_response(order, db) for order in orders]


@router.get("", response_model=List[OrderResponse])
def get_all_orders(
    status: Optional[OrderStatus] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    department: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取所有订单（管理员）"""
    orders = OrderService.get_orders(
        db,
        skip=skip,
        limit=limit,
        status=status,
        start_date=start_date,
        end_date=end_date,
        department=department
    )
    return [enrich_order_response(order, db) for order in orders]


@router.post("", response_model=OrderResponse)
def create_order(
    request: Request,
    order_create: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """创建订单"""
    try:
        order = OrderService.create_order(db, order_create, current_user.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.ORDER,
        module="orders",
        action="创建订单",
        description=f"创建订单: {order.order_no}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return enrich_order_response(order, db)


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取订单详情"""
    order = OrderService.get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    # 普通员工只能查看自己的订单
    if current_user.role == "employee" and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权查看此订单"
        )
    
    return enrich_order_response(order, db)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    request: Request,
    order_id: int,
    cancel_data: OrderCancel,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """取消订单"""
    order = OrderService.get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    # 普通员工只能取消自己的订单
    if current_user.role == "employee" and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权取消此订单"
        )
    
    try:
        order = OrderService.cancel_order(db, order, cancel_data, current_user.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.CANCEL,
        module="orders",
        action="取消订单",
        description=f"取消订单: {order.order_no}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return enrich_order_response(order, db)


@router.post("/{order_id}/verify", response_model=OrderResponse)
def verify_order(
    request: Request,
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """核销订单（管理员）"""
    order = OrderService.get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status == OrderStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已取消的订单无法核销"
        )
    
    if order.status == OrderStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="订单已核销"
        )
    
    order = OrderService.verify_order(db, order, current_user.id)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.VERIFY,
        module="orders",
        action="核销订单",
        description=f"核销订单: {order.order_no}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return enrich_order_response(order, db)


@router.put("/{order_id}/status")
def update_order_status(
    request: Request,
    order_id: int,
    status_update: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """更新订单状态（管理员）"""
    order = OrderService.get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if status_update.status:
        order = OrderService.update_order_status(db, order, status_update.status)
    
    # 记录日志
    log = LogCreate(
        user_id=current_user.id,
        log_type=LogType.UPDATE,
        module="orders",
        action="更新订单状态",
        description=f"更新订单 {order.order_no} 状态为: {order.status.value}",
        ip_address=request.client.host if request.client else None
    )
    LogService.create_log(db, log)
    
    return enrich_order_response(order, db)


@router.get("/statistics/daily")
def get_daily_statistics(
    query_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取每日统计（管理员）"""
    if not query_date:
        query_date = date.today()
    
    return OrderService.get_daily_statistics(db, query_date)


@router.get("/kitchen/pending")
def get_kitchen_pending_orders(
    query_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取后厨待处理订单（管理员）"""
    if not query_date:
        query_date = date.today()
    
    orders = OrderService.get_pending_orders_for_date(db, query_date)
    return [enrich_order_response(order, db) for order in orders]


@router.get("/alerts/unverified")
def get_unverified_orders_alert(
    query_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取未核销订单提醒（管理员）"""
    if not query_date:
        query_date = date.today()
    
    orders = OrderService.get_unverified_orders(db, query_date)
    return {
        "date": query_date,
        "unverified_count": len(orders),
        "orders": [enrich_order_response(order, db) for order in orders]
    }