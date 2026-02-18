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


settings = Settings()
