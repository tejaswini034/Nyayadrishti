# backend/app/api/lawyers.py

from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.database_models import (
    User, Case, Hearing, Lawyer, CaseLawyer, LawyerPerformance,
    LawyerNote, LawyerReminder
)

router = APIRouter()

# Helper Functions
def normalize_name(name: str) -> str:
    """Normalize name for comparison"""
    if not name:
        return ""
    return name.upper().strip()


def get_lawyer_by_user(user: User, db: Session) -> Optional[Lawyer]:
    """Get lawyer record from lawyers table"""
    return db.query(Lawyer).filter(Lawyer.user_id == user.id).first()


def get_lawyer_cases(lawyer_name: str, db: Session) -> List[Case]:
    """Get all cases handled by a lawyer"""
    # First try to find lawyer in lawyers table
    lawyer = db.query(Lawyer).filter(
        Lawyer.normalized_name == normalize_name(lawyer_name)
    ).first()
    
    if lawyer:
        # Get cases through case_lawyers table
        case_lawyers = db.query(CaseLawyer).filter(
            CaseLawyer.lawyer_id == lawyer.id
        ).all()
        
        cnr_numbers = [cl.cnr_number for cl in case_lawyers]
        return db.query(Case).filter(Case.cnr_number.in_(cnr_numbers)).all() if cnr_numbers else []
    else:
        # Fallback to searching in hearings
        hearings = db.query(Hearing).filter(
            or_(
                Hearing.petitioner_advocate.ilike(f"%{lawyer_name}%"),
                Hearing.respondent_advocate.ilike(f"%{lawyer_name}%")
            )
        ).all()
        
        cnr_numbers = list(set(h.cnr_number for h in hearings))
        return db.query(Case).filter(Case.cnr_number.in_(cnr_numbers)).all() if cnr_numbers else []


def calculate_success_rate(cases: List[Case]) -> float:
    disposed_cases = [c for c in cases if c.current_status == "Disposed"]
    if not disposed_cases:
        return 0.0
    
    successful_outcomes = ["Allowed", "Granted", "Decreed", "Allowed in part", "Allowed with costs"]
    successful = len([c for c in disposed_cases if c.nature_of_disposal_outcome in successful_outcomes])
    
    return (successful / len(disposed_cases) * 100) if disposed_cases else 0.0

