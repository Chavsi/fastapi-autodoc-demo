"""
Redis connection singleton.
Handles connection pooling and graceful fallback.
"""
import logging
from typing import Optional
from contextlib import asynccontextmanager

import redis.asyncio as redis
from redis.asyncio import Redis

from app.config import settings

logger = logging.getLogger(__name__)

# Global connection pool
_redis_pool: Optional[Redis] = None


async def get_redis() -> Optional[Redis]:
    """
    Get Redis connection from pool.
    Returns None if Redis is unavailable.
    """
    global _redis_pool

    if not settings.RATE_LIMIT_ENABLED:
        return None

    if _redis_pool is None:
        try:
            _redis_pool = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
            # Test connection
            await _redis_pool.ping()
            logger.info("Redis connection established: %s", settings.REDIS_URL)
        except Exception as e:
            logger.warning("Redis unavailable: %s. Using fallback.", str(e))
            _redis_pool = None
            return None

    try:
        await _redis_pool.ping()
        return _redis_pool
    except Exception as e:
        logger.warning("Redis connection lost: %s", str(e))
        _redis_pool = None
        return None


async def close_redis():
    """Close Redis connection pool."""
    global _redis_pool
    if _redis_pool:
        await _redis_pool.close()
        _redis_pool = None
        logger.info("Redis connection closed")


@asynccontextmanager
async def redis_lifespan():
    """Lifespan context manager for Redis connection."""
    yield
    await close_redis()
