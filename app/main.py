from __future__ import annotations

import logging
import time

from fastapi import FastAPI

from app.models import (
    CapabilityRequest,
    ErrorDetail,
    ErrorResponse,
    Meta,
    SuccessResponse,
)
from app.capabilities.registry import get_handler, list_capabilities

# Import capability modules to trigger registration
import app.capabilities.text_summary  # noqa: F401
import app.capabilities.text_translate  # noqa: F401

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-5s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("capability-service")

app = FastAPI(
    title="AI Capability Service",
    version="1.0.0",
    description="Unified model capability invocation service",
)


@app.get("/health")
async def health():
    return {"status": "ok", "capabilities": list_capabilities()}


@app.post("/v1/capabilities/run")
async def run_capability(req: CapabilityRequest) -> SuccessResponse | ErrorResponse:
    start = time.perf_counter()

    handler = get_handler(req.capability)
    if handler is None:
        elapsed = int((time.perf_counter() - start) * 1000)
        logger.warning(
            "request_id=%s capability=%s status=NOT_FOUND elapsed_ms=%d",
            req.request_id, req.capability, elapsed,
        )
        return ErrorResponse(
            error=ErrorDetail(
                code="CAPABILITY_NOT_FOUND",
                message=f"Capability '{req.capability}' is not registered. "
                        f"Available: {list_capabilities()}",
            ),
            meta=Meta(
                request_id=req.request_id,
                capability=req.capability,
                elapsed_ms=elapsed,
            ),
        )

    try:
        data = await handler(req.input)
        elapsed = int((time.perf_counter() - start) * 1000)
        logger.info(
            "request_id=%s capability=%s status=OK elapsed_ms=%d",
            req.request_id, req.capability, elapsed,
        )
        return SuccessResponse(
            data=data,
            meta=Meta(
                request_id=req.request_id,
                capability=req.capability,
                elapsed_ms=elapsed,
            ),
        )
    except ValueError as e:
        elapsed = int((time.perf_counter() - start) * 1000)
        logger.warning(
            "request_id=%s capability=%s status=INVALID_INPUT elapsed_ms=%d error=%s",
            req.request_id, req.capability, elapsed, str(e),
        )
        return ErrorResponse(
            error=ErrorDetail(
                code="INVALID_INPUT",
                message=str(e),
            ),
            meta=Meta(
                request_id=req.request_id,
                capability=req.capability,
                elapsed_ms=elapsed,
            ),
        )
    except Exception as e:
        elapsed = int((time.perf_counter() - start) * 1000)
        logger.error(
            "request_id=%s capability=%s status=INTERNAL_ERROR elapsed_ms=%d error=%s",
            req.request_id, req.capability, elapsed, str(e),
        )
        return ErrorResponse(
            error=ErrorDetail(
                code="INTERNAL_ERROR",
                message="An internal error occurred while processing the request.",
                details={"error_type": type(e).__name__},
            ),
            meta=Meta(
                request_id=req.request_id,
                capability=req.capability,
                elapsed_ms=elapsed,
            ),
        )


if __name__ == "__main__":
    import uvicorn
    from app.config import settings

    uvicorn.run("app.main:app", host=settings.host, port=settings.port, reload=True)
