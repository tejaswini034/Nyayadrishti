# backend/app/api/anomalies.py

from typing import List, Dict
from datetime import datetime, timezone, date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.core.database import get_db
from app.models.database_models import Case, Hearing

router = APIRouter()

def _to_datetime(dt):
    if dt is None:
        return None
    if isinstance(dt, datetime):
        return dt.replace(tzinfo=None)  # Make naive
    if isinstance(dt, date):
        return datetime.combine(dt, datetime.min.time())
    return None


def _severity_from_days(days: int) -> str:
    if days >= 720:
        return "critical"
    elif days >= 365:
        return "high"
    elif days >= 180:
        return "medium"
    else:
        return "low"


# MAIN ANOMALY DETECTION ENDPOINT

@router.get("/detect")
async def detect_anomalies(
    pending_days_threshold: int = Query(365, description="Days pending to flag long pending cases"),
    inactivity_days: int = Query(120, description="Days without hearing to flag inactivity"),
    limit: int = Query(100, description="Max anomalies returned"),
    db: Session = Depends(get_db),
):
    anomalies: List[Dict] = []
    today = datetime.now().replace(tzinfo=None)  

    # 1. LONG PENDING CASES
    long_pending_cases = (
        db.query(Case)
        .filter(
            Case.current_status == "Pending",
            Case.days_pending.isnot(None),
            Case.days_pending >= pending_days_threshold,
        )
        .order_by(desc(Case.days_pending))
        .limit(limit)
        .all()
    )

    for case in long_pending_cases:
        anomalies.append({
            "type": "long_pending",
            "cnr_number": case.cnr_number,
            "severity": _severity_from_days(case.days_pending),
            "reason": f"Pending for {case.days_pending} days",
            "metrics": {
                "days_pending": case.days_pending,
                "current_stage": case.current_stage,
            },
            "recommended_action": "Schedule priority hearing",
        })


    # 2. LONG INACTIVITY (no recent hearing)
    cases_with_last_hearing = (
        db.query(
            Case,
            func.max(Hearing.business_on_date).label("last_hearing_date")
        )
        .outerjoin(Hearing, Case.cnr_number == Hearing.cnr_number)
        .filter(Case.current_status == "Pending")
        .group_by(Case.id)
        .all()
    )

    for case, last_hearing_dt in cases_with_last_hearing:
        # Convert to datetime if exists
        last_hearing_dt = _to_datetime(last_hearing_dt)
        
        # Check if last_hearing_dt is None (not just falsy)
        if last_hearing_dt is None:
            # No hearing found, use filing date
            filing_date = _to_datetime(case.date_filed)
            if filing_date is None:
                continue  # Skip if no filing date either
            days_inactive = (today - filing_date).days
            last_activity_date = case.date_filed
        else:
            days_inactive = (today - last_hearing_dt).days
            last_activity_date = last_hearing_dt
        
        if days_inactive < inactivity_days:
            continue

        anomalies.append({
            "type": "long_inactivity",
            "cnr_number": case.cnr_number,
            "severity": _severity_from_days(days_inactive),
            "reason": f"No hearing for {days_inactive} days",
            "metrics": {
                "days_inactive": days_inactive,
                "last_activity_date": last_activity_date.strftime("%Y-%m-%d") if last_activity_date else None,
            },
            "recommended_action": "List case for immediate hearing",
        })

    # 3. STAGE STAGNATION (many cases stuck in same stage)
    stage_stats = (
        db.query(
            Case.current_stage,
            func.count(Case.id).label("case_count"),
            func.avg(Case.days_pending).label("avg_days"),
        )
        .filter(
            Case.current_status == "Pending",
            Case.current_stage.isnot(None),
            Case.days_pending.isnot(None),
        )
        .group_by(Case.current_stage)
        .having(func.avg(Case.days_pending) >= pending_days_threshold)
        .all()
    )

    for stage, count, avg_days in stage_stats:
        anomalies.append({
            "type": "stage_stagnation",
            "severity": _severity_from_days(int(avg_days)),
            "reason": f"{count} cases stuck in {stage} (avg {int(avg_days)} days)",
            "metrics": {
                "stage": stage,
                "cases_in_stage": count,
                "avg_days": int(avg_days),
            },
            "recommended_action": f"Batch hearings for {stage} stage",
        })

    # 4. REOPENED CASES
    reopened_cases = (
        db.query(Case)
        .filter(
            Case.reopened_status == "REOPENED",
            Case.current_status == "Pending",
        )
        .order_by(desc(Case.reopened_date))
        .limit(limit)
        .all()
    )

    for case in reopened_cases:
        reopened_dt = _to_datetime(case.reopened_date)
        days_since = (today - reopened_dt).days if reopened_dt else None

        anomalies.append({
            "type": "reopened_case",
            "cnr_number": case.cnr_number,
            "severity": "medium" if days_since and days_since < 180 else "high",
            "reason": "Case reopened and pending again",
            "metrics": {
                "reopened_date": reopened_dt.strftime("%Y-%m-%d") if reopened_dt else None,
                "days_since_reopening": days_since,
            },
            "recommended_action": "Fast-track disposal to avoid repeat delay",
        })

    return {
        "total_anomalies": len(anomalies),
        "anomalies": anomalies[:limit],
        "note": "Rule-based judicial anomaly detection (explainable, non-ML)",
    }