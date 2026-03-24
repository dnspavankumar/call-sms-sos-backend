from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.models.schemas import ErrorResponse
from app.routes.call import router as call_router
from app.routes.sms import router as sms_router
from app.routes.sos import router as sos_router


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


app = FastAPI(
    title="Medical Emergency Backend",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

app.include_router(sms_router)
app.include_router(call_router)
app.include_router(sos_router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    _ = request
    response = ErrorResponse(error="Validation error")
    return JSONResponse(
        status_code=422,
        content={
            **response.model_dump(),
            "details": exc.errors(),
        },
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException,
) -> JSONResponse:
    _ = request
    response = ErrorResponse(error=str(exc.detail))
    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump(),
    )


@app.exception_handler(RuntimeError)
async def runtime_exception_handler(
    request: Request,
    exc: RuntimeError,
) -> JSONResponse:
    _ = request
    response = ErrorResponse(error=str(exc))
    return JSONResponse(
        status_code=500,
        content=response.model_dump(),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    _ = request
    logging.getLogger(__name__).exception("Unhandled error", exc_info=exc)
    response = ErrorResponse(error="Internal server error")
    return JSONResponse(
        status_code=500,
        content=response.model_dump(),
    )
