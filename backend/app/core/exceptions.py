"""
Excepciones personalizadas.
USAR estas en lugar de HTTPException directo.
"""
from fastapi import HTTPException, status

from app.constants import ErrorMsg


# ==================== Base ====================

class AppException(HTTPException):
    """Excepción base de la aplicación."""
    pass


# ==================== 400 Bad Request ====================

class BadRequestException(AppException):
    """Request inválido."""
    def __init__(self, detail: str = "Request inválido"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class EmailAlreadyExistsException(BadRequestException):
    """Email ya registrado."""
    def __init__(self):
        super().__init__(detail=ErrorMsg.EMAIL_ALREADY_EXISTS)


class UsernameAlreadyExistsException(BadRequestException):
    """Username ya existe."""
    def __init__(self):
        super().__init__(detail=ErrorMsg.USERNAME_ALREADY_EXISTS)


class DeviceCodeExistsException(BadRequestException):
    """Código de dispositivo ya existe."""
    def __init__(self):
        super().__init__(detail=ErrorMsg.DEVICE_CODE_EXISTS)


class DeviceNotAssignedException(BadRequestException):
    """Dispositivo no está asignado."""
    def __init__(self):
        super().__init__(detail=ErrorMsg.DEVICE_NOT_ASSIGNED)


# ==================== 401 Unauthorized ====================

class UnauthorizedException(AppException):
    """No autenticado."""
    def __init__(self, detail: str = ErrorMsg.INVALID_TOKEN):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class InvalidCredentialsException(UnauthorizedException):
    """Credenciales inválidas."""
    def __init__(self):
        super().__init__(detail=ErrorMsg.INVALID_CREDENTIALS)


# ==================== 403 Forbidden ====================

class ForbiddenException(AppException):
    """Sin permisos."""
    def __init__(self, detail: str = ErrorMsg.NOT_AUTHORIZED):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class SuperuserRequiredException(ForbiddenException):
    """Requiere superuser."""
    def __init__(self):
        super().__init__(detail=ErrorMsg.SUPERUSER_REQUIRED)


class CompanyAccessDeniedException(ForbiddenException):
    """Acceso a otra empresa denegado."""
    def __init__(self):
        super().__init__(detail=ErrorMsg.COMPANY_ACCESS_DENIED)


# ==================== 404 Not Found ====================

class NotFoundException(AppException):
    """Recurso no encontrado."""
    def __init__(self, detail: str = "Recurso no encontrado"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class UserNotFoundException(NotFoundException):
    """Usuario no encontrado."""
    def __init__(self):
        super().__init__(detail=ErrorMsg.USER_NOT_FOUND)


class DeviceNotFoundException(NotFoundException):
    """Dispositivo no encontrado."""
    def __init__(self):
        super().__init__(detail=ErrorMsg.DEVICE_NOT_FOUND)


# ==================== 409 Conflict ====================

class ConflictException(AppException):
    """Conflicto (ej: duplicado)."""
    def __init__(self, detail: str = "Conflicto"):
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)


# ==================== 422 Inactive ====================

class InactiveUserException(AppException):
    """Usuario inactivo."""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorMsg.INACTIVE_USER,
        )


# ==================== 429 Too Many Requests ====================

class RateLimitExceededException(AppException):
    """Rate limit exceeded."""
    def __init__(self, retry_after: int = 60):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Retry after {retry_after} seconds.",
            headers={"Retry-After": str(retry_after)},
        )
        self.retry_after = retry_after
