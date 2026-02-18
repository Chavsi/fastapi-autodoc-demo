from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    company_id: int
    name: str
    username: Optional[str] = None
    email: Optional[EmailStr] = None

class UserOut(BaseModel):
    id: int
    company_id: int
    name: str
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    class Config:
        from_attributes = True

class DeviceCreate(BaseModel):
    company_id: int
    code: str = Field(..., min_length=1)
    kind: str = Field(..., description="PC | Celular | Periferico")
    brand: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None

class DeviceOut(BaseModel):
    id: int
    company_id: int
    code: str
    kind: str
    brand: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    asset_user_id: Optional[int] = None
    assignment_date: Optional[datetime] = None
    label: str
    class Config:
        from_attributes = True

class AssignIn(BaseModel):
    asset_user_id: int

class LogOut(BaseModel):
    id: int
    company_id: int
    item_id: str
    device_type: Optional[str]
    device_id: Optional[int]
    code: Optional[str]
    prev_asset_user_id: Optional[int]
    asset_user_id: Optional[int]
    action: str
    timestamp: datetime
    note: Optional[str] = None
    label: str
    class Config:
        from_attributes = True
