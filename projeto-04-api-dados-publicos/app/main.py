from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.logging_setup import setup_logging
from app.config import settings

setup_logging(settings.log_level)

app = FastAPI(
    title="Public Data API — Portfolio",
    description="REST API over public country data ingested from REST Countries (no auth).",
    version="1.0.0",
)
app.include_router(router, prefix="/api/v1")


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):  # noqa: ARG001
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/", tags=["ops"])
def root():
    return {
        "service": "projeto-04-api-dados-publicos",
        "docs": "/docs",
        "health": "/api/v1/health",
    }