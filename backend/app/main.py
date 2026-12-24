from fastapi import FastAPI

from app import __version__
from app.api import credit, health
from app.core.errors import register_error_handlers
from app.core.logging import configure_logging
from app.core.settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title=settings.app_name, version=__version__)
    # Unprefixed copy for container health probes; the versioned one is the public API.
    app.include_router(health.router, include_in_schema=False)
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(credit.router, prefix="/api/v1")
    register_error_handlers(app)
    return app


app = create_app()
