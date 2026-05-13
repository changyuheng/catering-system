from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    @staticmethod
    def get_category_by_id(db: Session, category_id: int) -> Optional[Category]:
        return db.query(Category).filter(Category.id == category_id).first()

    @staticmethod
    def get_category_by_name(db: Session, name: str) -> Optional[Category]:
        return db.query(Category).filter(Category.name == name).first()

    @staticmethod
    def get_categories(db: Session, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[Category]:
        query = db.query(Category)
        if is_active is not None:
            query = query.filter(Category.is_active == is_active)
        return query.order_by(Category.sort_order.asc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_categories_count(db: Session, is_active: Optional[bool] = None) -> int:
        query = db.query(Category)
        if is_active is not None:
            query = query.filter(Category.is_active == is_active)
        return query.count()

    @staticmethod
    def create_category(db: Session, category_create: CategoryCreate) -> Category:
        db_category = Category(
            name=category_create.name,
            description=category_create.description,
            sort_order=category_create.sort_order,
            is_active=category_create.is_active
        )
        db.add(db_category)
        db.commit()
        db.refresh(db_category)
        return db_category

    @staticmethod
    def update_category(db: Session, category: Category, category_update: CategoryUpdate) -> Category:
        update_data = category_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(category, field, value)
        db.commit()
        db.refresh(category)
        return category

    @staticmethod
    def delete_category(db: Session, category: Category) -> None:
        db.delete(category)
        db.commit()