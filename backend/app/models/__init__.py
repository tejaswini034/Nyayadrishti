# backend/app/models/__init__.py
from .database_models import (
    User,
    Case,
    Hearing,
    Judge,
    CaseJudge,
    JudgePerformance,
    Lawyer,
    CaseLawyer,
    LawyerPerformance,
)

from .schemas import (
    UserRole,
    CaseStatus,
    CaseStage,
    ReopenedStatus,
    ReopeningGrounds,
    Token,
    UserLogin,
    PasswordChange,
    UserResponse,
    CaseBase,
    CaseResponse,
    CaseDetailResponse,
    AnalyticsRequest,
    FunnelStage,
    CaseFunnelResponse,
    PerformanceMetrics,
    JudgeResponse,
    LawyerResponse,
    PredictionRequest,
    PredictionResponse,
    Anomaly,
    AnomalyDetectionResponse,
)

__all__ = [
    # Database models
    "User",
    "Case",
    "Hearing",
    "Judge",
    "CaseJudge",
    "JudgePerformance",
    "Lawyer",
    "CaseLawyer",
    "LawyerPerformance",

    # Enums
    "UserRole",
    "CaseStatus",
    "CaseStage",
    "ReopenedStatus",
    "ReopeningGrounds",

    # Auth & user schemas
    "Token",
    "UserLogin",
    "PasswordChange",
    "UserResponse",

    # Case schemas
    "CaseBase",
    "CaseResponse",
    "CaseDetailResponse",

    # Analytics schemas
    "AnalyticsRequest",
    "FunnelStage",
    "CaseFunnelResponse",
    "PerformanceMetrics",

    # Judge / Lawyer schemas
    "JudgeResponse",
    "LawyerResponse",

    # Prediction & anomaly schemas
    "PredictionRequest",
    "PredictionResponse",
    "Anomaly",
    "AnomalyDetectionResponse",
]
