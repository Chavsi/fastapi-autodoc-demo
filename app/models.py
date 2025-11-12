from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint, CheckConstraint, func
from .database import Base

class AssetUser(Base):
    __tablename__ = "asset_users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    company_id: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(String(100))
    username: Mapped[str | None] = mapped_column(String(100))
    email: Mapped[str | None] = mapped_column(String(200))
    is_active: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped["DateTime"] = mapped_column(DateTime, server_default=func.now())

    devices: Mapped[list["Device"]] = relationship("Device", back_populates="asset_user")

    __table_args__ = (
        UniqueConstraint("company_id", "username", name="uq_asset_user_username_per_company"),
        UniqueConstraint("company_id", "email", name="uq_asset_user_email_per_company"),
    )

class Device(Base):
    __tablename__ = "devices"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    company_id: Mapped[int] = mapped_column(Integer, nullable=False)
    code: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    kind: Mapped[str] = mapped_column(String(20))  # "PC" | "Celular" | "Periferico"
    brand: Mapped[str | None] = mapped_column(String(100))
    model: Mapped[str | None] = mapped_column(String(100))
    serial_number: Mapped[str | None] = mapped_column(String(100))

    asset_user_id: Mapped[int | None] = mapped_column(ForeignKey("asset_users.id", ondelete="SET NULL"))
    assignment_date: Mapped["DateTime | None"] = mapped_column(DateTime, nullable=True)

    label: Mapped[str] = mapped_column(String(200), default="")

    asset_user: Mapped["AssetUser | None"] = relationship("AssetUser", back_populates="devices")

    __table_args__ = (
        UniqueConstraint("company_id", "code", name="uq_device_code_per_company"),
    )

class DeviceAssignmentLog(Base):
    __tablename__ = "device_assignment_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    company_id: Mapped[int] = mapped_column(Integer, nullable=False)
    item_id: Mapped[str] = mapped_column(String(32), nullable=False)
    device_type: Mapped[str | None] = mapped_column(String(20))
    device_id: Mapped[int | None] = mapped_column(Integer)
    code: Mapped[str | None] = mapped_column(String(100))
    prev_asset_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    asset_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    action: Mapped[str] = mapped_column(String(10))  # 'assign' | 'release'
    timestamp: Mapped["DateTime"] = mapped_column(DateTime, server_default=func.now())
    note: Mapped[str | None] = mapped_column(String(200), nullable=True)
    label: Mapped[str] = mapped_column(String(200), nullable=False)

    __table_args__ = (
        UniqueConstraint("company_id", "item_id", name="uq_log_item_per_company"),
        CheckConstraint("action in ('assign','release')", name="ck_log_action"),
    )
