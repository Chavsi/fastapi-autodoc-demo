# Rate Limiting

## Tiers

### Public (unauthenticated)
- Login/register forms
- Public API endpoints
- **Limit**: 20 requests/minute per IP

### Authenticated
- Protected API endpoints
- Based on user's Plan
- **Default**: 100 requests/minute per user

## Implementation

Uses Redis for distributed rate limiting.

### Configuration

```python
# config.py
REDIS_URL: str = "redis://localhost:6379/0"
RATE_LIMIT_PUBLIC: int = 20      # per minute
RATE_LIMIT_AUTH_DEFAULT: int = 100
```

### Usage

```python
from app.core.rate_limit import rate_limit

# Public endpoint
@router.post("/login")
@rate_limit(tier="public")
def login(form: LoginForm):
    ...

# Authenticated endpoint
@router.get("/devices")
@rate_limit(tier="auth")
def list_devices(user = Depends(get_current_user)):
    ...
```

### Redis Keys

```
rate:public:{ip}:{endpoint}
rate:auth:{user_id}:{endpoint}
```

### Response Headers

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1699999999
```

### Error Response

```json
{
  "detail": "Rate limit exceeded. Try again in 45 seconds.",
  "retry_after": 45
}
```
HTTP Status: `429 Too Many Requests`
