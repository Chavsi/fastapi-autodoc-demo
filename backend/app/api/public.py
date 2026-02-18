"""
Endpoints públicos (sin autenticación).
Para desarrollo, demos y frontend sin login.
"""
from typing import List
from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
import csv
import io
import secrets

from app.config import settings
from app.constants import SuccessMsg
from app.dependencies import (
    get_db,
    get_user_service,
    get_device_service,
    get_assignment_service,
)
from app.schemas.user import UserCreate, UserResponse
from app.schemas.device import DeviceCreate, DeviceResponse
from app.schemas.assignment import AssignRequest, AssignmentLogResponse
from app.services.user_service import UserService
from app.services.device_service import DeviceService
from app.services.assignment_service import AssignmentService
from app.core.exceptions import (
    EmailAlreadyExistsException,
    UsernameAlreadyExistsException,
    DeviceCodeExistsException,
    DeviceNotFoundException,
    UserNotFoundException,
    DeviceNotAssignedException,
    ForbiddenException,
)
from sqlalchemy.orm import Session

public_router = APIRouter(tags=["public"])


# ==================== Status ====================

@public_router.get("/status")
def get_status(
    user_service: UserService = Depends(get_user_service),
    device_service: DeviceService = Depends(get_device_service),
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    """Estado general del sistema."""
    return {
        "users": user_service.count(),
        "devices": device_service.count(),
        "logs": assignment_service.count(),
    }


# ==================== Users ====================

@public_router.get("/users", response_model=List[UserResponse])
def list_users(
    skip: int = 0,
    limit: int = settings.DEFAULT_PAGE_SIZE,
    service: UserService = Depends(get_user_service),
):
    """Listar usuarios."""
    return service.get_all(skip=skip, limit=limit)


@public_router.post("/users", response_model=UserResponse)
def create_user(
    data: UserCreate,
    service: UserService = Depends(get_user_service),
):
    """Crear usuario."""
    if service.get_by_email(data.email):
        raise EmailAlreadyExistsException()
    if service.get_by_username(data.username):
        raise UsernameAlreadyExistsException()
    return service.create(data)


# ==================== Devices ====================

@public_router.get("/devices", response_model=List[DeviceResponse])
def list_devices(
    skip: int = 0,
    limit: int = settings.DEFAULT_PAGE_SIZE,
    service: DeviceService = Depends(get_device_service),
):
    """Listar dispositivos."""
    return service.get_all(skip=skip, limit=limit)


@public_router.post("/devices", response_model=DeviceResponse)
def create_device(
    data: DeviceCreate,
    service: DeviceService = Depends(get_device_service),
):
    """Crear dispositivo."""
    if service.get_by_code(data.code):
        raise DeviceCodeExistsException()
    return service.create(data)


# ==================== Assignments ====================

@public_router.post("/devices/{device_id}/assign", response_model=AssignmentLogResponse)
def assign_device(
    device_id: int,
    data: AssignRequest,
    device_service: DeviceService = Depends(get_device_service),
    user_service: UserService = Depends(get_user_service),
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    """Asignar dispositivo a usuario."""
    device = device_service.get_by_id(device_id)
    if not device:
        raise DeviceNotFoundException()

    user = user_service.get_by_id(data.user_id)
    if not user:
        raise UserNotFoundException()

    return assignment_service.assign(device, user, note=data.note)


@public_router.post("/devices/{device_id}/release", response_model=AssignmentLogResponse)
def release_device(
    device_id: int,
    device_service: DeviceService = Depends(get_device_service),
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    """Liberar dispositivo."""
    device = device_service.get_by_id(device_id)
    if not device:
        raise DeviceNotFoundException()

    if not device.assigned_to_id:
        raise DeviceNotAssignedException()

    return assignment_service.release(device)


# ==================== Logs ====================

@public_router.get("/logs", response_model=List[AssignmentLogResponse])
def list_logs(
    skip: int = 0,
    limit: int = settings.DEFAULT_PAGE_SIZE,
    service: AssignmentService = Depends(get_assignment_service),
):
    """Listar logs de asignaciones."""
    return service.get_all(skip=skip, limit=limit)


# ==================== Exports ====================

@public_router.get("/export/logs.json")
def export_logs_json(
    service: AssignmentService = Depends(get_assignment_service),
):
    """Exportar logs en JSON."""
    logs = service.get_all(skip=0, limit=settings.EXPORT_MAX_RECORDS)
    return [
        {
            "id": log.id,
            "device_id": log.device_id,
            "action": log.action.value,
            "from_user_id": log.from_user_id,
            "to_user_id": log.to_user_id,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
        }
        for log in logs
    ]


@public_router.get("/export/logs.csv")
def export_logs_csv(
    service: AssignmentService = Depends(get_assignment_service),
):
    """Exportar logs en CSV."""
    logs = service.get_all(skip=0, limit=settings.EXPORT_MAX_RECORDS)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "device_id", "action", "from_user_id", "to_user_id", "timestamp"])

    for log in logs:
        writer.writerow([
            log.id,
            log.device_id,
            log.action.value,
            log.from_user_id,
            log.to_user_id,
            log.timestamp.isoformat() if log.timestamp else "",
        ])

    return PlainTextResponse(output.getvalue(), media_type="text/csv")


# ==================== Demo/Admin ====================

@public_router.post("/demo/seed")
def seed_demo_data(
    user_service: UserService = Depends(get_user_service),
    device_service: DeviceService = Depends(get_device_service),
    assignment_service: AssignmentService = Depends(get_assignment_service),
):
    """Crear datos de demo. Solo disponible en DEBUG."""
    if not settings.DEBUG:
        raise ForbiddenException()
    # Crear usuario demo si no existe
    user = user_service.get_by_username("demo")
    if not user:
        user = user_service.create(UserCreate(
            email="demo@example.com",
            username="demo",
            name="Usuario Demo",
            password="demo123",
        ))

    # Crear dispositivo demo
    code = f"PC-{secrets.token_hex(3).upper()}"
    device = device_service.create(DeviceCreate(
        code=code,
        kind="PC",
        brand="Dell",
        model="Optiplex",
        company_id=1,
    ))

    # Asignar y liberar
    assignment_service.assign(device, user)
    assignment_service.release(device)

    return {
        "ok": True,
        "user_id": user.id,
        "device_id": device.id,
    }


@public_router.post("/reset")
def reset_data(db: Session = Depends(get_db)):
    """
    Limpiar todos los datos.
    Solo disponible en DEBUG.
    """
    if not settings.DEBUG:
        raise ForbiddenException()
    from app.models.assignment_log import AssignmentLog
    from app.models.device import Device
    from app.models.user import User

    db.query(AssignmentLog).delete()
    db.query(Device).delete()
    db.query(User).delete()
    db.commit()

    return {"ok": True, "message": SuccessMsg.DATA_RESET}
