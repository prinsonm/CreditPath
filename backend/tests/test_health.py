import pytest
from fastapi.testclient import TestClient

from app.core.settings import Settings, get_settings
from app.main import app
from app.schemas.health import DependencyStatus
from app.services import health as health_service

UP = DependencyStatus(ok=True, detail="connected")
DOWN = DependencyStatus(ok=False, detail="unreachable")


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def _stub(
    monkeypatch: pytest.MonkeyPatch,
    database: DependencyStatus,
    broker: DependencyStatus,
    worker: DependencyStatus,
) -> None:
    monkeypatch.setattr(health_service, "check_database", lambda _engine: database)
    monkeypatch.setattr(
        health_service, "check_broker_and_worker", lambda _url, _queue: (broker, worker)
    )


@pytest.mark.parametrize("path", ["/health", "/api/v1/health"])
def test_health_ok_when_all_dependencies_up(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, path: str
) -> None:
    _stub(monkeypatch, UP, UP, UP)

    response = client.get(path)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["mode"] == "full"
    assert set(body["dependencies"]) == {"database", "broker", "worker"}


def test_health_degraded_but_alive_when_a_dependency_is_down(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _stub(monkeypatch, UP, DOWN, DOWN)

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "degraded"
    assert body["dependencies"]["broker"] == {"ok": False, "detail": "unreachable"}


def test_demo_mode_is_ok_without_probing_dependencies(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*_args: object) -> None:
        raise AssertionError("demo mode must not probe dependencies")

    monkeypatch.setattr(health_service, "check_database", fail)
    monkeypatch.setattr(health_service, "check_broker_and_worker", fail)
    app.dependency_overrides[get_settings] = lambda: Settings(demo_mode=True)
    try:
        response = client.get("/health")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "mode": "demo",
        "version": response.json()["version"],
        "dependencies": {},
    }


def test_unprefixed_health_is_hidden_from_openapi(client: TestClient) -> None:
    paths = client.get("/openapi.json").json()["paths"]

    assert "/api/v1/health" in paths
    assert "/health" not in paths
