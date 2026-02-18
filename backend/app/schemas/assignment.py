from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from app.models.assignment_log import ActionType


class AssignRequest(BaseModel):
    user_id: int
    note: Optional[str] = None


class AssignmentLogResponse(BaseModel):
    id: int
    device_id: int
    company_id: int
    action: ActionType
    from_user_id: Optional[int] = None
    to_user_id: Optional[int] = None
    note: Optional[str] = None
    timestamp: datetime

    class Config:
        from_attributes = True
