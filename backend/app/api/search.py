# backend/app/api/search.py

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.models.database_models import (
    Case,
    Hearing,
    User,
    Judge,
    Lawyer,
    JudgePerformance,
    LawyerPerformance,
)

router = APIRouter()


# -------------------------------------------------------------------
# Utility: Name normalization 
# -------------------------------------------------------------------

def normalize_name(name: str) -> str:
    return (
        name.upper()
        .replace(".", "")
        .replace(",", "")
        .replace(" ", "")
        .strip()
    )

def normalize_for_performance(name: str) -> str:
    return (
        name.upper()
        .replace(",", "")
        .replace(" ", "_")
        .strip()
    )


# -------------------------------------------------------------------
# 1. SEARCH BY CNR
# -------------------------------------------------------------------

@router.get("/cnr/{cnr_number}")
async def search_by_cnr(
    cnr_number: str,
    db: Session = Depends(get_db),
):
    """
    Search by CNR number.
    Returns full case row + hearing history.
    """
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
        "type": "case",
        "case": {
            "cnr_number": case.cnr_number,
            "case_number": case.case_number,
            "combined_case_number": case.combined_case_number,
            "case_type": case.case_type,
            "court_name": case.court_name,
            "court_number": case.court_number,
            "high_court": case.name_of_high_court,
            "current_status": case.current_status,
            "current_stage": case.current_stage,
            "date_filed": case.date_filed,
            "decision_date": case.decision_date,
            "next_hearing_date": case.next_hearing_date,
            "days_pending": case.days_pending,
            "disposal_days": case.disposal_days,
            "urgency_score": case.urgency_score,
            "nature_of_disposal": case.nature_of_disposal,
            "nature_of_disposal_outcome": case.nature_of_disposal_outcome,
            "under_acts": case.under_acts,
            "under_sections": case.under_sections,
            "filing_year": case.filing_year,
            "disposal_year": case.disposal_year,
            "reopened_status": case.reopened_status,
            "metadata": case.metadata_json,
        },
        "hearings": [
            {
                "date": h.business_on_date,
                "stage": h.stage,
                "purpose": h.purpose_of_hearing,
                "judges": [
                    h.before_honourable_judge_one,
                    h.before_honourable_judge_two,
                    h.before_honourable_judge_three,
                ],
                "petitioner_advocate": h.petitioner_advocate,
                "respondent_advocate": h.respondent_advocate,
                "court_hall": h.court_hall_number,
            }
            for h in hearings
        ],
    }


# -------------------------------------------------------------------
# 2. SEARCH JUDGE (WITH DISAMBIGUATION)
# -------------------------------------------------------------------

@router.get("/judge")
async def search_judge(
    name: str = Query(..., description="Judge name"),
    db: Session = Depends(get_db),
):
    """
    Search judge by name.
    Step 1: return disambiguation list if multiple judges match
    Step 2: return full judge profile + performance
    """

    normalized_query = normalize_name(name)

    judges = db.query(Judge).all()
    matched = [
        j for j in judges
        if normalize_name(j.name).startswith(normalized_query)
    ]

    if not matched:
        raise HTTPException(status_code=404, detail="No matching judge found")

    # DISAMBIGUATION
    if len(matched) > 1:
        return {
            "type": "judge_disambiguation",
            "options": [
                {
                    "judge_id": j.id,
                    "name": j.name,
                    "court": (
                        db.query(User)
                        .filter(User.id == j.user_id)
                        .first()
                        .court
                        if j.user_id else None
                    ),
                }
                for j in matched
            ],
        }

    judge = matched[0]

    user = db.query(User).filter(User.id == judge.user_id).first()

    performance = (
        db.query(JudgePerformance)
        .filter(
            func.replace(
                func.upper(JudgePerformance.judge_name), " ", ""
            ) == normalize_for_performance(judge.name)
        )
        .first()
    )

    return {
        "type": "judge",
        "judge_profile": {
            "name": judge.name,
            "court": user.court if user else None,
            "court_hall": user.court_hall if user else None,
            "specialization": user.specialization if user else None,
        },
        "performance": performance.__dict__ if performance else "Data not found",
    }


# -------------------------------------------------------------------
# 3. SEARCH LAWYER (WITH DISAMBIGUATION)
# -------------------------------------------------------------------

@router.get("/lawyer")
async def search_lawyer(
    name: str = Query(..., description="Lawyer name"),
    db: Session = Depends(get_db),
):
    """
    Search lawyer by name.
    Supports disambiguation and full profile view.
    """

    normalized_query = normalize_name(name)

    lawyers = db.query(Lawyer).all()
    matched = [
        l for l in lawyers
        if normalize_name(l.name).startswith(normalized_query)
    ]

    if not matched:
        raise HTTPException(status_code=404, detail="No matching lawyer found")

    # DISAMBIGUATION
    if len(matched) > 1:
        return {
            "type": "lawyer_disambiguation",
            "options": [
                {
                    "lawyer_id": l.id,
                    "name": l.name,
                    "firm": (
                        db.query(User)
                        .filter(User.id == l.user_id)
                        .first()
                        .firm_name
                        if l.user_id else None
                    ),
                }
                for l in matched
            ],
        }

    lawyer = matched[0]
    user = db.query(User).filter(User.id == lawyer.user_id).first()

    performance = (
        db.query(LawyerPerformance)
        .filter(
            func.replace(
                func.upper(LawyerPerformance.lawyer_name), " ", ""
            ) == normalize_name(lawyer.name)
        )
        .first()
    )

    return {
        "type": "lawyer",
        "lawyer_profile": {
            "name": lawyer.name,
            "practice_areas": user.practice_areas if user else None,
            "years_experience": user.years_experience if user else None,
            "firm_name": user.firm_name if user else None,
        },
        "performance": performance.__dict__ if performance else "Data not found",
    }
