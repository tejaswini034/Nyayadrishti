# backend/app/services/alert_service.py
from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from app.models.database_models import Case, Hearing, LawyerReminder


class AlertService:
    """
    Alert service backed by real database tables.
    No in-memory state. No simulated data.
    """

    def __init__(self, db: Session):
        self.db = db

    # ---------------------------------------------------------
    # LAWYER ALERTS (FROM lawyer_reminders TABLE)
    # ---------------------------------------------------------

    def get_lawyer_alerts(self, lawyer_name: str) -> List[Dict[str, Any]]:
        reminders = (
            self.db.query(LawyerReminder)
            .filter(LawyerReminder.lawyer_name == lawyer_name)
            .order_by(LawyerReminder.reminder_date)
            .all()
        )

        alerts = []
        for r in reminders:
            alerts.append({
                "id": r.id,
                "type": "lawyer_reminder",
                "cnr_number": r.cnr_number,
                "description": r.description,
                "priority": r.priority,
                "reminder_date": r.reminder_date,
                "is_completed": r.is_completed,
            })

        return alerts

    # ---------------------------------------------------------
    # JUDGE ALERTS — LONG PENDING CASES
    # ---------------------------------------------------------

    def get_long_pending_case_alerts(
        self,
        judge_name: str,
        threshold_days: int = 180,
    ) -> List[Dict[str, Any]]:
        cases = (
            self.db.query(Case)
            .filter(
                Case.current_status == "Pending",
                Case.assigned_judge_name == judge_name,
                Case.days_pending > threshold_days,
            )
            .order_by(Case.days_pending.desc())
            .all()
        )

        return [
            {
                "type": "long_pending_case",
                "cnr_number": c.cnr_number,
                "case_number": c.case_number,
                "stage": c.current_stage,
                "days_pending": c.days_pending,
                "urgency_score": c.urgency_score,
            }
            for c in cases
        ]

    # ---------------------------------------------------------
    # JUDGE ALERTS — REOPENED CASES
    # ---------------------------------------------------------

    def get_reopened_case_alerts(
        self,
        judge_name: str,
    ) -> List[Dict[str, Any]]:
        cases = (
            self.db.query(Case)
            .filter(
                Case.assigned_judge_name == judge_name,
                Case.reopened_status == "REOPENED",
            )
            .order_by(Case.reopened_date.desc())
            .all()
        )

        return [
            {
                "type": "reopened_case",
                "cnr_number": c.cnr_number,
                "case_number": c.case_number,
                "reopened_date": c.reopened_date,
                "reopening_grounds": c.reopening_grounds,
            }
            for c in cases
        ]

    # ---------------------------------------------------------
    # JUDGE ALERTS — TODAY & UPCOMING HEARINGS
    # ---------------------------------------------------------

    def get_hearing_alerts(
        self,
        judge_name: str,
        days_ahead: int = 7,
    ) -> List[Dict[str, Any]]:
        today = datetime.utcnow().date()
        end_date = today + timedelta(days=days_ahead)

        hearings = (
            self.db.query(Hearing)
            .filter(
                Hearing.before_honourable_judge_one == judge_name,
                Hearing.business_on_date >= today,
                Hearing.business_on_date <= end_date,
            )
            .order_by(Hearing.business_on_date)
            .all()
        )

        return [
            {
                "type": "hearing_schedule",
                "cnr_number": h.cnr_number,
                "hearing_date": h.business_on_date,
                "stage": h.stage,
                "purpose": h.purpose_of_hearing,
                "court_hall": h.court_hall_number,
            }
            for h in hearings
        ]
