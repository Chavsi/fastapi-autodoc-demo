"""User schemas."""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    email: EmailStr
    username: str
    name: str


class UserCreate(UserBase):
    password: str = "changeme"  # Default para demos
    role_id: Optional[int] = None
    plan_id: Optional[int] = None


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    name: Optional[str] = None
    is_active: Optional[bool] = None
    role_id: Optional[int] = None
    plan_id: Optional[int] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    role_id: Optional[int] = None
    plan_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserWithRole(UserResponse):
    """User response with role details."""
    role_name: Optional[str] = None
    plan_name: Optional[str] = None
    is_admin: bool = False
