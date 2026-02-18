"""Middleware personalizados."""
import time
import logging
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware para logging de requests."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.perf_counter()

        # Procesar request
        response = await call_next(request)

        # Calcular tiempo
        process_time = time.perf_counter() - start_time
        process_time_ms = round(process_time * 1000, 2)

        # Log
        logger.info(
            "%s %s - %s - %.2fms",
            request.method,
            request.url.path,
            response.status_code,
            process_time_ms,
        )

        # Header con tiempo de proceso
        response.headers["X-Process-Time"] = str(process_time_ms)

        return response
