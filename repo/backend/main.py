from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.core.config import settings
from app.api.v1 import api_router
from app.db.database import init_db
from app.core.security import get_password_hash
from app.models.user import User, UserRole
from sqlalchemy.orm import Session
from app.db.database import SessionLocal

app = FastAPI(
    title=settings.APP_NAME,
    description="企业食堂订餐管理系统 API",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务
uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

# 注册API路由
app.include_router(api_router, prefix=settings.API_V1_STR)


def init_default_data():
    """初始化默认数据"""
    db = SessionLocal()
    try:
        # 检查是否已存在管理员账号
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            # 创建系统管理员
            admin_user = User(
                username="admin",
                password_hash=get_password_hash("admin123"),
                name="系统管理员",
                department="IT部",
                role=UserRole.SYSTEM_ADMIN,
                is_active=True
            )
            db.add(admin_user)
            
            # 创建食堂管理员
            canteen_admin = User(
                username="canteen",
                password_hash=get_password_hash("canteen123"),
                name="食堂管理员",
                department="食堂",
                role=UserRole.ADMIN,
                is_active=True
            )
            db.add(canteen_admin)
            
            # 创建测试员工
            employee = User(
                username="employee",
                password_hash=get_password_hash("employee123"),
                name="测试员工",
                department="技术部",
                role=UserRole.EMPLOYEE,
                is_active=True
            )
            db.add(employee)
            
            db.commit()
            print("默认用户创建成功")
            print("系统管理员: admin / admin123")
            print("食堂管理员: canteen / canteen123")
            print("测试员工: employee / employee123")
    finally:
        db.close()


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    # 初始化数据库
    init_db()
    # 初始化默认数据
    init_default_data()
    print(f"应用启动成功: {settings.APP_NAME}")


@app.get("/")
async def root():
    return {
        "message": settings.APP_NAME,
        "version": "1.0.0",
        "docs_url": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)