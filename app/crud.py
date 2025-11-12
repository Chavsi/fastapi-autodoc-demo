from sqlalchemy.orm import Session
from sqlalchemy import func, select
from datetime import datetime
from . import models, schemas

def _next_item_id(db: Session, company_id: int) -> str:
    # Busca números existentes y suma 1
    res = db.execute(select(models.DeviceAssignmentLog.item_id).where(models.DeviceAssignmentLog.company_id == company_id)).all()
    maxn = 0
    for (s,) in res:
        try:
            maxn = max(maxn, int(s))
        except (TypeError, ValueError):
            continue
    return str(maxn + 1)

def create_user(db: Session, data: schemas.UserCreate):
    u = models.AssetUser(
        company_id=data.company_id,
        name=data.name,
        username=data.username,
        email=data.email,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u

def list_users(db: Session):
    return db.query(models.AssetUser).order_by(models.AssetUser.id).all()

def create_device(db: Session, data: schemas.DeviceCreate):
    label = f"{data.kind} - {data.code}".strip()
    d = models.Device(
        company_id=data.company_id,
        code=data.code,
        kind=data.kind,
        brand=data.brand,
        model=data.model,
        serial_number=data.serial_number,
        label=label,
    )
    db.add(d)
    db.commit()
    db.refresh(d)
    return d

def list_devices(db: Session):
    return db.query(models.Device).order_by(models.Device.id).all()

def assign_device(db: Session, device_id: int, asset_user_id: int):
    d = db.get(models.Device, device_id)
    if not d:
        raise ValueError("device not found")
    u = db.get(models.AssetUser, asset_user_id)
    if not u:
        raise ValueError("user not found")
    if d.company_id != u.company_id:
        raise ValueError("different company")

    prev = d.asset_user_id
    d.asset_user_id = u.id
    d.assignment_date = datetime.utcnow()

    log = models.DeviceAssignmentLog(
        company_id=d.company_id,
        item_id=_next_item_id(db, d.company_id),
        device_type=d.kind,
        device_id=d.id,
        code=d.code,
        prev_asset_user_id=prev,
        asset_user_id=u.id,
        action="assign",
        label=f"[ASSIGN] {d.kind} {d.code}",
    )
    db.add(log)
    db.commit()
    db.refresh(d)
    return d

def release_device(db: Session, device_id: int):
    d = db.get(models.Device, device_id)
    if not d:
        raise ValueError("device not found")

    prev = d.asset_user_id
    d.asset_user_id = None
    d.assignment_date = None

    log = models.DeviceAssignmentLog(
        company_id=d.company_id,
        item_id=_next_item_id(db, d.company_id),
        device_type=d.kind,
        device_id=d.id,
        code=d.code,
        prev_asset_user_id=prev,
        asset_user_id=None,
        action="release",
        label=f"[RELEASE] {d.kind} {d.code}",
    )
    db.add(log)
    db.commit()
    db.refresh(d)
    return d

def list_logs(db: Session):
    return db.query(models.DeviceAssignmentLog).order_by(models.DeviceAssignmentLog.id.desc()).all()
