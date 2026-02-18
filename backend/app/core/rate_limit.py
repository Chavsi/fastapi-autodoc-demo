"""
Rate limiter with Redis backend and memory fallback.
Uses sliding window counter algorithm.
"""
import time
import logging
from typing import Optional, Dict, Literal
from dataclasses import dataclass
from collections import defaultdict

from redis.asyncio import Redis

from app.config import settings

logger = logging.getLogger(__name__)

# In-memory fallback storage
_memory_store: Dict[str, list] = defaultdict(list)


@dataclass
class RateLimitResult:
    """Result of a rate limit check."""
    allowed: bool
    limit: int
    remaining: int
    reset_at: int  # Unix timestamp
    retry_after: Optional[int] = None  # Seconds until reset (only if blocked)


class RateLimiter:
    """
    Rate limiter using sliding window counter.
    Supports Redis backend with in-memory fallback.
    """

    def __init__(self, redis_client: Optional[Redis] = None):
        self.redis = redis_client

    async def check(
        self,
        key: str,
        limit: int,
        window: int,
    ) -> RateLimitResult:
        """
        Check if request is allowed under rate limit.

        Args:
            key: Unique identifier (e.g., "rate:public:192.168.1.1:/login")
            limit: Max requests allowed in window
            window: Time window in seconds

        Returns:
            RateLimitResult with allowed status and metadata
        """
        now = time.time()
        reset_at = int(now + window)

        if self.redis:
            return await self._check_redis(key, limit, window, now, reset_at)
        elif settings.RATE_LIMIT_FALLBACK == "memory":
            return self._check_memory(key, limit, window, now, reset_at)
        else:
            # Fallback: allow all requests
            return RateLimitResult(
                allowed=True,
                limit=limit,
                remaining=limit,
                reset_at=reset_at,
            )

    async def _check_redis(
        self,
        key: str,
        limit: int,
        window: int,
        now: float,
        reset_at: int,
    ) -> RateLimitResult:
        """Check rate limit using Redis sorted set (sliding window)."""
        try:
            window_start = now - window
            request_id = f"{now}"

            pipe = self.redis.pipeline()
            # Remove old entries outside window
            pipe.zremrangebyscore(key, 0, window_start)
            # Add current request
            pipe.zadd(key, {request_id: now})
            # Count requests in window
            pipe.zcard(key)
            # Set TTL for cleanup
            pipe.expire(key, window + 1)

            results = await pipe.execute()
            count = results[2]

            remaining = max(0, limit - count)
            allowed = count <= limit

            result = RateLimitResult(
                allowed=allowed,
                limit=limit,
                remaining=remaining if allowed else 0,
                reset_at=reset_at,
            )

            if not allowed:
                # Calculate retry_after based on oldest entry
                oldest = await self.redis.zrange(key, 0, 0, withscores=True)
                if oldest:
                    oldest_time = oldest[0][1]
                    result.retry_after = int((oldest_time + window) - now) + 1

            return result

        except Exception as e:
            logger.error("Redis rate limit error: %s", str(e))
            # Fallback to memory on error
            if settings.RATE_LIMIT_FALLBACK == "memory":
                return self._check_memory(key, limit, window, now, reset_at)
            return RateLimitResult(
                allowed=True,
                limit=limit,
                remaining=limit,
                reset_at=reset_at,
            )

    def _check_memory(
        self,
        key: str,
        limit: int,
        window: int,
        now: float,
        reset_at: int,
    ) -> RateLimitResult:
        """Check rate limit using in-memory storage (fallback)."""
        global _memory_store

        window_start = now - window

        # Clean old entries
        _memory_store[key] = [t for t in _memory_store[key] if t > window_start]

        # Add current request
        _memory_store[key].append(now)

        count = len(_memory_store[key])
        remaining = max(0, limit - count)
        allowed = count <= limit

        result = RateLimitResult(
            allowed=allowed,
            limit=limit,
            remaining=remaining if allowed else 0,
            reset_at=reset_at,
        )

        if not allowed and _memory_store[key]:
            oldest_time = min(_memory_store[key])
            result.retry_after = int((oldest_time + window) - now) + 1

        return result

    async def get_status(self, key: str, window: int) -> Dict:
        """Get current rate limit status for a key."""
        now = time.time()
        window_start = now - window

        if self.redis:
            try:
                count = await self.redis.zcount(key, window_start, now)
                ttl = await self.redis.ttl(key)
                return {
                    "key": key,
                    "count": count,
                    "ttl": ttl,
                    "backend": "redis",
                }
            except Exception:
                pass

        # Memory fallback
        if key in _memory_store:
            entries = [t for t in _memory_store[key] if t > window_start]
            return {
                "key": key,
                "count": len(entries),
                "ttl": window,
                "backend": "memory",
            }

        return {
            "key": key,
            "count": 0,
            "ttl": 0,
            "backend": "none",
        }


def get_rate_limit_key(
    tier: Literal["public", "auth"],
    identifier: str,
    endpoint: str,
) -> str:
    """
    Build rate limit key.

    Examples:
        rate:public:192.168.1.1:/api/v1/auth/login
        rate:auth:42:/api/v1/devices
    """
    return f"rate:{tier}:{identifier}:{endpoint}"


def clear_memory_store():
    """Clear in-memory store (for testing)."""
    global _memory_store
    _memory_store.clear()
