from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from app.models.order import OrderStatus


class OrderBase(BaseModel):
    dish_id: int
    quantity: int = Field(default=1, ge=1)
    dining_date: datetime
    remark: Optional[str] = None


class OrderCreate(OrderBase):
    pass


class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    remark: Optional[str] = None


class OrderCancel(BaseModel):
    reason: Optional[str] = None


class OrderResponse(BaseModel):
    id: int
    order_no: str
    user_id: int
    user_name: Optional[str] = None
    department: Optional[str] = None
    dish_id: int
    dish_name: Optional[str] = None
    dish_price: Optional[float] = None
    quantity: int
    total_price: float
    dining_date: datetime
    status: OrderStatus
    remark: Optional[str] = None
    verified_at: Optional[datetime] = None
    verified_by: Optional[int] = None
    verifier_name: Optional[str] = None
    cancelled_at: Optional[datetime] = None
    cancel_reason: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class OrderQuery(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[OrderStatus] = None
    user_id: Optional[int] = None
    department: Optional[str] = None
    dish_id: Optional[int] = None


class OrderStatistics(BaseModel):
    date: date
    total_orders: int
    total_amount: float
    total_people: int
    dish_stats: List[dict]


class DailyStatistics(BaseModel):
    date: date
    total_orders: int
    completed_orders: int
    cancelled_orders: int
    total_amount: float
    total_people: int