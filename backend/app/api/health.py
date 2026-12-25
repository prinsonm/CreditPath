from typing import Annotated

from fastapi import APIRouter, Depends

from app import __version__
from app.core.settings import Settings, get_settings
from app.db.session import get_engine
from app.schemas.health import HealthResponse
from app.services import health as health_service

router = APIRouter(tags=["health"])


@router.get("/health")
def get_health(settings: Annotated[Settings, Depends(get_settings)]) -> HealthResponse:
    """Liveness plus dependency status. Always 200 so the API counts as alive when degraded."""
    if settings.demo_mode:
        return HealthResponse(status="ok", mode="demo", version=__version__, dependencies={})

    database = health_service.check_database(get_engine())
    broker, worker = health_service.check_broker_and_worker(
        settings.rabbitmq_url, settings.reminders_queue
    )
    dependencies = {"database": database, "broker": broker, "worker": worker}
    all_ok = all(dep.ok for dep in dependencies.values())
    return HealthResponse(
        status="ok" if all_ok else "degraded",
        mode="full",
        version=__version__,
        dependencies=dependencies,
    )
