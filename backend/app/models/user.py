"""User model."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)

    # RBAC
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=True)
    plan_id = Column(Integer, ForeignKey("plans.id"), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    role = relationship("Role", back_populates="users")
    plan = relationship("Plan", back_populates="users")

    @property
    def is_admin(self) -> bool:
        """Check if user is admin."""
        return self.role and self.role.name == "admin"

    def has_permission(self, permission: str) -> bool:
        """Check if user has a specific permission."""
        if not self.role:
            return False
        return self.role.has_permission(permission)
