"""Device service."""
from typing import Optional, List
from sqlalchemy.orm import Session

from app.config import settings
from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceUpdate


class DeviceService:
    """Service for device business logic."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, device_id: int) -> Optional[Device]:
        return self.db.query(Device).filter(Device.id == device_id).first()

    def get_by_code(self, code: str) -> Optional[Device]:
        return self.db.query(Device).filter(Device.code == code).first()

    def get_all(self, skip: int = 0, limit: int = None) -> List[Device]:
        """List devices with pagination."""
        if limit is None:
            limit = settings.DEFAULT_PAGE_SIZE
        return self.db.query(Device).offset(skip).limit(limit).all()

    def create(self, data: DeviceCreate) -> Device:
        device = Device(**data.model_dump())
        self.db.add(device)
        self.db.commit()
        self.db.refresh(device)
        return device

    def update(self, device: Device, data: DeviceUpdate) -> Device:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(device, field, value)
        self.db.commit()
        self.db.refresh(device)
        return device

    def delete(self, device: Device) -> None:
        self.db.delete(device)
        self.db.commit()

    def count(self) -> int:
        """Count devices."""
        return self.db.query(Device).count()
