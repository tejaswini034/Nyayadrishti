# backend/app/api/alerts.py

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.auth import get_current_user
from app.services.alert_service import AlertService

router = APIRouter()

@router.get("/lawyer/me")
async def get_lawyer_alerts(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    if current_user["role"] != "lawyer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access restricted to lawyers",
        )

    alert_service = AlertService(db)
    all_alerts = alert_service.get_lawyer_alerts(
        lawyer_name=current_user["name"]
    )

    today = datetime.utcnow()

    # Filter active reminders only
    active_alerts = [
        a for a in all_alerts
        if not a["is_completed"] and a["reminder_date"] >= today
    ]

    active_alerts.sort(key=lambda a: (a["priority"], a["reminder_date"]))

    return {
        "role": "lawyer",
        "total_alerts": len(active_alerts),
        "alerts": active_alerts,
    }

@router.get("/judge/me")
async def get_judge_alerts(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Return computed alerts for the logged-in judge.
    """
    if current_user["role"] != "judge":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access restricted to judges",
        )

    alert_service = AlertService(db)

    long_pending = alert_service.get_long_pending_case_alerts(
        judge_name=current_user["name"]
    )
    reopened = alert_service.get_reopened_case_alerts(
        judge_name=current_user["name"]
    )
    hearings = alert_service.get_hearing_alerts(
        judge_name=current_user["name"]
    )

    return {
        "role": "judge",
        "summary": {
            "long_pending_cases": len(long_pending),
            "reopened_cases": len(reopened),
            "upcoming_hearings": len(hearings),
        },
        "alerts": {
            "long_pending_cases": long_pending,
            "reopened_cases": reopened,
            "upcoming_hearings": hearings,
        },
    }
