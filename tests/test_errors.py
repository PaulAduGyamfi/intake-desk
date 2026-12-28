"""What a visitor sees when something fails, checked on a tiny app that always fails."""

import httpx
import pytest
from fastapi import FastAPI
from llmkit import ProviderError

from app.errors import register_error_handlers


async def open_page(error: Exception, query: str = "") -> httpx.Response:
    failing = FastAPI()
    register_error_handlers(failing)

    @failing.get("/")
    def page(number: int = 0) -> None:
        raise error

    transport = httpx.ASGITransport(app=failing, raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.get(f"/{query}")


@pytest.mark.parametrize(
    ("provider_status", "status", "code"),
    [
        (429, 429, "rate_limited"),
        (400, 400, "provider_rejected"),
        (404, 400, "provider_rejected"),
        (422, 400, "provider_rejected"),
        (401, 502, "provider_error"),
        (503, 502, "provider_error"),
        (None, 502, "provider_error"),
    ],
)
async def test_model_errors_become_ours(
    provider_status: int | None, status: int, code: str
) -> None:
    error = ProviderError("boom", status_code=provider_status, body="secret detail")
    response = await open_page(error)
    assert response.status_code == status
    assert response.json()["error"]["code"] == code
    assert "secret detail" not in response.text


async def test_a_crash_doesnt_show_its_details() -> None:
    response = await open_page(RuntimeError("secret detail"))
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert "secret detail" not in response.text


async def test_bad_input_says_which_field() -> None:
    response = await open_page(RuntimeError("never reached"), "?number=x")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert "number" in response.json()["error"]["message"]
