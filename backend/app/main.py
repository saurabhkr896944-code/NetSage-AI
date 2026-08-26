from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.v1.router import api_router
from app.core.config import get_settings


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="AI-powered network troubleshooting and diagnosis platform",
    version=settings.app_version,
)

app.include_router(health_router)
app.include_router(api_router)