# AssetKit - Task Tracker

## DONE
- Migrar a estructura boilerplate escalable
- Centralizar config con pydantic-settings v2
- Crear excepciones personalizadas (no HTTPException directo)
- Crear constants.py para mensajes (SSOT)
- Agregar DI para services
- Registrar LoggingMiddleware
- Agregar soporte multi-tenancy (company_id)
- Agregar auth JWT con OAuth2
- Configurar Alembic para migraciones
- Crear CLAUDE.md con convenciones
- Eliminar middleware/logging.py (duplicado de core/middleware.py)
- Eliminar core/permissions.py (no se usa)
- Eliminar UserLogin de schemas/user.py (no se usa)
- Eliminar carpeta repositories/ (vacía)
- Eliminar Limits de constants.py (se usa settings)
- Proteger /reset y /demo/seed solo para DEBUG
- Hacer explícito db.add(device) en assignment_service

## DOING

## TODO
- Validar company_id en endpoints individuales (GET by id)
- Agregar tests para endpoints protegidos
- Implementar refresh tokens
- Agregar rate limiting
- Documentar API con ejemplos en OpenAPI
