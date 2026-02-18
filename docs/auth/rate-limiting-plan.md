# Plan de Implementación: Rate Limiting

## Objetivo
Implementar rate limiting escalable con Redis, dos capas (público/autenticado), configurable via env vars, y decoradores para FastAPI.

---

## 1. Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                        REQUEST                               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    RATE LIMIT MIDDLEWARE                     │
│  ┌─────────────────┐    ┌─────────────────────────────────┐ │
│  │ Tier: PUBLIC    │    │ Tier: AUTHENTICATED             │ │
│  │ Key: IP         │    │ Key: user_id                    │ │
│  │ Limit: 20/min   │    │ Limit: based on Plan            │ │
│  └─────────────────┘    └─────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                         REDIS                                │
│  rate:public:{ip}:{endpoint} = count, TTL=60s               │
│  rate:auth:{user_id}:{endpoint} = count, TTL=60s            │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Configuración (config.py + .env)

### Variables de Entorno
```env
# Redis
REDIS_URL=redis://localhost:6379/0

# Rate Limiting - Public (sin auth)
RATE_LIMIT_PUBLIC_REQUESTS=20
RATE_LIMIT_PUBLIC_WINDOW_SECONDS=60

# Rate Limiting - Auth (con token)
RATE_LIMIT_AUTH_REQUESTS=100
RATE_LIMIT_AUTH_WINDOW_SECONDS=60

# Rate Limiting - Enabled
RATE_LIMIT_ENABLED=true
```

### Settings en config.py
```python
# ==================== Redis ====================
REDIS_URL: str = "redis://localhost:6379/0"

# ==================== Rate Limiting ====================
RATE_LIMIT_ENABLED: bool = True
RATE_LIMIT_PUBLIC_REQUESTS: int = 20      # requests per window
RATE_LIMIT_PUBLIC_WINDOW: int = 60        # seconds
RATE_LIMIT_AUTH_REQUESTS: int = 100       # requests per window
RATE_LIMIT_AUTH_WINDOW: int = 60          # seconds
```

---

## 3. Componentes a Crear

### 3.1 `core/redis.py` - Conexión Redis
```python
# Singleton de conexión Redis
# Async con aioredis
# Fallback graceful si Redis no disponible
```

### 3.2 `core/rate_limit.py` - Lógica Principal
```python
class RateLimiter:
    """Rate limiter con Redis backend."""

    async def check(self, key: str, limit: int, window: int) -> RateLimitResult
    async def get_remaining(self, key: str) -> int

class RateLimitResult:
    allowed: bool
    limit: int
    remaining: int
    reset_at: int  # timestamp
    retry_after: int  # seconds (solo si blocked)
```

### 3.3 `core/rate_limit_deps.py` - Dependencies FastAPI
```python
# Dependency para inyectar en endpoints
def rate_limit(tier: Literal["public", "auth"] = "public"):
    """
    Dependency que aplica rate limiting.

    Uso:
        @router.post("/login")
        def login(_: None = Depends(rate_limit("public"))):
            ...
    """
```

### 3.4 `core/rate_limit_decorator.py` - Decorador Alternativo
```python
# Decorador para sintaxis más limpia
@rate_limited(tier="public")
@router.post("/login")
def login():
    ...
```

### 3.5 `core/exceptions.py` - Nueva Excepción
```python
class RateLimitExceededException(AppException):
    """429 Too Many Requests."""
    def __init__(self, retry_after: int):
        super().__init__(
            status_code=429,
            detail=f"Rate limit exceeded. Retry after {retry_after} seconds.",
            headers={"Retry-After": str(retry_after)}
        )
```

---

## 4. Headers de Respuesta

Todas las respuestas incluirán:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1699999999
```

Si se excede:
```
HTTP/1.1 429 Too Many Requests
Retry-After: 45
Content-Type: application/json

{
  "detail": "Rate limit exceeded. Retry after 45 seconds.",
  "retry_after": 45
}
```

---

## 5. Tiers y Límites por Plan

### Tier: PUBLIC (sin autenticación)
- Key: `rate:public:{client_ip}:{endpoint_path}`
- Límite: `RATE_LIMIT_PUBLIC_REQUESTS` / `RATE_LIMIT_PUBLIC_WINDOW`
- Aplica a: `/api/v1/auth/login`, `/api/v1/auth/register`, endpoints públicos

### Tier: AUTH (con token válido)
- Key: `rate:auth:{user_id}:{endpoint_path}`
- Límite base: `RATE_LIMIT_AUTH_REQUESTS` / `RATE_LIMIT_AUTH_WINDOW`
- **Override por Plan**: Si el usuario tiene un Plan, usar `plan.limits.rate_limit_per_minute`

```python
# Lógica de límite por plan
if user.plan and user.plan.limits.get("rate_limit_per_minute"):
    limit = user.plan.limits["rate_limit_per_minute"]
