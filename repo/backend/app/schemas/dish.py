from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DishBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)
    image_url: Optional[str] = Field(None, max_length=255)
    ingredients: Optional[str] = None
    description: Optional[str] = None
    category_id: int
    stock: int = Field(default=0, ge=0)
    is_active: bool = True


class DishCreate(DishBase):
    pass


class DishUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    price: Optional[float] = Field(None, gt=0)
    image_url: Optional[str] = Field(None, max_length=255)
    ingredients: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[int] = None
    stock: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None


class DishResponse(DishBase):
    id: int
    category_name: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True