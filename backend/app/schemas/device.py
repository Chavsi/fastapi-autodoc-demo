"""Device schemas."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from app.models.device import DeviceKind


class DeviceBase(BaseModel):
    code: str
    kind: DeviceKind
    brand: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None


class DeviceCreate(DeviceBase):
    pass


class DeviceUpdate(BaseModel):
    code: Optional[str] = None
    kind: Optional[DeviceKind] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None


class DeviceResponse(DeviceBase):
    id: int
    assigned_to_id: Optional[int] = None
    assigned_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
