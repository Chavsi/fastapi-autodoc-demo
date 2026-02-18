"""
Constantes y mensajes centralizados.
SSOT: Single Source of Truth para strings y valores mágicos.
"""


class ErrorMsg:
    """Mensajes de error."""

    # Auth
    INVALID_CREDENTIALS = "Usuario o contraseña incorrectos"
    INACTIVE_USER = "Usuario inactivo"
    INVALID_TOKEN = "No se pudo validar las credenciales"

    # User
    USER_NOT_FOUND = "Usuario no encontrado"
    EMAIL_ALREADY_EXISTS = "Email ya registrado"
    USERNAME_ALREADY_EXISTS = "Username ya existe"

    # Device
    DEVICE_NOT_FOUND = "Dispositivo no encontrado"
    DEVICE_CODE_EXISTS = "Código de dispositivo ya existe"
    DEVICE_NOT_ASSIGNED = "Dispositivo no está asignado"
    DEVICE_ALREADY_ASSIGNED = "Dispositivo ya está asignado"

    # Permissions
    NOT_AUTHORIZED = "No autorizado"
    SUPERUSER_REQUIRED = "Se requieren permisos de administrador"
    COMPANY_ACCESS_DENIED = "No tiene acceso a recursos de otra empresa"


class SuccessMsg:
    """Mensajes de éxito."""

    DATA_RESET = "Datos eliminados correctamente"
    DEVICE_ASSIGNED = "Dispositivo asignado correctamente"
    DEVICE_RELEASED = "Dispositivo liberado correctamente"


