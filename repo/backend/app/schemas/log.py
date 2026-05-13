from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.log import LogType


class LogBase(BaseModel):
    log_type: LogType
    module: Optional[str] = Field(None, max_length=50)
    action: str = Field(..., max_length=100)
    description: Optional[str] = None
    ip_address: Optional[str] = Field(None, max_length=50)
    user_agent: Optional[str] = Field(None, max_length=255)


class LogCreate(LogBase):
    user_id: Optional[int] = None


class LogResponse(LogBase):
    id: int
    user_id: Optional[int] = None
    username: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True