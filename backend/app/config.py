"""
Configuración centralizada de la aplicación.
SSOT: Todos los settings van aquí, nunca hardcodear en otros archivos.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import computed_field
from typing import List


class Settings(BaseSettings):
    """Configuración de la aplicación usando pydantic-settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ==================== General ====================
    PROJECT_NAME: str = "AssetKit API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "API para gestión de activos"
    DEBUG: bool = True

    # ==================== API ====================
    API_V1_PREFIX: str = "/api/v1"

    # ==================== Database ====================
    DATABASE_URL: str = "sqlite:///./assetkit.db"
    # PROD: DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/db

    # ==================== Security ====================
    # IMPORTANTE: Cambiar en producción via .env
    SECRET_KEY: str = "dev-secret-key-cambiar-en-prod"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 días
    ALGORITHM: str = "HS256"

    # ==================== CORS ====================
    # En .env: CORS_ORIGINS_STR=http://localhost:3000,http://127.0.0.1:3000
    CORS_ORIGINS_STR: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000"

    @computed_field
    @property
    def CORS_ORIGINS(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.CORS_ORIGINS_STR.split(",") if origin.strip()]

    # ==================== Pagination ====================
    DEFAULT_PAGE_SIZE: int = 100
    MAX_PAGE_SIZE: int = 1000

    # ==================== Export ====================
    EXPORT_MAX_RECORDS: int = 10000

    # ==================== Redis ====================
    REDIS_URL: str = "redis://localhost:6379/0"

    # ==================== Rate Limiting ====================
    RATE_LIMIT_ENABLED: bool = True
    # Public tier (sin auth) - por IP
    RATE_LIMIT_PUBLIC_REQUESTS: int = 20
    RATE_LIMIT_PUBLIC_WINDOW: int = 60  # seconds
    # Auth tier (con token) - por user_id
    RATE_LIMIT_AUTH_REQUESTS: int = 100
    RATE_LIMIT_AUTH_WINDOW: int = 60  # seconds
    # Fallback cuando Redis no disponible: "allow" | "memory"
    RATE_LIMIT_FALLBACK: str = "memory"
    # Paths excluidos de rate limit (health checks, etc)
    RATE_LIMIT_EXCLUDE_PATHS_STR: str = "/health,/docs,/redoc,/openapi.json"

    @computed_field
    @property
    def RATE_LIMIT_EXCLUDE_PATHS(self) -> List[str]:
        """Parse excluded paths from comma-separated string."""
        return [p.strip() for p in self.RATE_LIMIT_EXCLUDE_PATHS_STR.split(",") if p.strip()]


settings = Settings()
