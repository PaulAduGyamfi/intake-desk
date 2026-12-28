import httpx
import pytest

from app.main import app


async def test_healthz(client: httpx.AsyncClient) -> None:
    response = await client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_errors_share_one_format(client: httpx.AsyncClient) -> None:
    response = await client.get("/nothing-here", headers={"X-Request-ID": "req-1"})
    assert response.status_code == 404
    assert response.headers["X-Request-ID"] == "req-1"
    assert response.json() == {
        "error": {"code": "not_found", "message": "Not Found", "request_id": "req-1"}
    }


async def test_starts_without_a_model_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """The page shows saved results, so the online copy doesn't need a key."""
    for name in ("LLMKIT_PROVIDER_API_KEY", "LLMKIT_BASE_URL", "OTEL_EXPORTER_OTLP_ENDPOINT"):
        monkeypatch.delenv(name, raising=False)
    async with app.router.lifespan_context(app):
        pass
