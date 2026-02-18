# AssetKit - Task Tracker

## DONE
- Migrar a estructura boilerplate escalable
- Centralizar config con pydantic-settings v2
- Crear excepciones personalizadas
- Crear constants.py para mensajes (SSOT)
- Agregar DI para services
- Registrar LoggingMiddleware
- Agregar auth JWT con OAuth2
- Configurar Alembic para migraciones
- Crear CLAUDE.md con convenciones
- Limpieza de código muerto
- Crear estructura docs/ (auth, api, frontend, db)
- Frontend: templates Jinja2 con base.html, header/footer reutilizables
- Simplificar DB: quitar company_id de todos los modelos
- Agregar modelo Role (RBAC con permisos)
- Agregar modelo Plan (tiers desacoplados de roles)
- Actualizar User con role_id y plan_id
- Actualizar endpoints para usar is_admin en vez de is_superuser

## DOING

## TODO
### Rate Limiting
- [ ] Configurar Redis en docker-compose
- [ ] Rate limit capa pública (forms, login) - más estricto
- [ ] Rate limit capa autenticada - más permisivo
- [ ] Decoradores: @rate_limit(tier="public") y @rate_limit(tier="auth")

### RBAC Helpers
- [ ] Crear dependency require_permission("devices:read")
- [ ] Crear decorador @has_permission opcional
- [ ] Seed de roles y plans por defecto

### Testing
- [ ] Tests para RBAC
- [ ] Tests para rate limiting

### Docs
- [ ] Actualizar docs/db/models.md con nuevos modelos
