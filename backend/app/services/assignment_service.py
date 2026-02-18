"""Assignment service."""
from typing import Optional, List
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.config import settings
from app.models.device import Device
from app.models.user import User
from app.models.assignment_log import AssignmentLog, ActionType


class AssignmentService:
    """Service for assignment logic."""

    def __init__(self, db: Session):
        self.db = db

    def assign(
        self,
        device: Device,
        user: User,
        note: Optional[str] = None,
    ) -> AssignmentLog:
        """Assign device to user."""
        prev_user_id = device.assigned_to_id

        # Update device
        device.assigned_to_id = user.id
        device.assigned_at = datetime.now(timezone.utc)

        # Create log
        log = AssignmentLog(
            device_id=device.id,
            action=ActionType.ASSIGN,
            from_user_id=prev_user_id,
            to_user_id=user.id,
            note=note,
        )
        self.db.add(device)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def release(self, device: Device, note: Optional[str] = None) -> AssignmentLog:
        """Release device."""
        prev_user_id = device.assigned_to_id

        # Update device
        device.assigned_to_id = None
        device.assigned_at = None

        # Create log
        log = AssignmentLog(
            device_id=device.id,
            action=ActionType.RELEASE,
            from_user_id=prev_user_id,
            to_user_id=None,
            note=note,
        )
        self.db.add(device)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def get_all(self, skip: int = 0, limit: int = None) -> List[AssignmentLog]:
        """List assignment logs with pagination."""
        if limit is None:
            limit = settings.DEFAULT_PAGE_SIZE
        return (
            self.db.query(AssignmentLog)
            .order_by(AssignmentLog.timestamp.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_device(self, device_id: int) -> List[AssignmentLog]:
        return (
            self.db.query(AssignmentLog)
            .filter(AssignmentLog.device_id == device_id)
            .order_by(AssignmentLog.timestamp.desc())
            .all()
        )

    def count(self) -> int:
        """Count logs."""
        return self.db.query(AssignmentLog).count()
