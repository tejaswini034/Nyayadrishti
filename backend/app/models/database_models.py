# backend/app/models/database_models.py

from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime,
    Float, Text, JSON, ForeignKey, Index
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime, timezone

Base = declarative_base()


class User(Base):
    """Authentication & authorization table."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # admin / judge / lawyer
    name = Column(String(200), nullable=False)
    email = Column(String(255))
    is_first_login = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    
    # Additional fields for judges/lawyers
    court = Column(String(255))
    court_hall = Column(String(100))
    specialization = Column(String(255))
    practice_areas = Column(Text)
    years_experience = Column(Integer)
    firm_name = Column(String(255))
    
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class Case(Base):
    """Case-level data - mirrors cases_cleaned.csv."""
    __tablename__ = "cases"

    __table_args__ = (
        Index("idx_case_cnr", "cnr_number"),
        Index("idx_case_status", "current_status"),
        Index("idx_case_stage", "current_stage"),
    )

    id = Column(Integer, primary_key=True)
    cnr_number = Column(String(50), unique=True, nullable=False)
    case_number = Column(String(50))
    combined_case_number = Column(String(100))
    case_type = Column(String(100))
    court_name = Column(String(255))
    court_number = Column(String(50))
    name_of_high_court = Column(String(255))
    sync_date = Column(DateTime)
    
    # Status and dates
    current_status = Column(String(50), nullable=False)
    current_stage = Column(String(100))
    date_filed = Column(DateTime)
    decision_date = Column(DateTime)
    next_hearing_date = Column(DateTime)
    
    # Metrics
    disposal_days = Column(Float)
    days_pending = Column(Integer)
    urgency_score = Column(Integer)
    
    # Judge information
    assigned_judge_id = Column(String(50))
    assigned_judge_name = Column(String(200))
    
    # Disposal details
    nature_of_disposal = Column(String(255))
    nature_of_disposal_outcome = Column(String(255))
    nature_of_disposal_binary = Column(String(50))
    
    # Legal metadata
    under_acts = Column(Text)
    under_sections = Column(Text)
    
    # Years
    filing_year = Column(Integer)
    disposal_year = Column(Integer)
    
    # Reopening logic
    reopened_status = Column(String(50))
    reopened_date = Column(DateTime)
    reopening_grounds = Column(String(255))
    original_disposal_date = Column(DateTime)
    reopening_petition_number = Column(String(100))
    reviewing_judge = Column(String(200))
    
    # Metadata and timestamps
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class Hearing(Base):
    """Event-level table - one row per hearing."""
    __tablename__ = "hearings"

    __table_args__ = (
        Index("idx_hearing_cnr", "cnr_number"),
    )

    id = Column(Integer, primary_key=True)
    cnr_number = Column(String(50), nullable=False)
    hearing_id = Column(String(100))
    business_on_date = Column(DateTime)
    previous_hearing_date = Column(DateTime)
    purpose_of_hearing = Column(String(500))
    stage = Column(String(100))
    
    # Lawyers
    petitioner_advocate = Column(String(255))
    respondent_advocate = Column(String(255))
    
    # Judges
    before_honourable_judge_one = Column(String(200))
    before_honourable_judge_two = Column(String(200))
    before_honourable_judge_three = Column(String(200))
    
    # Court metadata
    court_name = Column(String(255))
    court_type = Column(String(50))
    court_state = Column(String(100))
    court_hall_number = Column(String(50))
    sync_date = Column(DateTime)
    parsing_year = Column(Integer)
    
    # Metadata and timestamps
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class Judge(Base):
    """One row per real judge."""
    __tablename__ = "judges"

    id = Column(Integer, primary_key=True)
    judge_code = Column(String(20), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    normalized_name = Column(String(200), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class Lawyer(Base):
    """One row per real lawyer."""
    __tablename__ = "lawyers"

    id = Column(Integer, primary_key=True)
    lawyer_code = Column(String(20), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    normalized_name = Column(String(200), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class CaseJudge(Base):
    """Mapping between Case and Judge."""
    __tablename__ = "case_judges"

    id = Column(Integer, primary_key=True)
    cnr_number = Column(String(50), nullable=False)
    judge_id = Column(Integer, ForeignKey("judges.id"), nullable=False)
    bench_position = Column(Integer)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class CaseLawyer(Base):
    """Mapping between Case and Lawyer."""
    __tablename__ = "case_lawyers"

    id = Column(Integer, primary_key=True)
    cnr_number = Column(String(50), nullable=False)
    lawyer_id = Column(Integer, ForeignKey("lawyers.id"), nullable=False)
    side = Column(String(20))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class CourtMetrics(Base):
    """Monthly performance metrics of the High Court."""
    __tablename__ = "court_metrics"

    id = Column(Integer, primary_key=True)
    metric_type = Column(String(50))
    year = Column(Integer)
    month = Column(Integer)
    cases_filed = Column(Integer)
    cases_disposed = Column(Integer)
    pending_cases = Column(Integer)
    clearance_rate = Column(Float)
    avg_disposal_days = Column(Float)
    metadata_json = Column(JSON)


class JudgePerformance(Base):
    """Performance metrics of individual judges."""
    __tablename__ = "judge_performance"

    id = Column(Integer, primary_key=True)
    judge_id = Column(String(50))
    judge_name = Column(String(200))
    period = Column(Integer)
    efficiency_score = Column(Float)
    specialization = Column(String(255))
    cases_disposed = Column(Integer)
    pending_cases = Column(Integer)
    clearance_rate = Column(Float)
    avg_disposal_days = Column(Float)
    metadata_json = Column(JSON)


class LawyerPerformance(Base):
    """Performance metrics of individual lawyers."""
    __tablename__ = "lawyer_performance"

    id = Column(Integer, primary_key=True)
    lawyer_id = Column(String(50))
    lawyer_name = Column(String(200))
    practice_areas = Column(String(255))
    years_experience = Column(Integer)
    active_cases = Column(Integer)
    success_rate = Column(Float)
    firm_name = Column(String(255))
    metadata_json = Column(JSON)


class LawyerNote(Base):
    """Private notes for lawyers."""
    __tablename__ = "lawyer_notes"

    id = Column(Integer, primary_key=True)
    lawyer_name = Column(String(200), nullable=False)
    cnr_number = Column(String(50), nullable=False)
    notes = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class LawyerReminder(Base):
    """Reminders for lawyers."""
    __tablename__ = "lawyer_reminders"

    id = Column(Integer, primary_key=True)
    lawyer_name = Column(String(200), nullable=False)
    cnr_number = Column(String(50), nullable=False)
    reminder_date = Column(DateTime, nullable=False)
    description = Column(Text, nullable=False)
    priority = Column(String(20))
    is_completed = Column(Boolean)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))