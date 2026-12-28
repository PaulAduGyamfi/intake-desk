import logging
import time
import uuid
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from llmkit import configure, request_id

from app.errors import register_error_handlers
from app.telemetry import export_logs

log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    configure()
    with export_logs():
        log.info("startup", extra={"ctx": {"service": "app"}})
        yield


app = FastAPI(lifespan=lifespan)
register_error_handlers(app)


@app.middleware("http")
async def add_request_id(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    rid = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request_id.set(rid)
    started = time.perf_counter()
    response = await call_next(request)
    log.info(
        "request",
        extra={
            "ctx": {
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
            }
        },
    )
    response.headers["X-Request-ID"] = rid
    return response


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok"}
