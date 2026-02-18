from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import schemas, crud

router = APIRouter(prefix="/assignments", tags=["assignments"])

@router.post("/{device_id}/assign", response_model=schemas.DeviceRead)
def assign(device_id: int, payload: schemas.AssignRequest, db: Session = Depends(get_db)):
    try:
        return crud.assign_device(db, device_id=device_id, company_id=payload.company_id, asset_user_id=payload.asset_user_id, note=payload.note)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{device_id}/release", response_model=schemas.DeviceRead)
def release(device_id: int, payload: schemas.ReleaseRequest, db: Session = Depends(get_db)):
    try:
        return crud.release_device(db, device_id=device_id, company_id=payload.company_id, note=payload.note)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/logs", response_model=list[schemas.AssignmentLogRead])
def logs(company_id: int | None = None, device_id: int | None = None, db: Session = Depends(get_db)):
    return crud.list_assignment_logs(db, company_id=company_id, device_id=device_id)
