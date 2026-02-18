"""Plan model for subscription tiers."""
from sqlalchemy import Column, Integer, String, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class Plan(Base):
    """Subscription plan with limits and features."""
    __tablename__ = "plans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # free, pro, enterprise
    description = Column(String(255), nullable=True)
    limits = Column(JSON, default=dict)  # {"rate_limit": 100, "max_devices": 10, ...}
    features = Column(JSON, default=list)  # ["export", "api_access", "sso", ...]

    # Relationships
    users = relationship("User", back_populates="plan")

    def get_limit(self, key: str, default: int = 0) -> int:
        """Get a specific limit value."""
        return self.limits.get(key, default) if self.limits else default

    def has_feature(self, feature: str) -> bool:
        """Check if plan has a specific feature."""
        return feature in (self.features or [])


# Default plans data (for seeding)
DEFAULT_PLANS = [
    {
        "name": "free",
        "description": "Free tier with basic features",
        "limits": {
            "rate_limit_per_minute": 20,
            "max_devices": 10,
            "max_users": 5,
        },
        "features": [],
    },
    {
        "name": "pro",
        "description": "Professional tier for teams",
        "limits": {
            "rate_limit_per_minute": 100,
            "max_devices": 100,
            "max_users": 50,
        },
        "features": ["export", "api_access"],
    },
    {
        "name": "enterprise",
        "description": "Enterprise tier with unlimited access",
        "limits": {
            "rate_limit_per_minute": 1000,
            "max_devices": -1,  # unlimited
            "max_users": -1,
        },
        "features": ["export", "api_access", "sso", "audit_log", "priority_support"],
    },
]
