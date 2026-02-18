"""Endpoints de asignaciones."""
from typing import List
from fastapi import APIRouter, Depends

from app.config import settings
from app.dependencies import (
    get_user_service,
    get_device_service,
    get_assignment_service,
    get_current_active_user,
)
from app.schemas.assignment import AssignRequest, AssignmentLogResponse
from app.services.assignment_service import AssignmentService
from app.services.device_service import DeviceService
from app.services.user_service import UserService
from app.models.user import User
from app.core.exceptions import (
    DeviceNotFoundException,
    UserNotFoundException,
    DeviceNotAssignedException,
)

router = APIRouter()


@router.post("/devices/{device_id}/assign", response_model=AssignmentLogResponse)
def assign_device(
    device_id: int,
    data: AssignRequest,
    device_service: DeviceService = Depends(get_device_service),
    user_service: UserService = Depends(get_user_service),
    assignment_service: AssignmentService = Depends(get_assignment_service),
    current_user: User = Depends(get_current_active_user),
):
    """Asignar dispositivo a usuario."""
    device = device_service.get_by_id(device_id)
    if not device:
        raise DeviceNotFoundException()

    target_user = user_service.get_by_id(data.user_id)
    if not target_user:
        raise UserNotFoundException()

    return assignment_service.assign(device, target_user, note=data.note)


@router.post("/devices/{device_id}/release", response_model=AssignmentLogResponse)
def release_device(
    device_id: int,
    device_service: DeviceService = Depends(get_device_service),
    assignment_service: AssignmentService = Depends(get_assignment_service),
    current_user: User = Depends(get_current_active_user),
):
    """Liberar dispositivo."""
    device = device_service.get_by_id(device_id)
    if not device:
        raise DeviceNotFoundException()

    if not device.assigned_to_id:
        raise DeviceNotAssignedException()

    return assignment_service.release(device)


@router.get("/logs", response_model=List[AssignmentLogResponse])
def list_logs(
    skip: int = 0,
    limit: int = settings.DEFAULT_PAGE_SIZE,
    service: AssignmentService = Depends(get_assignment_service),
    current_user: User = Depends(get_current_active_user),
):
    """Listar logs de asignaciones."""
    # Filtrar por empresa si no es superuser
    company_id = None if current_user.is_superuser else current_user.company_id
    return service.get_all(skip=skip, limit=limit, company_id=company_id)


@router.get("/logs/device/{device_id}", response_model=List[AssignmentLogResponse])
def list_device_logs(
    device_id: int,
    service: AssignmentService = Depends(get_assignment_service),
    current_user: User = Depends(get_current_active_user),
):
    """Listar logs de un dispositivo específico."""
    return service.get_by_device(device_id)
