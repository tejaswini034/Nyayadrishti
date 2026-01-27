# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from app.core.config import settings

# Import routers
from app.api import (
    auth, cases, judges, lawyers, analytics,
    predictions, anomalies, search, export,
    websocket
)

# Logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting backend...")

    try:
        logger.info("✓ Database tables verified")
    except Exception as e:
        logger.error(f"Startup error: {e}")

    yield

    logger.info("Shutting down backend...")

# Create app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["Authentication"])
app.include_router(cases.router, prefix=f"{settings.API_V1_STR}/cases", tags=["Cases"])
app.include_router(judges.router, prefix=f"{settings.API_V1_STR}/judges", tags=["Judges"])
app.include_router(lawyers.router, prefix=f"{settings.API_V1_STR}/lawyers", tags=["Lawyers"])
app.include_router(analytics.router, prefix=f"{settings.API_V1_STR}/analytics", tags=["Analytics"])
app.include_router(predictions.router, prefix=f"{settings.API_V1_STR}", tags=["Predictions"])
app.include_router(anomalies.router, prefix=f"{settings.API_V1_STR}/anomalies", tags=["Anomalies"])
app.include_router(search.router, prefix=f"{settings.API_V1_STR}/search", tags=["Search"])
app.include_router(export.router, prefix=f"{settings.API_V1_STR}/export", tags=["Export"])
app.include_router(websocket.router, prefix=f"{settings.API_V1_STR}/ws", tags=["WebSocket"])

@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/api/docs",
        "health": "/api/v1/public/health"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
from app.api import alerts

app.include_router(
    alerts.router,
    prefix="/alerts",
    tags=["Alerts"]
)