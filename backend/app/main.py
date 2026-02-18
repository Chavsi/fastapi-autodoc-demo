from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.core.middleware import LoggingMiddleware
from app.api.router import api_router
from app.api.public import public_router
from app.api.pages import router as pages_router
from app.database import engine, Base

# Path al frontend static files (relativo a backend/)
STATIC_DIR = Path(__file__).parent.parent.parent / "frontend" / "static"


def create_app() -> FastAPI:
    """Factory para crear la aplicación FastAPI."""
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description=settings.DESCRIPTION,
        openapi_url=f"{settings.API_V1_PREFIX}/openapi.json" if settings.DEBUG else None,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Logging (solo en debug)
    if settings.DEBUG:
        app.add_middleware(LoggingMiddleware)

    # API Routers
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)
    app.include_router(public_router, prefix="/api")  # Endpoints públicos sin auth

    # Frontend pages (Jinja2)
    app.include_router(pages_router)

    # Health check
    @app.get("/health")
    def health():
        return {"status": "ok", "version": settings.VERSION}

    # Montar archivos estáticos del frontend
    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    # Crear tablas (solo dev, en prod usar Alembic)
    if settings.DEBUG:
        Base.metadata.create_all(bind=engine)

    return app


app = create_app()
