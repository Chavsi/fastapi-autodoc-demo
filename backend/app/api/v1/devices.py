"""Endpoints de dispositivos."""
from typing import List
from fastapi import APIRouter, Depends, status

from app.config import settings
from app.dependencies import get_device_service, get_current_active_user
from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceResponse
from app.services.device_service import DeviceService
from app.models.user import User
from app.core.exceptions import (
    DeviceNotFoundException,
    DeviceCodeExistsException,
)

router = APIRouter()


@router.get("/", response_model=List[DeviceResponse])
def list_devices(
    skip: int = 0,
    limit: int = settings.DEFAULT_PAGE_SIZE,
    service: DeviceService = Depends(get_device_service),
    current_user: User = Depends(get_current_active_user),
):
    """Listar dispositivos."""
    # Filtrar por empresa si no es superuser
    company_id = None if current_user.is_superuser else current_user.company_id
    return service.get_all(skip=skip, limit=limit, company_id=company_id)


@router.post("/", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(
    data: DeviceCreate,
    service: DeviceService = Depends(get_device_service),
    current_user: User = Depends(get_current_active_user),
):
    """Crear dispositivo."""
    if service.get_by_code(data.code):
        raise DeviceCodeExistsException()
    return service.create(data)


@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(
    device_id: int,
    service: DeviceService = Depends(get_device_service),
    current_user: User = Depends(get_current_active_user),
):
    """Obtener dispositivo por ID."""
    device = service.get_by_id(device_id)
    if not device:
        raise DeviceNotFoundException()
    return device


@router.patch("/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: int,
    data: DeviceUpdate,
    service: DeviceService = Depends(get_device_service),
    current_user: User = Depends(get_current_active_user),
):
    """Actualizar dispositivo."""
    device = service.get_by_id(device_id)
    if not device:
        raise DeviceNotFoundException()
    return service.update(device, data)


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(
    device_id: int,
    service: DeviceService = Depends(get_device_service),
    current_user: User = Depends(get_current_active_user),
):
    """Eliminar dispositivo."""
    device = service.get_by_id(device_id)
    if not device:
        raise DeviceNotFoundException()
    service.delete(device)
