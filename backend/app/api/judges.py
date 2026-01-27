# backend/app/api/judges.py

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy import  or_
import statistics

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.database_models import (
    User, Case, Hearing, Judge, CaseJudge, JudgePerformance
)

router = APIRouter()

# ---------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------
def normalize_name(name: str) -> str:
    """Normalize name for comparison"""
    if not name:
        return ""
    return name.upper().strip()


def get_judge_by_user(user: User, db: Session) -> Optional[Judge]:
    """Get judge record from users table"""
    return db.query(Judge).filter(Judge.user_id == user.id).first()


def get_judge_cases(judge_name: str, db: Session) -> List[Case]:
    """Get all cases handled by a judge"""
    # First try to find judge in judges table
    judge = db.query(Judge).filter(
        Judge.normalized_name == normalize_name(judge_name)
    ).first()
    
    if judge:
        # Get cases through case_judges table
        case_judges = db.query(CaseJudge).filter(
            CaseJudge.judge_id == judge.id
        ).all()
        
        cnr_numbers = [cj.cnr_number for cj in case_judges]
        return db.query(Case).filter(Case.cnr_number.in_(cnr_numbers)).all() if cnr_numbers else []
    else:
        # Fallback to searching in hearings
        hearings = db.query(Hearing).filter(
            or_(
                Hearing.before_honourable_judge_one.ilike(f"%{judge_name}%"),
                Hearing.before_honourable_judge_two.ilike(f"%{judge_name}%"),
                Hearing.before_honourable_judge_three.ilike(f"%{judge_name}%")
            )
        ).all()
        
        cnr_numbers = list(set(h.cnr_number for h in hearings))
        return db.query(Case).filter(Case.cnr_number.in_(cnr_numbers)).all() if cnr_numbers else []


