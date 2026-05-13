from fastapi import APIRouter
from app.api.v1 import auth, users, categories, dishes, orders, statistics, logs

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])
api_router.include_router(categories.router, prefix="/categories", tags=["菜品分类"])
api_router.include_router(dishes.router, prefix="/dishes", tags=["菜品管理"])
api_router.include_router(orders.router, prefix="/orders", tags=["订单管理"])
api_router.include_router(statistics.router, prefix="/statistics", tags=["数据统计"])
api_router.include_router(logs.router, prefix="/logs", tags=["系统日志"])