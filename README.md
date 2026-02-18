# AssetKit

API + Frontend para gestión de activos.

- **Backend**: FastAPI + SQLAlchemy + SQLite
- **Frontend**: HTMX + Tailwind + Ripple UI (sin React)

## Estructura

```
proyecto/
├── backend/
│   ├── .venv/              # Virtual environment (solo local)
│   ├── app/
│   │   ├── main.py         # Factory de la app
│   │   ├── config.py       # Settings (pydantic-settings)
│   │   ├── api/            # Endpoints
│   │   ├── models/         # SQLAlchemy
│   │   ├── schemas/        # Pydantic
│   │   ├── services/       # Lógica de negocio
│   │   └── core/           # Security, exceptions
│   ├── tests/
│   ├── alembic/            # Migraciones DB
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── index.html          # Entry point
│   ├── app.js              # JS principal
│   └── components/         # Componentes JSX (WebJSX)
│
├── run.bat                 # Script para correr (Windows)
├── run.ps1                 # Script para correr (PowerShell)
├── docker-compose.yml
└── Makefile
```

## Quick Start (Desarrollo Local)

### Primera vez

```powershell
# 1. Crear venv e instalar dependencias
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Crear archivo de configuración
copy .env.example .env

# 3. Volver a raíz
cd ..
```

### Correr el servidor

```powershell
# Opción 1: Script (recomendado)
.\run.bat

# Opción 2: Manual
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

Abrir:
- http://127.0.0.1:8000 → Frontend
- http://127.0.0.1:8000/docs → API Docs (Swagger)

## Con Docker

```powershell
# Levantar todo (API + PostgreSQL)
docker-compose up -d

# Ver logs
docker-compose logs -f api

# Bajar
docker-compose down
```

## API Endpoints

### Públicos (sin auth) - `/api/`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | /api/status | Estado del sistema |
| GET | /api/users | Listar usuarios |
| POST | /api/users | Crear usuario |
| GET | /api/devices | Listar dispositivos |
| POST | /api/devices | Crear dispositivo |
| POST | /api/devices/{id}/assign | Asignar a usuario |
| POST | /api/devices/{id}/release | Liberar |
| GET | /api/logs | Historial de asignaciones |
| GET | /api/export/logs.json | Exportar JSON |
| GET | /api/export/logs.csv | Exportar CSV |
| POST | /api/demo/seed | Crear datos demo |
| POST | /api/reset | Limpiar datos |

### Con Auth - `/api/v1/`

Requieren token JWT (header `Authorization: Bearer <token>`).

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | /api/v1/auth/register | Registrar |
| POST | /api/v1/auth/login | Login → token |
| GET | /api/v1/users/me | Usuario actual |

## Configuración (.env)

```bash
# Base de datos
DATABASE_URL=sqlite:///./assetkit.db
# PROD: DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/db

# Seguridad
SECRET_KEY=cambiar-en-produccion
DEBUG=true

# CORS
CORS_ORIGINS=http://localhost:3000
```

Generar SECRET_KEY:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## Migraciones (Alembic)

```powershell
cd backend
.\.venv\Scripts\Activate.ps1

# Crear migración
alembic revision --autogenerate -m "descripcion"

# Aplicar
alembic upgrade head

# Revertir
alembic downgrade -1
```

## Deploy (Railway/Render/Fly)

1. Configurar `Root Directory` = `backend`
2. Railway detecta el `Dockerfile` automáticamente
3. Setear variables de entorno:
   - `DATABASE_URL` (PostgreSQL de Railway)
   - `SECRET_KEY` (generar uno seguro)
   - `DEBUG=false`

## Frontend Stack

Sin React, sin build step:

- **HTMX**: Interactividad declarativa desde HTML
- **Tailwind CSS**: Estilos utility-first
- **Ripple UI**: Componentes Tailwind
- **WebJSX**: JSX sin React (componentes reutilizables)

Los componentes `.jsx` en `frontend/components/` se pueden usar con WebJSX cuando necesites más complejidad.
