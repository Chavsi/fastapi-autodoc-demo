"""
Dependency Injection.
Providers para DB, auth y services.
"""
from typing import Generator, Optional
from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from app.database import SessionLocal
from app.config import settings
from app.models.user import User
from app.core.exceptions import UnauthorizedException, InactiveUserException

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login", auto_error=False)


# ==================== Database ====================

def get_db() -> Generator[Session, None, None]:
    """Dependency para obtener sesión de DB."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ==================== Auth ====================

def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> User:
    """Dependency para obtener el usuario autenticado."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise UnauthorizedException()
    except JWTError:
        raise UnauthorizedException()

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise UnauthorizedException()
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Dependency para verificar que el usuario esté activo."""
    if not current_user.is_active:
        raise InactiveUserException()
    return current_user


def get_current_user_optional(
    db: Session = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme_optional),
) -> Optional[User]:
    """Dependency para obtener usuario si hay token (no falla si no hay)."""
    if not token:
        return None
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            return None
    except JWTError:
        return None

    user = db.query(User).filter(User.id == int(user_id)).first()
    return user if user and user.is_active else None


# ==================== Services ====================
# Importar aquí para evitar circular imports

def get_user_service(db: Session = Depends(get_db)):
    """Provider de UserService."""
    from app.services.user_service import UserService
    return UserService(db)


def get_device_service(db: Session = Depends(get_db)):
    """Provider de DeviceService."""
    from app.services.device_service import DeviceService
    return DeviceService(db)


def get_assignment_service(db: Session = Depends(get_db)):
    """Provider de AssignmentService."""
    from app.services.assignment_service import AssignmentService
    return AssignmentService(db)
