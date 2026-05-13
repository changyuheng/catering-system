from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.log import OperationLog, LogType
from app.schemas.log import LogCreate


class LogService:
    @staticmethod
    def create_log(db: Session, log_create: LogCreate) -> OperationLog:
        db_log = OperationLog(
            user_id=log_create.user_id,
            log_type=log_create.log_type,
            module=log_create.module,
            action=log_create.action,
            description=log_create.description,
            ip_address=log_create.ip_address,
            user_agent=log_create.user_agent
        )
        db.add(db_log)
        db.commit()
        db.refresh(db_log)
        return db_log

    @staticmethod
    def get_logs(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        user_id: Optional[int] = None,
        log_type: Optional[LogType] = None,
        module: Optional[str] = None
    ) -> List[OperationLog]:
        query = db.query(OperationLog)
        if user_id:
            query = query.filter(OperationLog.user_id == user_id)
        if log_type:
            query = query.filter(OperationLog.log_type == log_type)
        if module:
            query = query.filter(OperationLog.module == module)
        return query.order_by(OperationLog.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_logs_count(
        db: Session,
        user_id: Optional[int] = None,
        log_type: Optional[LogType] = None,
        module: Optional[str] = None
    ) -> int:
        query = db.query(OperationLog)
        if user_id:
            query = query.filter(OperationLog.user_id == user_id)
        if log_type:
            query = query.filter(OperationLog.log_type == log_type)
        if module:
            query = query.filter(OperationLog.module == module)
        return query.count()