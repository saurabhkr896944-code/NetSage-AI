from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.middleware.request_id import RequestIDMiddleware


settings = get_settings()

configure_logging()


app = FastAPI(
    title=settings.app_name,
    description=(
        "NetSage AI is an AI-powered network troubleshooting "
        "and diagnosis platform. It combines deterministic "
        "network rules, collected evidence, and AI-assisted "
        "reasoning to produce explainable diagnoses and "
        "recommended remediation actions."
    ),
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


app.add_middleware(RequestIDMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-Request-ID"],
)


app.include_router(
    health_router,
)

app.include_router(
    api_router,
    prefix="/api/v1",
)