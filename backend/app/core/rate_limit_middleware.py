"""
Rate limiting middleware for FastAPI.
Applies global rate limiting to all routes.
"""
import logging
from typing import Optional, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config import settings
from app.core.redis import get_redis
from app.core.rate_limit import RateLimiter, get_rate_limit_key, RateLimitResult

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Global rate limiting middleware.

    Automatically applies rate limits based on:
    - PUBLIC tier: Uses client IP, stricter limits
    - AUTH tier: Uses user_id from token, limits based on plan
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip if rate limiting disabled
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        # Skip excluded paths
        path = request.url.path
        if self._is_excluded(path):
            return await call_next(request)

        # Get Redis connection
        redis_client = await get_redis()
        limiter = RateLimiter(redis_client)

        # Determine tier and get rate limit result
        result = await self._check_rate_limit(request, limiter)

        # If not allowed, return 429
        if not result.allowed:
            return self._rate_limit_response(result)

        # Process request
        response = await call_next(request)

        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(result.limit)
        response.headers["X-RateLimit-Remaining"] = str(result.remaining)
        response.headers["X-RateLimit-Reset"] = str(result.reset_at)

        return response

    def _is_excluded(self, path: str) -> bool:
        """Check if path is excluded from rate limiting."""
        for excluded in settings.RATE_LIMIT_EXCLUDE_PATHS:
            if path.startswith(excluded):
                return True
        return False

    async def _check_rate_limit(
        self,
        request: Request,
        limiter: RateLimiter,
    ) -> RateLimitResult:
        """
        Check rate limit for request.
        Determines tier based on Authorization header.
        """
        path = request.url.path
        auth_header = request.headers.get("Authorization", "")

        # Check if authenticated
        if auth_header.startswith("Bearer "):
            # AUTH tier - try to get user_id
            user_id = await self._get_user_id(request, auth_header)
            if user_id:
                # Get user's plan limit or default
                limit = await self._get_user_limit(request, user_id)
                key = get_rate_limit_key("auth", str(user_id), path)
                return await limiter.check(
                    key=key,
                    limit=limit,
                    window=settings.RATE_LIMIT_AUTH_WINDOW,
                )

        # PUBLIC tier - use IP
        client_ip = self._get_client_ip(request)
        key = get_rate_limit_key("public", client_ip, path)
        return await limiter.check(
            key=key,
            limit=settings.RATE_LIMIT_PUBLIC_REQUESTS,
            window=settings.RATE_LIMIT_PUBLIC_WINDOW,
        )

    async def _get_user_id(self, request: Request, auth_header: str) -> Optional[int]:
        """Extract user_id from JWT token."""
        try:
            from jose import jwt, JWTError
            token = auth_header.replace("Bearer ", "")
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM],
            )
            user_id = payload.get("sub")
            return int(user_id) if user_id else None
        except (JWTError, ValueError):
            return None

    async def _get_user_limit(self, request: Request, user_id: int) -> int:
        """
        Get rate limit for user based on their plan.
        Returns default auth limit if no plan or plan has no custom limit.
        """
        # Try to get user's plan limit from DB
        # For efficiency, we could cache this
        try:
            from app.database import SessionLocal
            from app.models.user import User

            db = SessionLocal()
            try:
                user = db.query(User).filter(User.id == user_id).first()
                if user and user.plan and user.plan.limits:
                    plan_limit = user.plan.limits.get("rate_limit_per_minute")
                    if plan_limit:
                        return int(plan_limit)
            finally:
                db.close()
        except Exception as e:
            logger.warning("Error getting user plan limit: %s", str(e))

        return settings.RATE_LIMIT_AUTH_REQUESTS

    def _get_client_ip(self, request: Request) -> str:
        """Get client IP, handling proxies."""
        # Check X-Forwarded-For header (for proxies/load balancers)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        # Check X-Real-IP
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        # Fallback to direct client
        return request.client.host if request.client else "unknown"

    def _rate_limit_response(self, result: RateLimitResult) -> JSONResponse:
        """Create 429 response."""
        retry_after = result.retry_after or 60
        return JSONResponse(
            status_code=429,
            content={
                "detail": f"Rate limit exceeded. Retry after {retry_after} seconds.",
                "retry_after": retry_after,
            },
            headers={
                "Retry-After": str(retry_after),
                "X-RateLimit-Limit": str(result.limit),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(result.reset_at),
            },
        )
