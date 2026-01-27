# backend/app/api/cases.py

from typing import Optional, List
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.database_models import Case, Hearing

router = APIRouter()


# 1. LIST CASES (FILTERABLE)

@router.get("/")
async def list_cases(
    status: Optional[str] = Query(None),
    stage: Optional[str] = Query(None),
    court: Optional[str] = Query(None),
    filing_year: Optional[int] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Case)

    if status:
        query = query.filter(Case.current_status == status)
    if stage:
        query = query.filter(Case.current_stage == stage)
    if court:
        query = query.filter(Case.court_name.ilike(f"%{court}%"))
    if filing_year:
        query = query.filter(Case.filing_year == filing_year)

    cases = (
        query.order_by(Case.date_filed.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "total": len(cases),
        "cases": [
            {
                "cnr_number": c.cnr_number,
                "case_number": c.case_number,
                "case_type": c.case_type,
                "status": c.current_status,
                "stage": c.current_stage,
                "court": c.court_name,
                "date_filed": c.date_filed,
                "next_hearing_date": c.next_hearing_date,
                "days_pending": c.days_pending,
                "urgency_score": c.urgency_score,
            }
            for c in cases
        ],
    }


# 2. CASE DETAIL 

@router.get("/{cnr_number}")
async def get_case(
    cnr_number: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.cnr_number == cnr_number).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    hearings = (
        db.query(Hearing)
        .filter(Hearing.cnr_number == cnr_number)
        .order_by(Hearing.business_on_date)
        .all()
    )

    return {
        "case": {
            "cnr_number": case.cnr_number,
            "case_number": case.case_number,
            "case_type": case.case_type,
            "court": case.court_name,
            "status": case.current_status,
            "stage": case.current_stage,
            "date_filed": case.date_filed,
            "decision_date": case.decision_date,
            "days_pending": case.days_pending,
            "disposal_days": case.disposal_days,
        },
        "hearings_count": len(hearings),
    }


# 3. LONG PENDING CASES (ALERT SUPPORT)

@router.get("/alerts/long-pending")
async def long_pending_cases(
    days: int = Query(365),
    limit: int = Query(50, ge=1, le=500),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cases = (
        db.query(Case)
        .filter(
            Case.current_status == "Pending",
            Case.days_pending > days,
        )
        .order_by(Case.days_pending.desc())
        .limit(limit)
        .all()
    )

    return {
        "threshold_days": days,
        "total": len(cases),
        "cases": [
            {
                "cnr_number": c.cnr_number,
                "case_number": c.case_number,
                "stage": c.current_stage,
                "days_pending": c.days_pending,
                "urgency_score": c.urgency_score,
            }
            for c in cases
        ],
    }


# 4. UPCOMING HEARINGS - Needs work

@router.get("/upcoming/hearings")
async def upcoming_hearings(
    days_ahead: int = Query(30),
    limit: int = Query(100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = datetime.utcnow().date()
    end_date = today + timedelta(days=days_ahead)

    cases = (
        db.query(Case)
        .filter(
            Case.current_status == "Pending",
            Case.next_hearing_date.isnot(None),
            Case.next_hearing_date >= today,
            Case.next_hearing_date <= end_date,
        )
        .order_by(Case.next_hearing_date)
        .limit(limit)
        .all()
    )

    return {
        "total": len(cases),
        "cases": [
            {
                "cnr_number": c.cnr_number,
                "case_number": c.case_number,
                "next_hearing_date": c.next_hearing_date,
                "stage": c.current_stage,
                "court": c.court_name,
            }
            for c in cases
        ],
    }
