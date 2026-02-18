"""Servicio de asignaciones."""
from typing import Optional, List
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.config import settings
from app.models.device import Device
from app.models.user import User
from app.models.assignment_log import AssignmentLog, ActionType


class AssignmentService:
    """Servicio para lógica de asignaciones."""

    def __init__(self, db: Session):
        self.db = db

    def assign(
        self,
        device: Device,
        user: User,
        note: Optional[str] = None,
    ) -> AssignmentLog:
        """Asignar dispositivo a usuario."""
        prev_user_id = device.assigned_to_id

        # Actualizar dispositivo
        device.assigned_to_id = user.id
        device.assigned_at = datetime.now(timezone.utc)

        # Crear log
        log = AssignmentLog(
            device_id=device.id,
            company_id=device.company_id,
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
        """Liberar dispositivo."""
        prev_user_id = device.assigned_to_id

        # Actualizar dispositivo
        device.assigned_to_id = None
        device.assigned_at = None

        # Crear log
        log = AssignmentLog(
            device_id=device.id,
            company_id=device.company_id,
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

    def get_all(
        self,
        skip: int = 0,
        limit: int = None,
        company_id: int = None,
    ) -> List[AssignmentLog]:
        """Listar logs con paginación y filtro opcional por empresa."""
        if limit is None:
            limit = settings.DEFAULT_PAGE_SIZE

        query = self.db.query(AssignmentLog)
        if company_id is not None:
            query = query.filter(AssignmentLog.company_id == company_id)
        return query.order_by(AssignmentLog.timestamp.desc()).offset(skip).limit(limit).all()

    def get_by_device(self, device_id: int) -> List[AssignmentLog]:
        return (
            self.db.query(AssignmentLog)
            .filter(AssignmentLog.device_id == device_id)
            .order_by(AssignmentLog.timestamp.desc())
            .all()
        )

    def count(self, company_id: int = None) -> int:
        """Contar logs."""
        query = self.db.query(AssignmentLog)
        if company_id is not None:
            query = query.filter(AssignmentLog.company_id == company_id)
        return query.count()
