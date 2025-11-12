from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import schemas, crud

router = APIRouter(prefix="/devices", tags=["devices"])

@router.post("", response_model=schemas.DeviceRead)
def create(d: schemas.DeviceCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_device(db, **d.dict())
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=list[schemas.DeviceRead])
def list(company_id: int | None = None, kind: str | None = None, db: Session = Depends(get_db)):
    return crud.list_devices(db, company_id=company_id, kind=kind)
