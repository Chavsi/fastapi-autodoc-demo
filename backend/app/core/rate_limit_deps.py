"""
Rate limiting dependencies for FastAPI.
Use for endpoint-specific rate limits that override the global middleware.
"""
import logging
from typing import Literal, Optional

from fastapi import Request, Depends

from app.config import settings
from app.core.redis import get_redis
from app.core.rate_limit import RateLimiter, get_rate_limit_key
from app.core.exceptions import RateLimitExceededException

logger = logging.getLogger(__name__)


class RateLimitDep:
    """
    Dependency for custom rate limits on specific endpoints.

    Usage:
        @router.post("/login")
        async def login(
            _: None = Depends(RateLimitDep(requests=5, window=60)),
        ):
            ...
    """

    def __init__(
        self,
        requests: Optional[int] = None,
        window: Optional[int] = None,
        tier: Literal["public", "auth"] = "public",
    ):
        """
        Args:
            requests: Max requests in window (defaults to tier default)
            window: Window in seconds (defaults to tier default)
            tier: "public" (by IP) or "auth" (by user_id)
        """
        self.requests = requests
        self.window = window
        self.tier = tier

    async def __call__(self, request: Request) -> None:
        if not settings.RATE_LIMIT_ENABLED:
            return

        # Get limits
        if self.tier == "public":
            limit = self.requests or settings.RATE_LIMIT_PUBLIC_REQUESTS
            window = self.window or settings.RATE_LIMIT_PUBLIC_WINDOW
            identifier = self._get_client_ip(request)
        else:
            limit = self.requests or settings.RATE_LIMIT_AUTH_REQUESTS
            window = self.window or settings.RATE_LIMIT_AUTH_WINDOW
            identifier = await self._get_user_id(request) or self._get_client_ip(request)

        # Build key with custom suffix to differentiate from global
        path = request.url.path
        key = f"{get_rate_limit_key(self.tier, identifier, path)}:custom"

        # Check rate limit
        redis_client = await get_redis()
        limiter = RateLimiter(redis_client)
        result = await limiter.check(key, limit, window)

        if not result.allowed:
            raise RateLimitExceededException(retry_after=result.retry_after or 60)

        # Store result in request state for headers
        request.state.rate_limit_result = result

    def _get_client_ip(self, request: Request) -> str:
        """Get client IP."""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        return request.client.host if request.client else "unknown"

    async def _get_user_id(self, request: Request) -> Optional[str]:
        """Extract user_id from JWT."""
        try:
            from jose import jwt, JWTError
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return None
            token = auth_header.replace("Bearer ", "")
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return str(payload.get("sub"))
        except (JWTError, ValueError):
            return None


# Convenience instances for common use cases
rate_limit_strict = RateLimitDep(requests=5, window=60, tier="public")
rate_limit_login = RateLimitDep(requests=5, window=60, tier="public")
rate_limit_register = RateLimitDep(requests=3, window=60, tier="public")


def rate_limit(
    requests: Optional[int] = None,
    window: Optional[int] = None,
    tier: Literal["public", "auth"] = "public",
):
    """
    Factory for rate limit dependency.

    Usage:
        @router.post("/login")
        async def login(_: None = Depends(rate_limit(requests=5, window=60))):
            ...
    """
    return RateLimitDep(requests=requests, window=window, tier=tier)
