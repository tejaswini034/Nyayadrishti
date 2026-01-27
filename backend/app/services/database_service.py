# backend/app/services/database_service.py

from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from app.models.database_models import (
    User, Case, Hearing, Judge, Lawyer,
    CaseJudge, CaseLawyer,
    CourtMetrics, JudgePerformance, LawyerPerformance,
    LawyerNote, LawyerReminder
)

import logging

logger = logging.getLogger(__name__)


class DatabaseService:
    def __init__(self, db: Session):
        self.db = db

    # ------------------------------------------------------------------
    # USER OPERATIONS
    # ------------------------------------------------------------------

    def get_user_by_username(self, username: str) -> Optional[User]:
        return (
            self.db.query(User)
            .filter(User.username == username.upper(), User.is_active.is_(True))
            .first()
        )

    def create_user(self, user_data: Dict[str, Any]) -> User:
        user = User(
            username=user_data["username"].upper(),
            password_hash=user_data["password_hash"],
            role=user_data["role"],
            name=user_data["name"],
            email=user_data.get("email"),
            is_first_login=user_data.get("is_first_login", True),
            is_active=True,
            court=user_data.get("court"),
            court_hall=user_data.get("court_hall"),
            specialization=user_data.get("specialization"),
            practice_areas=user_data.get("practice_areas"),
            years_experience=user_data.get("years_experience"),
            firm_name=user_data.get("firm_name"),
            metadata_json=user_data.get("metadata_json", {}),
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_user_password(self, username: str, new_password_hash: str) -> bool:
        user = self.get_user_by_username(username)
        if not user:
            return False

        user.password_hash = new_password_hash
        user.is_first_login = False
        user.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        return True

    # ------------------------------------------------------------------
    # CASE OPERATIONS
    # ------------------------------------------------------------------

    def get_case_by_cnr(self, cnr_number: str) -> Optional[Case]:
        return (
            self.db.query(Case)
            .filter(Case.cnr_number == cnr_number)
            .first()
        )

    def get_cases(
        self,
        status: Optional[str] = None,
        stage: Optional[str] = None,
        court: Optional[str] = None,
        filing_year: Optional[int] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Case]:
        query = self.db.query(Case)

        if status:
            query = query.filter(Case.current_status == status)
        if stage:
            query = query.filter(Case.current_stage == stage)
        if court:
            query = query.filter(Case.court_name.ilike(f"%{court}%"))
        if filing_year:
            query = query.filter(Case.filing_year == filing_year)

        return (
            query.order_by(Case.date_filed.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )

    # ------------------------------------------------------------------
    # HEARING OPERATIONS
    # ------------------------------------------------------------------

    def get_case_hearings(self, cnr_number: str) -> List[Hearing]:
        return (
            self.db.query(Hearing)
            .filter(Hearing.cnr_number == cnr_number)
            .order_by(Hearing.business_on_date)
            .all()
        )

    # ------------------------------------------------------------------
    # JUDGE DASHBOARD
    # ------------------------------------------------------------------

    def get_judge_by_user(self, user: User) -> Optional[Judge]:
        if user.role != "judge":
            return None
        return self.db.query(Judge).filter(Judge.user_id == user.id).first()

    def get_judge_cases(self, judge_name: str) -> List[Dict[str, Any]]:
        hearings = (
            self.db.query(Hearing)
            .filter(
                or_(
                    Hearing.before_honourable_judge_one == judge_name,
                    Hearing.before_honourable_judge_two == judge_name,
                    Hearing.before_honourable_judge_three == judge_name,
                )
            )
            .all()
        )

        cnrs = {h.cnr_number for h in hearings}

        cases = (
            self.db.query(Case)
            .filter(Case.cnr_number.in_(cnrs))
            .all()
        )

        case_map = {c.cnr_number: c for c in cases}

        result = []
        for h in hearings:
            c = case_map.get(h.cnr_number)
            if not c:
                continue

            result.append({
                "cnr_number": c.cnr_number,
                "case_number": c.combined_case_number,
                "hearing_date": h.business_on_date,
                "stage": h.stage,
                "petitioner_advocate": h.petitioner_advocate,
                "respondent_advocate": h.respondent_advocate,
                "co_judges": [
                    h.before_honourable_judge_two,
                    h.before_honourable_judge_three,
                ],
            })

        return result

    # ------------------------------------------------------------------
    # LAWYER DASHBOARD
    # ------------------------------------------------------------------

    def get_lawyer_by_user(self, user: User) -> Optional[Lawyer]:
        if user.role != "lawyer":
            return None
        return self.db.query(Lawyer).filter(Lawyer.user_id == user.id).first()

    def get_lawyer_cases(self, lawyer_name: str) -> List[Dict[str, Any]]:
        hearings = (
            self.db.query(Hearing)
            .filter(
                or_(
                    Hearing.petitioner_advocate == lawyer_name,
                    Hearing.respondent_advocate == lawyer_name,
                )
            )
            .all()
        )

        cnrs = {h.cnr_number for h in hearings}

        cases = (
            self.db.query(Case)
            .filter(Case.cnr_number.in_(cnrs))
            .all()
        )

        case_map = {c.cnr_number: c for c in cases}

        result = []
        for h in hearings:
            c = case_map.get(h.cnr_number)
            if not c:
                continue

            side = (
                "petitioner"
                if h.petitioner_advocate == lawyer_name
                else "respondent"
            )

            result.append({
                "cnr_number": c.cnr_number,
                "case_number": c.combined_case_number,
                "side": side,
                "hearing_date": h.business_on_date,
                "stage": h.stage,
                "judges": [
                    h.before_honourable_judge_one,
                    h.before_honourable_judge_two,
                    h.before_honourable_judge_three,
                ],
            })

        return result

    # ------------------------------------------------------------------
    # ANALYTICS (READ-ONLY)
    # ------------------------------------------------------------------

    def get_court_metrics(self, year: int, month: int) -> Optional[CourtMetrics]:
        return (
            self.db.query(CourtMetrics)
            .filter(
                CourtMetrics.metric_type == "monthly_performance",
                CourtMetrics.year == year,
                CourtMetrics.month == month,
            )
            .first()
        )
    def get_monthly_court_performance(
        self, year: Optional[int] = None
    ) -> List[Dict[str, Any]]:

        query = self.db.query(CourtMetrics).filter(
            CourtMetrics.metric_type == "monthly_performance"
        )

        if year:
            query = query.filter(CourtMetrics.year == year)

        metrics = query.order_by(
            CourtMetrics.year.desc(),
            CourtMetrics.month.desc(),
        ).all()

        return [
            {
                "year": m.year,
                "month": m.month,
                "cases_filed": m.cases_filed,
                "cases_disposed": m.cases_disposed,
                "pending_cases": m.pending_cases,
                "clearance_rate": m.clearance_rate,
                "avg_disposal_days": m.avg_disposal_days,
                "metadata": m.metadata_json or {},
            }
            for m in metrics
        ]


    def get_judge_performance(self, judge_name: str) -> Optional[JudgePerformance]:
        return (
            self.db.query(JudgePerformance)
            .filter(JudgePerformance.judge_name == judge_name)
            .first()
        )

    def get_lawyer_performance(self, lawyer_name: str) -> Optional[LawyerPerformance]:
        return (
            self.db.query(LawyerPerformance)
            .filter(LawyerPerformance.lawyer_name == lawyer_name)
            .first()
        )

    # ------------------------------------------------------------------
    # LAWYER NOTES & REMINDERS
    # ------------------------------------------------------------------

    def save_lawyer_note(self, lawyer_name: str, cnr_number: str, notes: str):
        note = LawyerNote(
            lawyer_name=lawyer_name,
            cnr_number=cnr_number,
            notes=notes,
        )
        self.db.add(note)
        self.db.commit()

    def get_lawyer_notes(
        self, lawyer_name: str, cnr_number: Optional[str] = None
    ) -> List[LawyerNote]:
        query = self.db.query(LawyerNote).filter(
            LawyerNote.lawyer_name == lawyer_name
        )
        if cnr_number:
            query = query.filter(LawyerNote.cnr_number == cnr_number)
        return query.order_by(LawyerNote.created_at.desc()).all()

    def create_lawyer_reminder(
        self,
        lawyer_name: str,
        cnr_number: str,
        reminder_date: datetime,
        description: str,
        priority: str = "medium",
    ):
        reminder = LawyerReminder(
            lawyer_name=lawyer_name,
            cnr_number=cnr_number,
            reminder_date=reminder_date,
            description=description,
            priority=priority,
            is_completed=False,
        )
        self.db.add(reminder)
        self.db.commit()

    def get_lawyer_reminders(
        self, lawyer_name: str, include_completed: bool = False
    ) -> List[LawyerReminder]:
        query = self.db.query(LawyerReminder).filter(
            LawyerReminder.lawyer_name == lawyer_name
        )
        if not include_completed:
            query = query.filter(LawyerReminder.is_completed.is_(False))
        return query.order_by(LawyerReminder.reminder_date).all()

    def get_current_judge(self, user: User) -> Optional[Judge]:
        if user.role != "judge":
            return None

        return (
            self.db.query(Judge)
            .filter(Judge.user_id == user.id)
            .first()
        )
    def get_current_lawyer(self, user: User) -> Optional[Lawyer]:
        if user.role != "lawyer":
            return None

        return (
            self.db.query(Lawyer)
            .filter(Lawyer.user_id == user.id)
            .first()
        )

    def get_stage_analysis(self) -> List[Dict[str, Any]]:
        results = (
            self.db.query(
                Case.current_stage,
                func.count(Case.id).label("case_count"),
                func.avg(Case.days_pending).label("avg_days_pending"),
            )
            .filter(
                Case.current_status == "Pending",
                Case.current_stage.isnot(None),
            )
            .group_by(Case.current_stage)
            .order_by(func.avg(Case.days_pending).desc())
            .all()
        )

        return [
            {
                "stage": stage,
                "cases_in_stage": count,
                "avg_days_pending": float(avg_days or 0),
            }
            for stage, count, avg_days in results
        ]
    
    def bulk_create_users(self, users_data: List[Dict[str, Any]]):
        created = 0

        for user_data in users_data:
            username = user_data["username"].upper()
            existing = self.get_user_by_username(username)
            if existing:
                continue

            user = User(
                username=username,
                password_hash=user_data["password_hash"],
                role=user_data["role"],
                name=user_data["name"],
                email=user_data.get("email"),
                is_first_login=user_data.get("is_first_login", True),
                is_active=True,
                court=user_data.get("court"),
                court_hall=user_data.get("court_hall"),
                specialization=user_data.get("specialization"),
                practice_areas=user_data.get("practice_areas"),
                years_experience=user_data.get("years_experience"),
                firm_name=user_data.get("firm_name"),
                metadata_json=user_data.get("metadata_json", {}),
            )
            self.db.add(user)
            created += 1

        if created:
            self.db.commit()

        return created