# Personalized Judge Dashboard
@router.get("/dashboard")
async def get_judge_dashboard(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    if current_user["role"] != "judge":
        raise HTTPException(status_code=403, detail="Access restricted to judges only")
    
    judge_record = get_judge_by_user(User(id=current_user["id"]), db)
    if not judge_record:
        raise HTTPException(status_code=404, detail="Judge profile not found")
    
    judge_name = judge_record.name
    judge_cases = get_judge_cases(judge_name, db)

    user = db.query(User).filter(User.id == judge_record.user_id).first()
    
    # Tab 1: ANALYTICS
    pending_cases = [c for c in judge_cases if c.current_status == "Pending"]
    disposed_cases = [c for c in judge_cases if c.current_status == "Disposed"]
    
    # Get performance from judge_performance table
    judge_perf = db.query(JudgePerformance).filter(
        JudgePerformance.judge_name == judge_name
    ).first()
    
    if judge_perf:
        analytics_data = {
            "cases_disposed": judge_perf.cases_disposed or len(disposed_cases),
            "pending_cases": judge_perf.pending_cases or len(pending_cases),
            "clearance_rate": judge_perf.clearance_rate or (len(disposed_cases) / len(judge_cases) * 100 if judge_cases else 0),
            "avg_disposal_days": judge_perf.avg_disposal_days or 0,
            "efficiency_score": judge_perf.efficiency_score or 0
        }
    else:
        avg_disposal = statistics.mean([c.disposal_days for c in disposed_cases if c.disposal_days]) if disposed_cases else 0
        
        analytics_data = {
            "cases_disposed": len(disposed_cases),
            "pending_cases": len(pending_cases),
            "clearance_rate": (len(disposed_cases) / len(judge_cases) * 100) if judge_cases else 0,
            "avg_disposal_days": round(avg_disposal, 1),
            "efficiency_score": min(100, 100 - (avg_disposal / 10)) if avg_disposal > 0 else 100
        }
    
    # Disposal year vs number_of_cases_disposed line graph
    disposal_by_year = {}
    for case in disposed_cases:
        if case.disposal_year:
            disposal_by_year[case.disposal_year] = disposal_by_year.get(case.disposal_year, 0) + 1
    
    disposal_trend = [
        {"year": year, "cases_disposed": count}
        for year, count in sorted(disposal_by_year.items())
    ]
    
    # Tab 2: CASE MANAGEMENT OVERVIEW
    case_management = []
    for case in pending_cases[:50]:  # Limit to 50 cases for performance
        # Get hearings for this case
        hearings = db.query(Hearing).filter(
            Hearing.cnr_number == case.cnr_number
        ).order_by(Hearing.business_on_date.desc()).limit(5).all()
        
        # Get co-judges from latest hearing
        co_judges = []
        if hearings:
            latest_hearing = hearings[0]
            co_judges = [
                judge for judge in [
                    latest_hearing.before_honourable_judge_two,
                    latest_hearing.before_honourable_judge_three
                ] if judge and judge != judge_name
            ]
        
        # Get lawyers from latest hearing
        lawyers = []
        if hearings:
            latest_hearing = hearings[0]
            lawyers = [
                lawyer for lawyer in [
                    latest_hearing.petitioner_advocate,
                    latest_hearing.respondent_advocate
                ] if lawyer
            ]
        
        # Get last hearing date
        last_hearing_date = hearings[0].business_on_date if hearings else None
        
        case_management.append({
            "cnr_number": case.cnr_number,
            "case_number": case.case_number,
            "case_type": case.case_type,
            "current_stage": case.current_stage,
            "days_pending": case.days_pending,
            "urgency_score": case.urgency_score,
            "next_hearing_date": case.next_hearing_date,
            "co_judges": co_judges,
            "lawyers": lawyers,
            "last_hearing_date": last_hearing_date,
            "notes": ""  # Placeholder for future notes feature
        })
    
    # Tab 3: ALERTS
    alerts = []
    
    # Aging cases alerts
    aging_cases = [c for c in pending_cases if c.days_pending and c.days_pending > 365]
    if aging_cases:
        alerts.append({
            "type": "aging_cases",
            "title": "Aging Cases Alert",
            "description": f"{len(aging_cases)} cases pending for more than 1 year",
            "severity": "critical",
            "action": "Schedule priority hearings",
            "cases": [c.cnr_number for c in aging_cases[:5]]  # Show first 5
        })
    
    # Today's hearings alerts
    today = datetime.now().date()
    todays_hearings = [c for c in pending_cases if c.next_hearing_date and c.next_hearing_date.date() == today]
    if todays_hearings:
        alerts.append({
            "type": "todays_hearings",
            "title": "Today's Hearings",
            "description": f"{len(todays_hearings)} hearings scheduled for today",
            "severity": "info",
            "action": "Prepare case files",
            "cases": [c.cnr_number for c in todays_hearings]
        })
    
    # Stage stagnation alerts
    stage_counts = {}
    for case in pending_cases:
        if case.current_stage:
            stage_counts[case.current_stage] = stage_counts.get(case.current_stage, 0) + 1
    
    for stage, count in stage_counts.items():
        if count > 10:  # Threshold for stagnation
            avg_days = statistics.mean([c.days_pending for c in pending_cases if c.current_stage == stage and c.days_pending])
            if avg_days > 90:
                alerts.append({
                    "type": "stage_stagnation",
                    "title": f"Stage Stagnation: {stage}",
                    "description": f"{count} cases stuck in {stage} stage (avg {round(avg_days)} days)",
                    "severity": "high",
                    "action": f"Schedule batch hearings for {stage} stage",
                    "stage": stage,
                    "case_count": count
                })
    
    # Suggested next procedural steps (rule-based) - needs work
    procedural_alerts = []
    for case in pending_cases[:10]:  # Check first 10 cases
        if case.current_stage == "Admission":
            procedural_alerts.append({
                "case": case.cnr_number,
                "current_stage": case.current_stage,
                "suggested_action": "Schedule admission hearing, check for objections",
                "deadline": "Within 30 days"
            })
        elif case.current_stage == "Evidence":
            procedural_alerts.append({
                "case": case.cnr_number,
                "current_stage": case.current_stage,
                "suggested_action": "Set deadlines for evidence submission",
                "deadline": "Within 60 days"
            })
        elif case.current_stage == "Arguments":
            procedural_alerts.append({
                "case": case.cnr_number,
                "current_stage": case.current_stage,
                "suggested_action": "Schedule final arguments hearing",
                "deadline": "Within 30 days"
            })
    
    return {
        "judge_profile": {
            "name": judge_name,
            "court": user.court if hasattr(judge_record, 'court') else None,
            "specialization": user.specialization if hasattr(judge_record, 'specialization') else None,
            "user_id": current_user["id"]
        },
        
        "analytics_tab": {
            "metrics": analytics_data,
            "disposal_trend": disposal_trend,
            "stage_distribution": stage_counts,
            "summary": {
                "total_cases_handled": len(judge_cases),
                "clearance_rate": round(analytics_data["clearance_rate"], 1),
                "efficiency_rank": "High" if analytics_data["efficiency_score"] > 80 else "Medium" if analytics_data["efficiency_score"] > 60 else "Low"
            }
        },
        
        "case_management_tab": {
            "total_pending": len(pending_cases),
            "cases": case_management,
            "summary_by_stage": stage_counts,
            "oldest_case": max([c.days_pending for c in pending_cases], default=0) if pending_cases else 0
        },
        
        "alerts_tab": {
            "alerts": alerts,
            "procedural_suggestions": procedural_alerts,
            "summary": {
                "critical_alerts": len([a for a in alerts if a["severity"] == "critical"]),
                "total_alerts": len(alerts),
                "todays_hearings": len(todays_hearings)
            }
        },
    }

# Schedule Hearing 
@router.post("/schedule-hearing")
async def schedule_hearing(
    cnr_number: str = Body(...),
    hearing_date: str = Body(..., description="Date in YYYY-MM-DD format"),
    purpose: str = Body("Regular Hearing"),
    duration_minutes: int = Body(30),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Schedule a hearing for a case"""
    if current_user["role"] != "judge":
        raise HTTPException(status_code=403, detail="Only judges can schedule hearings")
    
    # Get case
    case = db.query(Case).filter(Case.cnr_number == cnr_number).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    try:
        hearing_datetime = datetime.strptime(hearing_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    case.next_hearing_date = hearing_datetime
    db.commit()
    
    # Create hearing record
    judge_record = get_judge_by_user(User(id=current_user["id"]), db)
    
    hearing = Hearing(
        cnr_number=cnr_number,
        business_on_date=hearing_datetime,
        purpose_of_hearing=purpose,
        stage=case.current_stage or "Admission",
        before_honourable_judge_one=judge_record.name if judge_record else current_user["name"],
        court_name=case.court_name,
        court_type="HighCourt",
        court_state="Karnataka",
        court_hall_number=case.court_number
    )
    
    db.add(hearing)
    db.commit()
    
    # Determine next stage based on current stage
    stage_progression = {
        "Admission": "Evidence",
        "Evidence": "Arguments",
        "Arguments": "Orders/Judgment",
        "Orders/Judgment": "Final Disposal"
    }
    
    next_stage = stage_progression.get(case.current_stage, "Final Disposal")
    
    return {
        "success": True,
        "message": "Hearing scheduled successfully",
        "hearing_details": {
            "cnr_number": cnr_number,
            "hearing_date": hearing_date,
            "purpose": purpose,
            "judge": judge_record.name if judge_record else current_user["name"],
            "current_stage": case.current_stage,
            "suggested_next_stage": next_stage
        },
        "impact_prediction": {
            "expected_clearance_days": max(30, 365 - (case.days_pending or 0)),
            "confidence": "high" if case.urgency_score and case.urgency_score > 80 else "medium"
        }
    }


# Get Judge Performance 
@router.get("/performance/{judge_name}")
async def get_judge_performance(
    judge_name: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    normalized_name = normalize_name(judge_name)
    judge = db.query(Judge).filter(
        Judge.normalized_name == normalized_name
    ).first()
    
    if not judge:
        # Try to find in users table
        user = db.query(User).filter(
            User.role == "judge",
            User.name.ilike(f"%{judge_name}%")
        ).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="Judge not found")
        
        judge_name = user.name
    else:
        judge_name = judge.name
    
    # Get judge performance from table
    judge_perf = db.query(JudgePerformance).filter(
        JudgePerformance.judge_name == judge_name
    ).first()
    
    if judge_perf:
        performance_data = {
            "judge_name": judge_perf.judge_name,
            "period": judge_perf.period,
            "efficiency_score": judge_perf.efficiency_score,
            "specialization": judge_perf.specialization,
            "cases_disposed": judge_perf.cases_disposed,
            "pending_cases": judge_perf.pending_cases,
            "clearance_rate": judge_perf.clearance_rate,
            "avg_disposal_days": judge_perf.avg_disposal_days
        }
    else:
        # Calculate from cases
        judge_cases = get_judge_cases(judge_name, db)
        pending_cases = [c for c in judge_cases if c.current_status == "Pending"]
        disposed_cases = [c for c in judge_cases if c.current_status == "Disposed"]
        
        avg_disposal = statistics.mean([c.disposal_days for c in disposed_cases if c.disposal_days]) if disposed_cases else 0
        
        performance_data = {
            "judge_name": judge_name,
            "period": datetime.now().year,
            "efficiency_score": min(100, 100 - (avg_disposal / 10)) if avg_disposal > 0 else 100,
            "specialization": "Civil",
            "cases_disposed": len(disposed_cases),
            "pending_cases": len(pending_cases),
            "clearance_rate": (len(disposed_cases) / len(judge_cases) * 100) if judge_cases else 0,
            "avg_disposal_days": round(avg_disposal, 1)
        }
    
    # Get comparison with peers - REMOVED
    all_judges_perf = db.query(JudgePerformance).all()
    
    if all_judges_perf and performance_data.get("efficiency_score"):
        efficiency_scores = [j.efficiency_score for j in all_judges_perf if j.efficiency_score]
        if efficiency_scores:
            sorted_scores = sorted(efficiency_scores)
            rank = sorted_scores.index(performance_data["efficiency_score"]) + 1
            percentile = (rank / len(sorted_scores)) * 100
            
            comparison = {
                "rank": rank,
                "total_judges": len(sorted_scores),
                "percentile": round(percentile, 1),
                "average_efficiency": round(statistics.mean(efficiency_scores), 1),
                "performance": "Above Average" if percentile > 50 else "Below Average"
            }
        else:
            comparison = {"message": "Insufficient data for comparison"}
    else:
        comparison = {"message": "No peer data available"}
    
    return {
        "performance": performance_data,
        "comparison": comparison,
        "recommendations": [
            "Focus on reducing average disposal time",
            "Prioritize cases pending > 1 year",
            "Maintain consistent clearance rate"
        ]
    }