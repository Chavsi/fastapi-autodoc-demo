"""Endpoints de usuarios."""
from typing import List
from fastapi import APIRouter, Depends, status

from app.config import settings
from app.dependencies import get_user_service, get_current_active_user
from app.schemas.user import UserResponse, UserUpdate
from app.services.user_service import UserService
from app.models.user import User
from app.core.exceptions import (
    UserNotFoundException,
    ForbiddenException,
    SuperuserRequiredException,
)

router = APIRouter()


@router.get("/", response_model=List[UserResponse])
def list_users(
    skip: int = 0,
    limit: int = settings.DEFAULT_PAGE_SIZE,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_active_user),
):
    """Listar usuarios."""
    # Filtrar por empresa si no es superuser
    company_id = None if current_user.is_superuser else current_user.company_id
    return service.get_all(skip=skip, limit=limit, company_id=company_id)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_active_user)):
    """Obtener usuario actual."""
    return current_user


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_active_user),
):
    """Obtener usuario por ID."""
    user = service.get_by_id(user_id)
    if not user:
        raise UserNotFoundException()
    return user


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    data: UserUpdate,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_active_user),
):
    """Actualizar usuario."""
    user = service.get_by_id(user_id)
    if not user:
        raise UserNotFoundException()

    # Solo el propio usuario o superuser puede editar
    if user.id != current_user.id and not current_user.is_superuser:
        raise ForbiddenException()

    return service.update(user, data)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_active_user),
):
    """Eliminar usuario (solo superuser)."""
    if not current_user.is_superuser:
        raise SuperuserRequiredException()

    user = service.get_by_id(user_id)
    if not user:
        raise UserNotFoundException()

    service.delete(user)
