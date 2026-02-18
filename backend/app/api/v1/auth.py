"""Endpoints de autenticación."""
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.dependencies import get_user_service
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import UserService
from app.core.security import create_access_token, verify_password
from app.core.exceptions import (
    EmailAlreadyExistsException,
    UsernameAlreadyExistsException,
    InvalidCredentialsException,
    InactiveUserException,
)

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    data: UserCreate,
    service: UserService = Depends(get_user_service),
):
    """Registrar nuevo usuario."""
    if service.get_by_email(data.email):
        raise EmailAlreadyExistsException()
    if service.get_by_username(data.username):
        raise UsernameAlreadyExistsException()
    return service.create(data)


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: UserService = Depends(get_user_service),
):
    """Login y obtener token JWT."""
    user = service.get_by_username(form_data.username)

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise InvalidCredentialsException()

    if not user.is_active:
        raise InactiveUserException()

    access_token = create_access_token(subject=user.id)
    return Token(access_token=access_token)
