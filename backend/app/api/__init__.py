# backend/app/api/__init__.py
from fastapi import APIRouter
from app.api import (
    auth,
    cases,
    judges,
    lawyers,
    analytics,
    anomalies,
    predictions,
    search,
    translator,
    export,
    websocket,
    alerts,
)

api_router = APIRouter()

# Core modules
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(cases.router, prefix="/cases", tags=["cases"])
api_router.include_router(judges.router, prefix="/judges", tags=["judges"])
api_router.include_router(lawyers.router, prefix="/lawyers", tags=["lawyers"])

# Analytics & intelligence
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(anomalies.router, prefix="/anomalies", tags=["anomalies"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])

# Utilities
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(translator.router, prefix="/translate", tags=["translation"])
api_router.include_router(export.router, prefix="/export", tags=["export"])

# Realtime & alerts
api_router.include_router(websocket.router, prefix="/ws", tags=["websocket"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["lawyer_alerts"])

__all__ = [
    "api_router",
    "auth",
    "cases",
    "judges",
    "lawyers",
    "analytics",
    "anomalies",
    "predictions",
    "search",
    "translator",
    "export",
    "websocket",
    "alerts",
]