else:
    limit = settings.RATE_LIMIT_AUTH_REQUESTS
```

---

## 6. Redis Key Design

### Estructura
```
rate:{tier}:{identifier}:{endpoint}
```

### Ejemplos
```
rate:public:192.168.1.100:/api/v1/auth/login
rate:auth:42:/api/v1/devices
rate:auth:42:global  # para límite global por usuario
```

### TTL
- Cada key expira automáticamente después del window (ej: 60s)
- Usa INCR + EXPIRE atómico

---

## 7. Algoritmo: Sliding Window Counter

Usaremos **Sliding Window** con Redis para precisión:

```python
async def check_rate_limit(key: str, limit: int, window: int) -> bool:
    now = time.time()
    window_start = now - window

    pipe = redis.pipeline()
    # Remover entries viejas
    pipe.zremrangebyscore(key, 0, window_start)
    # Agregar request actual
    pipe.zadd(key, {str(now): now})
    # Contar requests en window
    pipe.zcard(key)
    # Renovar TTL
    pipe.expire(key, window)

    results = await pipe.execute()
    count = results[2]

    return count <= limit
```

---

## 8. Fallback sin Redis

Si Redis no está disponible:
1. Log warning
2. **Permitir request** (fail open) - no bloquear usuarios
3. Opcionalmente: rate limit en memoria con dict (solo para dev)

```python
RATE_LIMIT_FALLBACK_MODE: str = "allow"  # "allow" | "memory" | "deny"
```

---

## 9. Docker Compose

```yaml
services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  redis_data:
```

---

## 10. Archivos a Crear/Modificar

### Nuevos Archivos
| Archivo | Descripción |
|---------|-------------|
| `core/redis.py` | Conexión Redis singleton |
| `core/rate_limit.py` | RateLimiter class |
| `core/rate_limit_deps.py` | Dependencies FastAPI |

### Modificar
| Archivo | Cambio |
|---------|--------|
| `config.py` | Agregar settings de Redis y rate limit |
| `requirements.txt` | Agregar `redis[hiredis]>=5.0` |
| `.env.example` | Agregar variables |
| `docker-compose.yml` | Agregar servicio Redis |
| `core/exceptions.py` | Agregar RateLimitExceededException |

---

## 11. Uso en Endpoints

### Opción A: Dependency (Recomendada)
```python
from app.core.rate_limit_deps import rate_limit

@router.post("/login")
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    _: None = Depends(rate_limit("public")),
):
    ...

@router.get("/devices")
async def list_devices(
    _: None = Depends(rate_limit("auth")),
    user: User = Depends(get_current_user),
):
    ...
```

### Opción B: Decorador
```python
from app.core.rate_limit_deps import rate_limited

@router.post("/login")
@rate_limited("public")
async def login(form: OAuth2PasswordRequestForm = Depends()):
    ...
```

### Opción C: Middleware Global (para todas las rutas)
```python
# En main.py - aplica rate limit básico a TODO
app.add_middleware(RateLimitMiddleware)
```

---

## 12. Testing

### Tests Unitarios
- `test_rate_limiter.py`: Probar lógica de sliding window
- Mock Redis para tests

### Tests de Integración
- Usar `fakeredis` o Redis real en Docker
- Probar que se bloquea después de N requests
- Probar headers de respuesta
- Probar reset después de window

---

## 13. Orden de Implementación

1. **Configuración** - Agregar settings en config.py y .env
2. **Docker** - Agregar Redis a docker-compose.yml
3. **Redis Connection** - Crear core/redis.py
4. **Rate Limiter** - Crear core/rate_limit.py
5. **Exception** - Agregar RateLimitExceededException
6. **Dependencies** - Crear core/rate_limit_deps.py
7. **Aplicar a endpoints** - Login, register, y endpoints públicos
8. **Tests** - Crear tests básicos
9. **Docs** - Actualizar documentación

---

## 14. Consideraciones de Producción

- **Redis Cluster**: Para alta disponibilidad, usar Redis Sentinel o Cluster
- **Monitoring**: Métricas de rate limit hits/blocks en Prometheus
- **Whitelisting**: Lista de IPs que no aplican rate limit (ej: health checks)
- **Blacklisting**: Lista de IPs bloqueadas permanentemente
- **Dynamic limits**: Ajustar límites en runtime sin redeploy

---

## Preguntas para Confirmar

1. ¿Usar Dependency o Decorador como patrón principal?
2. ¿Implementar middleware global además de por-endpoint?
3. ¿Fallback mode: "allow" (permisivo) o "memory" (rate limit local)?
4. ¿Agregar endpoint `/api/rate-limit/status` para debug?
