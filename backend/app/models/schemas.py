# backend/app/models/schemas.py
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum

class UserRole(str, Enum):
    JUDGE = "judge"
    LAWYER = "lawyer"
    ADMIN = "admin"

class CaseStatus(str, Enum):
    PENDING = "Pending"
    DISPOSED = "Disposed"

class CaseStage(str, Enum):
    ADMISSION = "Admission"
    EVIDENCE = "Evidence"
    ARGUMENTS = "Arguments"
    JUDGMENT = "Judgment"
    ORDERS = "Orders/Judgement"

class ReopenedStatus(str, Enum):
    ORIGINAL = "ORIGINAL"
    REOPENED = "REOPENED"
    CLOSED_AFTER_REOPENING = "CLOSED_AFTER_REOPENING"

class ReopeningGrounds(str, Enum):
    APPEAL = "APPEAL"
    REVIEW_PETITION = "REVIEW_PETITION"
    NEW_EVIDENCE = "NEW_EVIDENCE"
    PROCEDURAL_ERROR = "PROCEDURAL_ERROR"
    FRAUD = "FRAUD"
    MATERIAL_MISTAKE = "MATERIAL_MISTAKE"

# Authentication schemas
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_role: str
    user_name: str
    is_first_login: bool = False

class UserLogin(BaseModel):
    username: str
    password: str
    role: UserRole

class PasswordChange(BaseModel):
    current_password: str
    new_password: str

class UserResponse(BaseModel):
    username: str
    role: str
    name: str
    is_first_login: bool

# Case schemas
class CaseBase(BaseModel):
    cnr_number: str
    case_number: Optional[str] = None
    case_type: Optional[str] = None
    current_status: Optional[str] = None
    current_stage: Optional[str] = None
    date_filed: Optional[str] = None
    decision_date: Optional[str] = None
    disposal_days: Optional[float] = None
    days_pending: Optional[int] = None
    urgency_score: Optional[int] = None
    next_hearing_date: Optional[str] = None
    assigned_judge_name: Optional[str] = None
    court_name: Optional[str] = None

class CaseResponse(CaseBase):
    class Config:
        from_attributes = True

class CaseDetailResponse(BaseModel):
    case_info: CaseResponse
    hearings: List[Dict[str, Any]]
    similar_cases: List[CaseResponse]

# Analytics schemas
class AnalyticsRequest(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    court: Optional[str] = None
    case_type: Optional[str] = None
    judge: Optional[str] = None

class FunnelStage(BaseModel):
    stage: str
    count: int
    percentage: float
    avg_days_in_stage: float

class CaseFunnelResponse(BaseModel):
    stages: List[FunnelStage]
    total_cases: int
    bottlenecks: List[Dict[str, Any]]
    year_comparison: Optional[Dict[str, Any]] = None

class PerformanceMetrics(BaseModel):
    clearance_rate: float
    pending_cases: int
    avg_disposal_days: float
    monthly_trend: List[Dict[str, Any]]
    efficiency_score: float

# Judge schemas
class JudgeResponse(BaseModel):
    name: str
    court: Optional[str] = None
    specialization: Optional[str] = None
    clearance_rate: Optional[float] = None
    pending_cases: Optional[int] = None
    efficiency_score: Optional[float] = None
    cases_today: Optional[int] = None

# Lawyer schemas
class LawyerResponse(BaseModel):
    name: str
    practice_areas: List[str]
    years_experience: Optional[int] = None
    active_cases: Optional[int] = None
    success_rate: Optional[float] = None

# Prediction schemas
class PredictionRequest(BaseModel):
    case_type: str
    current_stage: str
    days_pending: int
    urgency_score: int
    judge_experience: int
    previous_hearings: int

class PredictionResponse(BaseModel):
    predicted_disposal_days: float
    confidence: float
    feature_importance: Dict[str, float]
    recommendations: List[str]

# Anomaly schemas
class Anomaly(BaseModel):
    type: str
    description: str
    severity: str
    cases: List[str]
    recommendation: str
    confidence: float

class AnomalyDetectionResponse(BaseModel):
    total_anomalies: int
    sensitivity_level: float
    anomalies: List[Anomaly]
    summary: Dict[str, int]