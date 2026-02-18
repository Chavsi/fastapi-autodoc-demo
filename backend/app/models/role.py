"""Role model for RBAC."""
from sqlalchemy import Column, Integer, String, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class Role(Base):
    """Role with permissions for RBAC."""
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # admin, user, viewer
    description = Column(String(255), nullable=True)
    permissions = Column(JSON, default=list)  # ["devices:read", "devices:write", ...]

    # Relationships
    users = relationship("User", back_populates="role")

    def has_permission(self, permission: str) -> bool:
        """Check if role has a specific permission."""
        if "*" in self.permissions:
            return True
        return permission in self.permissions


# Default roles data (for seeding)
DEFAULT_ROLES = [
    {
        "name": "admin",
        "description": "Full access to all resources",
        "permissions": ["*"],
    },
    {
        "name": "user",
        "description": "Standard user with device assignment access",
        "permissions": [
            "devices:read",
            "devices:assign",
            "users:read",
            "logs:read",
        ],
    },
    {
        "name": "viewer",
        "description": "Read-only access",
        "permissions": [
            "devices:read",
            "users:read",
            "logs:read",
        ],
    },
]
