from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
import enum

from app.database import Base


class ActionType(str, enum.Enum):
    ASSIGN = "assign"
    RELEASE = "release"


class AssignmentLog(Base):
    __tablename__ = "assignment_logs"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    company_id = Column(Integer, index=True, nullable=False)
    action = Column(Enum(ActionType), nullable=False)

    # Usuario anterior y nuevo
    from_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    note = Column(String(500), nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
