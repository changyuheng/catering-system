from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.core.security import get_current_system_admin
from app.schemas.log import LogResponse
from app.services.log_service import LogService
from app.models.log import LogType
from app.models.user import User

router = APIRouter()


@router.get("", response_model=List[LogResponse])
def get_logs(
    skip: int = 0,
    limit: int = 100,
    user_id: Optional[int] = None,
    log_type: Optional[LogType] = None,
    module: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_system_admin)
):
    """获取操作日志（系统管理员）"""
    logs = LogService.get_logs(db, skip=skip, limit=limit, user_id=user_id, log_type=log_type, module=module)
    
    result = []
    for log in logs:
        result.append({
            "id": log.id,
            "user_id": log.user_id,
            "username": log.user.name if log.user else None,
            "log_type": log.log_type,
            "module": log.module,
            "action": log.action,
            "description": log.description,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "created_at": log.created_at
        })
    
    return result


@router.get("/types")
def get_log_types(
    current_user: User = Depends(get_current_system_admin)
):
    """获取日志类型列表"""
    return [{"value": t.value, "label": t.value} for t in LogType]