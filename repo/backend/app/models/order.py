from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum, Text, Integer as SqlInteger
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum


class OrderStatus(str, enum.Enum):
    PENDING = "pending"  # 待处理
    CONFIRMED = "confirmed"  # 已确认
    PREPARING = "preparing"  # 备餐中
    READY = "ready"  # 待取餐
    COMPLETED = "completed"  # 已完成
    CANCELLED = "cancelled"  # 已取消
    EXPIRED = "expired"  # 已过期


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(20), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    dish_id = Column(Integer, ForeignKey("dishes.id"), nullable=False)
    quantity = Column(SqlInteger, default=1)
    total_price = Column(Float, nullable=False)
    dining_date = Column(DateTime(timezone=True), nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)
    remark = Column(Text, nullable=True)
    verified_at = Column(DateTime(timezone=True), nullable=True)
    verified_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    cancel_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", foreign_keys=[user_id], backref="orders")
    dish = relationship("Dish", backref="orders")
    verifier = relationship("User", foreign_keys=[verified_by])