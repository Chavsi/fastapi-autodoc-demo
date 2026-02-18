from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import schemas, crud

router = APIRouter(prefix="/asset-users", tags=["asset-users"])

@router.post("", response_model=schemas.AssetUserRead)
def create(u: schemas.AssetUserCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_asset_user(db, company_id=u.company_id, name=u.name, username=u.username, email=u.email)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=list[schemas.AssetUserRead])
def list(company_id: int | None = None, db: Session = Depends(get_db)):
    return crud.list_users(db, company_id=company_id)