# Personalized Lawyer Dashboard
@router.get("/dashboard")
async def get_lawyer_dashboard(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    if current_user["role"] != "lawyer":
        raise HTTPException(status_code=403, detail="Access restricted to lawyers only")
    
    lawyer_record = get_lawyer_by_user(User(id=current_user["id"]), db)
    if not lawyer_record:
        raise HTTPException(status_code=404, detail="Lawyer profile not found")
    
    lawyer_name = lawyer_record.name
    
    # Get all cases for this lawyer
    lawyer_cases = get_lawyer_cases(lawyer_name, db)
    
    # Tab 1: ANALYTICS
    pending_cases = [c for c in lawyer_cases if c.current_status == "Pending"]
    disposed_cases = [c for c in lawyer_cases if c.current_status == "Disposed"]
    
    lawyer_perf = db.query(LawyerPerformance).filter(
        LawyerPerformance.lawyer_name == lawyer_name
    ).first()
    
    if lawyer_perf:
        analytics_data = {
            "practice_areas": lawyer_perf.practice_areas or "Civil",
            "years_experience": lawyer_perf.years_experience or 0,
            "active_cases": lawyer_perf.active_cases or len(pending_cases),
            "success_rate": lawyer_perf.success_rate or calculate_success_rate(lawyer_cases),
            "firm_name": lawyer_perf.firm_name or "Independent"
        }
    else:
        analytics_data = {
            "practice_areas": "Civil",  # Default for the dataset
            "years_experience": 0,
            "active_cases": len(pending_cases),
            "success_rate": calculate_success_rate(lawyer_cases),
            "firm_name": "Independent"
        }
    
    # Case type distribution graph
    case_type_dist = {}
    for case in lawyer_cases:
        if case.case_type:
            case_type_dist[case.case_type] = case_type_dist.get(case.case_type, 0) + 1
    
    case_type_graph = [
        {"case_type": case_type, "count": count}
        for case_type, count in case_type_dist.items()
    ]
    
    # PERSONALIZED REMINDERS
    today = datetime.now().date()
    
    # Upcoming hearings (next 14 days)
    upcoming_hearings = []
    for case in pending_cases:
        if case.next_hearing_date:
            days_until = (case.next_hearing_date.date() - today).days
            if 0 <= days_until <= 14:
                upcoming_hearings.append({
                    "cnr_number": case.cnr_number,
                    "case_number": case.case_number,
                    "hearing_date": case.next_hearing_date.strftime("%d/%m/%Y"),
                    "days_until": days_until,
                    "stage": case.current_stage,
                    "court": case.court_name,
                    "judge": case.assigned_judge_name,
                    "urgency": "High" if days_until <= 3 else "Medium" if days_until <= 7 else "Low"
                })
    
    upcoming_hearings.sort(key=lambda x: x["days_until"])
    
    filing_deadlines = []
    for case in pending_cases[:10]:  # Check first 10 cases
        if case.current_stage == "Evidence":
            # Simulate evidence submission deadline (30 days from last hearing)
            last_hearing = db.query(Hearing).filter(
                Hearing.cnr_number == case.cnr_number
            ).order_by(Hearing.business_on_date.desc()).first()
            
            if last_hearing and last_hearing.business_on_date:
                deadline_date = last_hearing.business_on_date.date() + timedelta(days=30)
                days_until_deadline = (deadline_date - today).days
                
                if days_until_deadline >= 0:
                    filing_deadlines.append({
                        "cnr_number": case.cnr_number,
                        "deadline_type": "Evidence Submission",
                        "due_date": deadline_date.strftime("%d/%m/%Y"),
                        "days_remaining": days_until_deadline,
                        "priority": "High" if days_until_deadline <= 7 else "Medium"
                    })
    
    # Cases requiring urgent preparation (high urgency score)
    urgent_cases = []
    for case in pending_cases:
        if case.urgency_score and case.urgency_score > 80:
            urgent_cases.append({
                "cnr_number": case.cnr_number,
                "case_number": case.case_number,
                "urgency_score": case.urgency_score,
                "days_pending": case.days_pending,
                "stage": case.current_stage,
                "reason": "High urgency score"
            })
    
    # CASES MANAGED TABULAR SUMMARY
    cases_summary = []
    for case in pending_cases[:20]:  # Limit to 20 for performance
        # Get role (petitioner/respondent) from hearings
        hearings = db.query(Hearing).filter(
            Hearing.cnr_number == case.cnr_number,
            or_(
                Hearing.petitioner_advocate.ilike(f"%{lawyer_name}%"),
                Hearing.respondent_advocate.ilike(f"%{lawyer_name}%")
            )
        ).first()
        
        role = "Unknown"
        if hearings:
            if hearings.petitioner_advocate and lawyer_name in hearings.petitioner_advocate:
                role = "Petitioner"
            elif hearings.respondent_advocate and lawyer_name in hearings.respondent_advocate:
                role = "Respondent"
        
        cases_summary.append({
            "cnr_number": case.cnr_number,
            "case_number": case.case_number,
            "case_type": case.case_type,
            "role": role,
            "current_stage": case.current_stage,
            "days_pending": case.days_pending,
            "next_hearing_date": case.next_hearing_date.strftime("%d/%m/%Y") if case.next_hearing_date else None,
            "urgency_score": case.urgency_score,
            "court": case.court_name,
            "judge": case.assigned_judge_name
        })
    
    # Sort by urgency score (highest first)
    cases_summary.sort(key=lambda x: x.get("urgency_score", 0), reverse=True)
    
    # NOTES AND REMINDERS FROM TABLES
    # Get lawyer notes
    lawyer_notes = db.query(LawyerNote).filter(
        LawyerNote.lawyer_name == lawyer_name
    ).order_by(LawyerNote.updated_at.desc()).limit(10).all()
    
    notes_list = []
    for note in lawyer_notes:
        notes_list.append({
            "cnr_number": note.cnr_number,
            "notes_preview": note.notes[:100] + "..." if len(note.notes) > 100 else note.notes,
            "updated_at": note.updated_at.strftime("%d/%m/%Y") if note.updated_at else None,
            "has_notes": True
        })
    
    # Get lawyer reminders
    lawyer_reminders = db.query(LawyerReminder).filter(
        LawyerReminder.lawyer_name == lawyer_name,
        LawyerReminder.is_completed == False
    ).order_by(LawyerReminder.reminder_date).limit(10).all()
    
    reminders_list = []
    for reminder in lawyer_reminders:
        days_until = (reminder.reminder_date.date() - today).days if reminder.reminder_date else None
        reminders_list.append({
            "cnr_number": reminder.cnr_number,
            "description": reminder.description,
            "reminder_date": reminder.reminder_date.strftime("%d/%m/%Y") if reminder.reminder_date else None,
            "days_until": days_until,
            "priority": reminder.priority or "medium",
            "is_overdue": days_until < 0 if days_until is not None else False
        })
    
    # FINAL DASHBOARD RESPONSE
    return {
        "lawyer_profile": {
            "name": lawyer_name,
            "practice_areas": analytics_data["practice_areas"],
            "years_experience": analytics_data["years_experience"],
            "firm_name": analytics_data["firm_name"],
            "user_id": current_user["id"]
        },
        
        "analytics": {
            "metrics": analytics_data,
            "case_type_distribution": case_type_graph,
            "case_summary": {
                "total_cases": len(lawyer_cases),
                "pending_cases": len(pending_cases),
                "disposed_cases": len(disposed_cases),
                "success_rate": round(analytics_data["success_rate"], 1)
            }
        },
        
        "reminders_and_deadlines": {
            "upcoming_hearings": upcoming_hearings[:10],  # Limit to 10
            "filing_deadlines": filing_deadlines[:5],    # Limit to 5
            "urgent_cases": urgent_cases[:5],           # Limit to 5
            "summary": {
                "hearings_this_week": len([h for h in upcoming_hearings if h["days_until"] <= 7]),
                "deadlines_this_week": len([d for d in filing_deadlines if d["days_remaining"] <= 7]),
                "total_urgent_cases": len(urgent_cases)
            }
        },
        
        "cases_summary": {
            "total_active": len(pending_cases),
            "cases": cases_summary,
            "by_stage": {
                stage: len([c for c in pending_cases if c.current_stage == stage])
                for stage in set(c.current_stage for c in pending_cases if c.current_stage)
            }
        },
        
        "notes_and_reminders": {
            "recent_notes": notes_list,
            "upcoming_reminders": reminders_list,
            "summary": {
                "total_notes": len(lawyer_notes),
                "total_reminders": len(lawyer_reminders),
                "overdue_reminders": len([r for r in reminders_list if r.get("is_overdue")])
            }
        },
        
        "quick_actions": [
            {"action": "Add Case Note", "endpoint": "/api/v1/lawyers/notes", "method": "POST"},
            {"action": "Set Reminder", "endpoint": "/api/v1/lawyers/reminders", "method": "POST"},
            {"action": "Search Case", "endpoint": "/api/v1/search/cnr", "method": "GET"},
            {"action": "View Calendar", "endpoint": f"/api/v1/lawyers/calendar/{lawyer_name}", "method": "GET"}
        ]
    }


# Lawyer Notes Endpoints
@router.post("/notes")
async def create_lawyer_note(
    cnr_number: str = Body(...),
    notes: str = Body(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create or update a lawyer note for a case"""
    if current_user["role"] != "lawyer":
        raise HTTPException(status_code=403, detail="Only lawyers can create notes")
    
    lawyer_record = get_lawyer_by_user(User(id=current_user["id"]), db)
    if not lawyer_record:
        raise HTTPException(status_code=404, detail="Lawyer profile not found")
    
    # Check if case exists
    case = db.query(Case).filter(Case.cnr_number == cnr_number).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Check if note already exists
    existing_note = db.query(LawyerNote).filter(
        LawyerNote.lawyer_name == lawyer_record.name,
        LawyerNote.cnr_number == cnr_number
    ).first()
    
    if existing_note:
        # Update existing note
        existing_note.notes = notes
        existing_note.updated_at = datetime.now()
        db.commit()
        
        return {
            "success": True,
            "message": "Note updated successfully",
            "note_id": existing_note.id,
            "action": "updated"
        }
    else:
        # Create new note
        new_note = LawyerNote(
            lawyer_name=lawyer_record.name,
            cnr_number=cnr_number,
            notes=notes
        )
        
        db.add(new_note)
        db.commit()
        db.refresh(new_note)
        
        return {
            "success": True,
            "message": "Note created successfully",
            "note_id": new_note.id,
            "action": "created"
        }


@router.get("/notes")
async def get_lawyer_notes(
    cnr_number: Optional[str] = Query(None, description="Filter by CNR number"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get lawyer's notes, optionally filtered by case"""
    if current_user["role"] != "lawyer":
        raise HTTPException(status_code=403, detail="Only lawyers can view notes")
    
    lawyer_record = get_lawyer_by_user(User(id=current_user["id"]), db)
    if not lawyer_record:
        raise HTTPException(status_code=404, detail="Lawyer profile not found")
    
    query = db.query(LawyerNote).filter(
        LawyerNote.lawyer_name == lawyer_record.name
    )
    
    if cnr_number:
        query = query.filter(LawyerNote.cnr_number == cnr_number)
    
    notes = query.order_by(LawyerNote.updated_at.desc()).all()
    
    return {
        "lawyer": lawyer_record.name,
        "total_notes": len(notes),
        "notes": [
            {
                "id": note.id,
                "cnr_number": note.cnr_number,
                "notes": note.notes,
                "created_at": note.created_at.strftime("%d/%m/%Y %H:%M") if note.created_at else None,
                "updated_at": note.updated_at.strftime("%d/%m/%Y %H:%M") if note.updated_at else None
            }
            for note in notes
        ]
    }


# Lawyer Reminders Endpoints
@router.post("/reminders")
async def create_lawyer_reminder(
    cnr_number: str = Body(...),
    reminder_date: str = Body(..., description="Date in YYYY-MM-DD format"),
    description: str = Body(...),
    priority: str = Body("medium"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a reminder for a lawyer"""
    if current_user["role"] != "lawyer":
        raise HTTPException(status_code=403, detail="Only lawyers can create reminders")
    
    lawyer_record = get_lawyer_by_user(User(id=current_user["id"]), db)
    if not lawyer_record:
        raise HTTPException(status_code=404, detail="Lawyer profile not found")
    
    # Check if case exists
    case = db.query(Case).filter(Case.cnr_number == cnr_number).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Parse reminder date
    try:
        reminder_datetime = datetime.strptime(reminder_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    # Create reminder
    reminder = LawyerReminder(
        lawyer_name=lawyer_record.name,
        cnr_number=cnr_number,
        reminder_date=reminder_datetime,
        description=description,
        priority=priority,
        is_completed=False
    )
    
    db.add(reminder)
    db.commit()
    db.refresh(reminder)
    
    return {
        "success": True,
        "message": "Reminder created successfully",
        "reminder_id": reminder.id,
        "reminder_date": reminder_date
    }


@router.get("/reminders")
async def get_lawyer_reminders(
    include_completed: bool = Query(False, description="Include completed reminders"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get lawyer's reminders"""
    if current_user["role"] != "lawyer":
        raise HTTPException(status_code=403, detail="Only lawyers can view reminders")
    
    lawyer_record = get_lawyer_by_user(User(id=current_user["id"]), db)
    if not lawyer_record:
        raise HTTPException(status_code=404, detail="Lawyer profile not found")
    
    query = db.query(LawyerReminder).filter(
        LawyerReminder.lawyer_name == lawyer_record.name
    )
    
    if not include_completed:
        query = query.filter(LawyerReminder.is_completed == False)
    
    if priority:
        query = query.filter(LawyerReminder.priority == priority)
    
    reminders = query.order_by(LawyerReminder.reminder_date).all()
    
    today = datetime.now().date()
    
    return {
        "lawyer": lawyer_record.name,
        "total_reminders": len(reminders),
        "reminders": [
            {
                "id": reminder.id,
                "cnr_number": reminder.cnr_number,
                "description": reminder.description,
                "reminder_date": reminder.reminder_date.strftime("%d/%m/%Y") if reminder.reminder_date else None,
                "priority": reminder.priority,
                "is_completed": reminder.is_completed,
                "days_until": (reminder.reminder_date.date() - today).days if reminder.reminder_date else None,
                "is_overdue": (reminder.reminder_date.date() < today) if reminder.reminder_date else False
            }
            for reminder in reminders
        ],
        "summary": {
            "upcoming": len([r for r in reminders if r.reminder_date and r.reminder_date.date() >= today and not r.is_completed]),
            "overdue": len([r for r in reminders if r.reminder_date and r.reminder_date.date() < today and not r.is_completed]),
            "completed": len([r for r in reminders if r.is_completed])
        }
    }


# Lawyer Calendar Endpoint
@router.get("/calendar")
async def get_lawyer_calendar(
    month: Optional[int] = Query(None, description="Month (1-12)"),
    year: Optional[int] = Query(None, description="Year"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get lawyer's calendar for a specific month"""

    if current_user["role"] != "lawyer":
        raise HTTPException(status_code=403, detail="Only lawyers can view calendar")

    lawyer_record = get_lawyer_by_user(User(id=current_user["id"]), db)
    if not lawyer_record:
        raise HTTPException(status_code=404, detail="Lawyer profile not found")

    now = datetime.now()
    target_month = month or now.month
    target_year = year or now.year

    lawyer_cases = get_lawyer_cases(lawyer_record.name, db)

    calendar_events = []

    for case in lawyer_cases:
        if not case.next_hearing_date:
            continue

        # Normalize next_hearing_date → datetime
        hearing_dt = (
            case.next_hearing_date
            if isinstance(case.next_hearing_date, datetime)
            else datetime.combine(case.next_hearing_date, datetime.min.time())
        )

        if hearing_dt.month != target_month or hearing_dt.year != target_year:
            continue

        # Find hearing on the same day (not exact timestamp)
        start_of_day = hearing_dt.replace(hour=0, minute=0, second=0)
        end_of_day = hearing_dt.replace(hour=23, minute=59, second=59)

        hearing = (
            db.query(Hearing)
            .filter(
                Hearing.cnr_number == case.cnr_number,
                Hearing.business_on_date >= start_of_day,
                Hearing.business_on_date <= end_of_day,
            )
            .order_by(Hearing.business_on_date.asc())
            .first()
        )

        calendar_events.append({
            "date": hearing_dt.strftime("%Y-%m-%d"),
            "cnr_number": case.cnr_number,
            "case_number": case.case_number,
            "case_type": case.case_type,
            "stage": case.current_stage,
            "urgency_score": case.urgency_score,
            "title": f"{case.case_type} - {case.current_stage}",
            "court": case.court_name,
            "judge": case.assigned_judge_name,
            "time": (
                hearing.business_on_date.strftime("%H:%M")
                if hearing and hearing.business_on_date
                else "10:30"
            ),
        })

    # Group events by date
    events_by_date = {}
    for event in calendar_events:
        events_by_date.setdefault(event["date"], []).append(event)

    return {
        "lawyer": lawyer_record.name,
        "month": target_month,
        "year": target_year,
        "total_hearings": len(calendar_events),
        "events_by_date": events_by_date,
        "busiest_days": sorted(
            [(d, len(v)) for d, v in events_by_date.items()],
            key=lambda x: x[1],
            reverse=True
        )[:5],
    }
