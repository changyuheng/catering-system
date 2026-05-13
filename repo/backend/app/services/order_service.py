from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, date, timedelta
from app.models.order import Order, OrderStatus
from app.models.dish import Dish
from app.schemas.order import OrderCreate, OrderUpdate, OrderCancel
from app.services.dish_service import DishService
from sqlalchemy import func
import random
import string


class OrderService:
    @staticmethod
    def generate_order_no() -> str:
        """生成订单号: ORD + 年月日 + 4位随机数"""
        date_str = datetime.now().strftime("%Y%m%d")
        random_str = ''.join(random.choices(string.digits, k=4))
        return f"ORD{date_str}{random_str}"

    @staticmethod
    def get_order_by_id(db: Session, order_id: int) -> Optional[Order]:
        return db.query(Order).filter(Order.id == order_id).first()

    @staticmethod
    def get_order_by_no(db: Session, order_no: str) -> Optional[Order]:
        return db.query(Order).filter(Order.order_no == order_no).first()

    @staticmethod
    def get_orders(
        db: Session, 
        skip: int = 0, 
        limit: int = 100, 
        user_id: Optional[int] = None,
        status: Optional[OrderStatus] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        department: Optional[str] = None
    ) -> List[Order]:
        query = db.query(Order)
        if user_id:
            query = query.filter(Order.user_id == user_id)
        if status:
            query = query.filter(Order.status == status)
        if start_date:
            query = query.filter(Order.dining_date >= start_date)
        if end_date:
            query = query.filter(Order.dining_date <= end_date)
        if department:
            from app.models.user import User
            query = query.join(User).filter(User.department == department)
        return query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_orders_count(
        db: Session,
        user_id: Optional[int] = None,
        status: Optional[OrderStatus] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        department: Optional[str] = None
    ) -> int:
        query = db.query(Order)
        if user_id:
            query = query.filter(Order.user_id == user_id)
        if status:
            query = query.filter(Order.status == status)
        if start_date:
            query = query.filter(Order.dining_date >= start_date)
        if end_date:
            query = query.filter(Order.dining_date <= end_date)
        if department:
            from app.models.user import User
            query = query.join(User).filter(User.department == department)
        return query.count()

    @staticmethod
    def create_order(db: Session, order_create: OrderCreate, user_id: int) -> Order:
        # 检查菜品库存
        dish = DishService.get_dish_by_id(db, order_create.dish_id)
        if not dish or dish.stock < order_create.quantity:
            raise ValueError("菜品库存不足")
        
        # 扣减库存
        dish.stock -= order_create.quantity
        
        total_price = dish.price * order_create.quantity
        
        db_order = Order(
            order_no=OrderService.generate_order_no(),
            user_id=user_id,
            dish_id=order_create.dish_id,
            quantity=order_create.quantity,
            total_price=total_price,
            dining_date=order_create.dining_date,
            remark=order_create.remark,
            status=OrderStatus.PENDING
        )
        db.add(db_order)
        db.commit()
        db.refresh(db_order)
        return db_order

    @staticmethod
    def update_order(db: Session, order: Order, order_update: OrderUpdate) -> Order:
        update_data = order_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(order, field, value)
        db.commit()
        db.refresh(order)
        return order

    @staticmethod
    def cancel_order(db: Session, order: Order, cancel_data: OrderCancel, user_id: int) -> Order:
        # 只能取消待处理或已确认的订单
        if order.status not in [OrderStatus.PENDING, OrderStatus.CONFIRMED]:
            raise ValueError("当前订单状态无法取消")
        
        # 检查是否过期（就餐日期已过）
        if order.dining_date.date() < date.today():
            raise ValueError("订单已过期，无法取消")
        
        # 恢复库存
        dish = DishService.get_dish_by_id(db, order.dish_id)
        if dish:
            dish.stock += order.quantity
        
        order.status = OrderStatus.CANCELLED
        order.cancelled_at = datetime.now()
        order.cancel_reason = cancel_data.reason
        db.commit()
        db.refresh(order)
        return order

    @staticmethod
    def verify_order(db: Session, order: Order, user_id: int) -> Order:
        order.status = OrderStatus.COMPLETED
        order.verified_at = datetime.now()
        order.verified_by = user_id
        db.commit()
        db.refresh(order)
        return order

    @staticmethod
    def update_order_status(db: Session, order: Order, status: OrderStatus) -> Order:
        order.status = status
        db.commit()
        db.refresh(order)
        return order

    @staticmethod
    def get_daily_statistics(db: Session, query_date: date) -> dict:
        """获取每日统计"""
        start = datetime.combine(query_date, datetime.min.time())
        end = datetime.combine(query_date, datetime.max.time())
        
        total_orders = db.query(Order).filter(
            Order.dining_date >= start,
            Order.dining_date <= end
        ).count()
        
        completed_orders = db.query(Order).filter(
            Order.dining_date >= start,
            Order.dining_date <= end,
            Order.status == OrderStatus.COMPLETED
        ).count()
        
        cancelled_orders = db.query(Order).filter(
            Order.dining_date >= start,
            Order.dining_date <= end,
            Order.status == OrderStatus.CANCELLED
        ).count()
        
        total_amount = db.query(Order).filter(
            Order.dining_date >= start,
            Order.dining_date <= end,
            Order.status != OrderStatus.CANCELLED
        ).with_entities(func.sum(Order.total_price)).scalar() or 0
        
        total_people = db.query(Order).filter(
            Order.dining_date >= start,
            Order.dining_date <= end,
            Order.status != OrderStatus.CANCELLED
        ).with_entities(func.sum(Order.quantity)).scalar() or 0
        
        return {
            "date": query_date,
            "total_orders": total_orders,
            "completed_orders": completed_orders,
            "cancelled_orders": cancelled_orders,
            "total_amount": round(total_amount, 2),
            "total_people": int(total_people)
        }

    @staticmethod
    def get_pending_orders_for_date(db: Session, query_date: date) -> List[Order]:
        """获取某日待处理的订单"""
        start = datetime.combine(query_date, datetime.min.time())
        end = datetime.combine(query_date, datetime.max.time())
        return db.query(Order).filter(
            Order.dining_date >= start,
            Order.dining_date <= end,
            Order.status.in_([OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PREPARING])
        ).all()

    @staticmethod
    def get_unverified_orders(db: Session, query_date: date) -> List[Order]:
        """获取某日未核销的订单"""
        start = datetime.combine(query_date, datetime.min.time())
        end = datetime.combine(query_date, datetime.max.time())
        return db.query(Order).filter(
            Order.dining_date >= start,
            Order.dining_date <= end,
            Order.status.in_([OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PREPARING, OrderStatus.READY])
        ).all()