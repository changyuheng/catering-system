from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import date, datetime, timedelta
import pandas as pd
from io import BytesIO
from fastapi.responses import StreamingResponse

from app.db.database import get_db
from app.core.security import get_current_admin_user
from app.models.order import Order, OrderStatus
from app.models.dish import Dish
from app.models.user import User
from app.models.user import User

router = APIRouter()


@router.get("/dashboard")
def get_dashboard_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取仪表盘统计数据"""
    today = date.today()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())
    
    # 今日订单统计
    today_orders = db.query(Order).filter(
        Order.created_at >= today_start,
        Order.created_at <= today_end
    ).count()
    
    today_completed = db.query(Order).filter(
        Order.verified_at >= today_start,
        Order.verified_at <= today_end,
        Order.status == OrderStatus.COMPLETED
    ).count()
    
    today_amount = db.query(func.sum(Order.total_price)).filter(
        Order.created_at >= today_start,
        Order.created_at <= today_end,
        Order.status != OrderStatus.CANCELLED
    ).scalar() or 0
    
    # 待处理订单
    pending_orders = db.query(Order).filter(
        Order.status.in_([OrderStatus.PENDING, OrderStatus.CONFIRMED])
    ).count()
    
    # 本周统计
    week_start = today - timedelta(days=today.weekday())
    week_start_dt = datetime.combine(week_start, datetime.min.time())
    week_orders = db.query(Order).filter(
        Order.created_at >= week_start_dt,
        Order.created_at <= today_end
    ).count()
    
    week_amount = db.query(func.sum(Order.total_price)).filter(
        Order.created_at >= week_start_dt,
        Order.created_at <= today_end,
        Order.status != OrderStatus.CANCELLED
    ).scalar() or 0
    
    # 用户统计
    total_users = db.query(User).filter(User.is_active == True).count()
    
    # 菜品统计
    total_dishes = db.query(Dish).filter(Dish.is_active == True).count()
    
    return {
        "today": {
            "orders": today_orders,
            "completed": today_completed,
            "amount": round(today_amount, 2)
        },
        "week": {
            "orders": week_orders,
            "amount": round(week_amount, 2)
        },
        "pending_orders": pending_orders,
        "total_users": total_users,
        "total_dishes": total_dishes
    }


@router.get("/dishes")
def get_dish_statistics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取菜品销量统计"""
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    start_dt = datetime.combine(start_date, datetime.min.time())
    end_dt = datetime.combine(end_date, datetime.max.time())
    
    # 查询每个菜品的订单数量和金额
    results = db.query(
        Dish.id,
        Dish.name,
        func.count(Order.id).label("order_count"),
        func.sum(Order.quantity).label("total_quantity"),
        func.sum(Order.total_price).label("total_amount")
    ).join(Order, Dish.id == Order.dish_id).filter(
        Order.created_at >= start_dt,
        Order.created_at <= end_dt,
        Order.status != OrderStatus.CANCELLED
    ).group_by(Dish.id, Dish.name).order_by(func.sum(Order.quantity).desc()).all()
    
    return [
        {
            "dish_id": r.id,
            "dish_name": r.name,
            "order_count": r.order_count,
            "total_quantity": int(r.total_quantity or 0),
            "total_amount": round(r.total_amount or 0, 2)
        }
        for r in results
    ]


@router.get("/departments")
def get_department_statistics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取部门订餐统计"""
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    start_dt = datetime.combine(start_date, datetime.min.time())
    end_dt = datetime.combine(end_date, datetime.max.time())
    
    results = db.query(
        User.department,
        func.count(Order.id).label("order_count"),
        func.sum(Order.quantity).label("total_quantity"),
        func.sum(Order.total_price).label("total_amount")
    ).join(Order, User.id == Order.user_id).filter(
        Order.created_at >= start_dt,
        Order.created_at <= end_dt,
        Order.status != OrderStatus.CANCELLED
    ).group_by(User.department).all()
    
    return [
        {
            "department": r.department or "未分配部门",
            "order_count": r.order_count,
            "total_quantity": int(r.total_quantity or 0),
            "total_amount": round(r.total_amount or 0, 2)
        }
        for r in results
    ]


@router.get("/daily")
def get_daily_statistics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """获取每日订餐统计"""
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    results = []
    current = start_date
    while current <= end_date:
        start_dt = datetime.combine(current, datetime.min.time())
        end_dt = datetime.combine(current, datetime.max.time())
        
        order_count = db.query(Order).filter(
            Order.dining_date >= start_dt,
            Order.dining_date <= end_dt
        ).count()
        
        completed_count = db.query(Order).filter(
            Order.dining_date >= start_dt,
            Order.dining_date <= end_dt,
            Order.status == OrderStatus.COMPLETED
        ).count()
        
        total_amount = db.query(func.sum(Order.total_price)).filter(
            Order.dining_date >= start_dt,
            Order.dining_date <= end_dt,
            Order.status != OrderStatus.CANCELLED
        ).scalar() or 0
        
        total_people = db.query(func.sum(Order.quantity)).filter(
            Order.dining_date >= start_dt,
            Order.dining_date <= end_dt,
            Order.status != OrderStatus.CANCELLED
        ).scalar() or 0
        
        results.append({
            "date": current.isoformat(),
            "order_count": order_count,
            "completed_count": completed_count,
            "total_amount": round(total_amount, 2),
            "total_people": int(total_people)
        })
        
        current += timedelta(days=1)
    
    return results


@router.get("/export")
def export_statistics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    type: str = "orders",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """导出统计数据为Excel"""
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    start_dt = datetime.combine(start_date, datetime.min.time())
    end_dt = datetime.combine(end_date, datetime.max.time())
    
    if type == "orders":
        # 导出订单明细
        orders = db.query(Order).filter(
            Order.created_at >= start_dt,
            Order.created_at <= end_dt
        ).all()
        
        data = []
        for order in orders:
            data.append({
                "订单号": order.order_no,
                "员工姓名": order.user.name if order.user else "",
                "部门": order.user.department if order.user else "",
                "菜品名称": order.dish.name if order.dish else "",
                "单价": order.dish.price if order.dish else 0,
                "数量": order.quantity,
                "总价": order.total_price,
                "就餐日期": order.dining_date.strftime("%Y-%m-%d"),
                "状态": order.status.value,
                "创建时间": order.created_at.strftime("%Y-%m-%d %H:%M:%S")
            })
        
        df = pd.DataFrame(data)
    
    elif type == "dishes":
        # 导出菜品统计
        results = db.query(
            Dish.name,
            func.count(Order.id).label("order_count"),
            func.sum(Order.quantity).label("total_quantity"),
            func.sum(Order.total_price).label("total_amount")
        ).join(Order, Dish.id == Order.dish_id).filter(
            Order.created_at >= start_dt,
            Order.created_at <= end_dt,
            Order.status != OrderStatus.CANCELLED
        ).group_by(Dish.name).all()
        
        data = [
            {
                "菜品名称": r.name,
                "订单数": r.order_count,
                "总份数": int(r.total_quantity or 0),
                "总金额": round(r.total_amount or 0, 2)
            }
            for r in results
        ]
        
        df = pd.DataFrame(data)
    
    else:
        raise HTTPException(status_code=400, detail="不支持的导出类型")
    
    # 创建Excel文件
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='统计数据')
    
    output.seek(0)
    
    filename = f"统计报表_{start_date}_{end_date}.xlsx"
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )