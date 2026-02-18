from fastapi import APIRouter

from app.api.v1 import auth, users, devices, assignments

api_router = APIRouter()

# Autenticación
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["auth"],
)

# Usuarios
api_router.include_router(
    users.router,
    prefix="/users",
    tags=["users"],
)

# Dispositivos
api_router.include_router(
    devices.router,
    prefix="/devices",
    tags=["devices"],
)

# Asignaciones
api_router.include_router(
    assignments.router,
    prefix="/assignments",
    tags=["assignments"],
)
