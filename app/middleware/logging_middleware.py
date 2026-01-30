import json
import time
import uuid
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("app.middleware.access")


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        # Skip noisy endpoints
        if request.url.path in ["/health", "/", "/favicon.ico"]:
            return await call_next(request)

        # 1. Start timer and generate Request ID
        start_time = time.time()
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))

        request_body: str | None = None
        # 🔐 Only log body when explicitly enabled AND it's a mutation request
        if settings.enable_request_body_logging and request.method in [
            "POST",
            "PUT",
            "PATCH",
        ]:
            try:
                body_bytes = await request.body()
                if body_bytes:  # Avoid decoding empty bytes
                    request_body = body_bytes.decode("utf-8")

                    # Re-inject body for downstream handlers (Pydantic models)
                    async def receive() -> dict[str, Any]:
                        return {"type": "http.request", "body": body_bytes}

                    request._receive = receive
            except Exception:
                request_body = "<failed_to_read_body>"

        # 2. Process Request
        response: Response = await call_next(request)

        # 3. Calculate metrics
        process_time = (time.time() - start_time) * 1000

        log_dict: dict[str, Any] = {
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": round(process_time, 2),
            "client_ip": request.client.host if request.client else "unknown",
        }

        if settings.enable_request_body_logging and request_body:
            log_dict["request_body"] = _safe_json(request_body)

        # Standardized log output
        logger.info("access_log=%s", json.dumps(log_dict))

        # 4. Final response headers
        response.headers["X-Process-Time"] = f"{process_time:.2f}"
        response.headers["X-Request-ID"] = request_id

        return response


# Fixed: Added return type annotation Any | None
def _safe_json(value: str | None) -> Any | None:
    if not value or not value.strip():
        return None
    try:
        return json.loads(value)
    except Exception:
        return value
