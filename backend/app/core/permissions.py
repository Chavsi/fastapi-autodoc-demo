from functools import wraps
from fastapi import HTTPException, status

from app.models.user import User


def require_superuser(current_user: User) -> None:
    """Verificar que el usuario sea superuser."""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requieren permisos de administrador",
        )


def require_same_company(current_user: User, company_id: int) -> None:
    """Verificar que el usuario pertenezca a la misma empresa."""
    if current_user.company_id != company_id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene acceso a recursos de otra empresa",
        )
