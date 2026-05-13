from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.dish import Dish
from app.schemas.dish import DishCreate, DishUpdate


class DishService:
    @staticmethod
    def get_dish_by_id(db: Session, dish_id: int) -> Optional[Dish]:
        return db.query(Dish).filter(Dish.id == dish_id).first()

    @staticmethod
    def get_dishes(db: Session, skip: int = 0, limit: int = 100, category_id: Optional[int] = None, is_active: Optional[bool] = None) -> List[Dish]:
        query = db.query(Dish)
        if category_id:
            query = query.filter(Dish.category_id == category_id)
        if is_active is not None:
            query = query.filter(Dish.is_active == is_active)
        return query.order_by(Dish.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_dishes_count(db: Session, category_id: Optional[int] = None, is_active: Optional[bool] = None) -> int:
        query = db.query(Dish)
        if category_id:
            query = query.filter(Dish.category_id == category_id)
        if is_active is not None:
            query = query.filter(Dish.is_active == is_active)
        return query.count()

    @staticmethod
    def create_dish(db: Session, dish_create: DishCreate) -> Dish:
        db_dish = Dish(
            name=dish_create.name,
            price=dish_create.price,
            image_url=dish_create.image_url,
            ingredients=dish_create.ingredients,
            description=dish_create.description,
            category_id=dish_create.category_id,
            stock=dish_create.stock,
            is_active=dish_create.is_active
        )
        db.add(db_dish)
        db.commit()
        db.refresh(db_dish)
        return db_dish

    @staticmethod
    def update_dish(db: Session, dish: Dish, dish_update: DishUpdate) -> Dish:
        update_data = dish_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(dish, field, value)
        db.commit()
        db.refresh(dish)
        return dish

    @staticmethod
    def delete_dish(db: Session, dish: Dish) -> None:
        db.delete(dish)
        db.commit()

    @staticmethod
    def update_stock(db: Session, dish: Dish, quantity: int) -> Dish:
        dish.stock += quantity
        db.commit()
        db.refresh(dish)
        return dish