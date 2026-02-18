# CLAUDE.md - Guía para Claude Code

Este archivo contiene el contexto y reglas para trabajar en este proyecto.

## Descripción

AssetKit es un **boilerplate CRUD** para web apps con:
- **Backend**: FastAPI + SQLAlchemy + SQLite/PostgreSQL
- **Frontend**: HTMX + Tailwind + Ripple UI (sin React)

**Propósito**: Template reutilizable para crear apps CRUD rápidamente.

## Estructura del Proyecto

```
proyecto/
├── backend/
│   ├── app/
│   │   ├── main.py              # Factory de la app
│   │   ├── config.py            # ⚡ TODA la configuración aquí
│   │   ├── constants.py         # ⚡ Constantes y mensajes
│   │   ├── database.py          # SQLAlchemy setup
│   │   ├── dependencies.py      # Inyección de dependencias
│   │   │
│   │   ├── core/                # Utilidades transversales
│   │   │   ├── security.py      # JWT, hashing
│   │   │   ├── exceptions.py    # ⚡ USAR estas excepciones
│   │   │   └── permissions.py   # Guards de permisos
│   │   │
│   │   ├── models/              # SQLAlchemy (1 archivo por entidad)
│   │   ├── schemas/             # Pydantic (1 archivo por entidad)
│   │   ├── services/            # Lógica de negocio
│   │   ├── repositories/        # Queries complejas (opcional)
│   │   │
│   │   └── api/
│   │       ├── router.py        # Agregador de routers
│   │       ├── public/          # Endpoints sin auth
│   │       └── v1/              # Endpoints con auth
│   │
│   └── tests/
│
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── components/              # Componentes JSX (WebJSX)
│
└── instance/
    └── DEPREC/                  # Código deprecado (no tocar)
```

## Reglas OBLIGATORIAS (Rails)

### 1. Configuración Centralizada

**NUNCA** hardcodear valores. Todo va en `config.py`:

```python
# ❌ MAL
def list_users(limit: int = 100):

# ✅ BIEN
from app.config import settings
def list_users(limit: int = settings.DEFAULT_PAGE_LIMIT):
```

### 2. Usar Excepciones Personalizadas

**NUNCA** usar `HTTPException` directo. Usar `core/exceptions.py`:

```python
# ❌ MAL
raise HTTPException(status_code=404, detail="Usuario no encontrado")

# ✅ BIEN
from app.core.exceptions import NotFoundException
raise NotFoundException("Usuario no encontrado")
```

### 3. Mensajes Centralizados

**NUNCA** hardcodear mensajes. Usar `constants.py`:

```python
# ❌ MAL
raise NotFoundException("Usuario no encontrado")

# ✅ BIEN
from app.constants import ErrorMsg
raise NotFoundException(ErrorMsg.USER_NOT_FOUND)
```

### 4. Un Archivo por Entidad

- `models/user.py` → Solo modelo User
- `schemas/user.py` → Solo schemas de User
- `services/user_service.py` → Solo lógica de User

### 5. Services via Dependency Injection

**NUNCA** instanciar servicios manualmente en endpoints:

```python
# ❌ MAL
@router.get("/")
def list_users(db: Session = Depends(get_db)):
    service = UserService(db)  # Instancia manual
    return service.get_all()

# ✅ BIEN
@router.get("/")
def list_users(service: UserService = Depends(get_user_service)):
    return service.get_all()
```

### 6. Endpoints Públicos vs Protegidos

- `/api/` → Endpoints públicos (sin auth) - Solo para desarrollo/demos
- `/api/v1/` → Endpoints protegidos (requieren JWT)

**CRÍTICO**: Nunca poner endpoints destructivos (delete, reset) sin auth.

### 7. Multi-tenancy

Siempre filtrar por `company_id` cuando aplique:

```python
# ❌ MAL
def get_all(self):
    return self.db.query(Device).all()

# ✅ BIEN
def get_all(self, company_id: int = None):
    query = self.db.query(Device)
    if company_id:
        query = query.filter(Device.company_id == company_id)
    return query.all()
```

## Archivos Clave

| Archivo | Propósito | Cuándo Modificar |
|---------|-----------|------------------|
| `config.py` | Settings globales | Agregar nueva config |
| `constants.py` | Mensajes, límites | Agregar constante |
| `core/exceptions.py` | Excepciones custom | Nueva excepción |
| `dependencies.py` | DI de services | Nuevo service |
| `api/router.py` | Registrar routers | Nuevo módulo API |

## Cómo Agregar una Nueva Entidad

1. **Modelo**: `models/nueva_entidad.py`
2. **Schema**: `schemas/nueva_entidad.py`
3. **Service**: `services/nueva_entidad_service.py`
4. **API**: `api/v1/nueva_entidad.py`
5. **Registrar** en `api/router.py`
6. **Dependency** en `dependencies.py`
7. **Migración**: `alembic revision --autogenerate`

## Cómo Agregar un Endpoint

```python
# api/v1/users.py

from app.dependencies import get_user_service
from app.services.user_service import UserService
from app.schemas.user import UserResponse
from app.core.exceptions import NotFoundException
from app.constants import ErrorMsg

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
):
    user = service.get_by_id(user_id)
    if not user:
        raise NotFoundException(ErrorMsg.USER_NOT_FOUND)
    return user
```

## NO Hacer

- ❌ Hardcodear strings, números, URLs
- ❌ Usar `HTTPException` directo
- ❌ Instanciar services manualmente
- ❌ Poner lógica de negocio en endpoints
- ❌ Endpoints destructivos sin auth
- ❌ Ignorar `company_id` en queries
- ❌ Modificar archivos en `instance/DEPREC/`

## Testing

```bash
cd backend
.\.venv\Scripts\Activate.ps1
pytest -v
```

## Comandos Útiles

```bash
# Desarrollo
.\run.bat

# Tests
cd backend && pytest

# Nueva migración
cd backend && alembic revision --autogenerate -m "descripcion"

# Aplicar migraciones
cd backend && alembic upgrade head
```

## Estado Actual (TODO)

- [ ] Centralizar límites de paginación en config.py
- [ ] Usar excepciones de core/exceptions.py
- [ ] Aplicar middleware de logging
- [ ] Implementar filtrado por company_id
- [ ] Dividir api/public.py en módulos
- [ ] Crear constants.py con mensajes
