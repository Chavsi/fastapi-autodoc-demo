"""
Debug endpoints (only available in DEBUG mode).
"""
from fastapi import APIRouter, Request, Depends, HTTPException

from app.config import settings
from app.core.redis import get_redis
from app.core.rate_limit import RateLimiter, get_rate_limit_key

router = APIRouter(prefix="/debug", tags=["Debug"])


def require_debug():
    """Dependency to ensure DEBUG mode is enabled."""
    if not settings.DEBUG:
        raise HTTPException(status_code=404, detail="Not found")


@router.get("/rate-limit/status", dependencies=[Depends(require_debug)])
async def get_rate_limit_status(request: Request):
    """
    Get current rate limit status for the requesting client.
    Only available in DEBUG mode.
    """
    # Get client IP
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()
    else:
        client_ip = request.headers.get("X-Real-IP") or (
            request.client.host if request.client else "unknown"
        )

    redis_client = await get_redis()
    limiter = RateLimiter(redis_client)

    # Check status for common paths
    paths_to_check = ["/api/v1/auth/login", "/api/v1/devices", "/api/v1/users"]
    statuses = {}

    for path in paths_to_check:
        key = get_rate_limit_key("public", client_ip, path)
        status = await limiter.get_status(key, settings.RATE_LIMIT_PUBLIC_WINDOW)
        statuses[path] = status

    return {
        "client_ip": client_ip,
        "rate_limit_enabled": settings.RATE_LIMIT_ENABLED,
        "redis_available": redis_client is not None,
        "config": {
            "public_requests": settings.RATE_LIMIT_PUBLIC_REQUESTS,
            "public_window": settings.RATE_LIMIT_PUBLIC_WINDOW,
            "auth_requests": settings.RATE_LIMIT_AUTH_REQUESTS,
            "auth_window": settings.RATE_LIMIT_AUTH_WINDOW,
            "fallback": settings.RATE_LIMIT_FALLBACK,
            "excluded_paths": settings.RATE_LIMIT_EXCLUDE_PATHS,
        },
        "current_status": statuses,
    }


@router.post("/rate-limit/reset", dependencies=[Depends(require_debug)])
async def reset_rate_limit(request: Request, path: str = "/api/v1/auth/login"):
    """
    Reset rate limit for a specific path (for testing).
    Only available in DEBUG mode.
    """
    # Get client IP
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()
    else:
        client_ip = request.headers.get("X-Real-IP") or (
            request.client.host if request.client else "unknown"
        )

    key = get_rate_limit_key("public", client_ip, path)
    redis_client = await get_redis()

    if redis_client:
        await redis_client.delete(key)
        return {"message": f"Rate limit reset for {key}", "backend": "redis"}

    # Memory fallback
    from app.core.rate_limit import _memory_store
    if key in _memory_store:
        del _memory_store[key]
    return {"message": f"Rate limit reset for {key}", "backend": "memory"}
