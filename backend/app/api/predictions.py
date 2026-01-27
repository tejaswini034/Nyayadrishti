# backend/app/api/predictions.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, text
import numpy as np
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.database_models import Case, Hearing, JudgePerformance

# below is the reason why you were seeing both predictions and Predictions
# router = APIRouter(prefix="/predictions", tags=["predictions"])
router = APIRouter()

@router.get("/disposal-time/{cnr_number}")
async def predict_disposal_time(
    cnr_number: str,
    db: Session = Depends(get_db),
):

    case = db.query(Case).filter(Case.cnr_number == cnr_number).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    if case.current_status == "Disposed":
        return {
            "cnr_number": cnr_number,
            "current_stage": case.current_stage,
            "predicted_disposal_days": 0,
            "confidence": 1.0,
            "factors_applied": {
                "stage_historical_days": case.disposal_days or 0,
                "judge_efficiency_factor": 1.0,
                "complexity_factor": 1.0,
                "hearing_frequency_factor": 1.0,
                "urgency_factor": 1.0,
                "seasonal_factor": 1.0
            },
            "recommendation": "Case already disposed",
            "actual_disposal_days": case.disposal_days,
            "disposal_date": case.decision_date
        }

    
    # 2. Calculate multiple factors
    
    # Factor 1: Historical average for same stage and case type
    same_stage_cases = db.query(Case).filter(
        Case.current_stage == case.current_stage,
        Case.case_type == case.case_type,
        Case.current_status == "Disposed",
        Case.disposal_days.isnot(None)
    ).all()
    
    stage_avg = np.mean([c.disposal_days for c in same_stage_cases]) if same_stage_cases else 180
    
    # Factor 2: Judge efficiency (if judge assigned)
    judge_factor = 1.0
    if case.assigned_judge_name:
        judge_perf = db.query(JudgePerformance).filter(
            JudgePerformance.judge_name == case.assigned_judge_name
        ).order_by(JudgePerformance.period.desc()).first()
        
        if judge_perf and judge_perf.avg_disposal_days:
            # Compare judge to court average
            court_avg = db.query(func.avg(Case.disposal_days)).filter(
                Case.court_name == case.court_name,
                Case.current_status == "Disposed"
            ).scalar() or 365
            
            judge_factor = judge_perf.avg_disposal_days / court_avg
            judge_factor = max(0.7, min(1.3, judge_factor))  # Bound between 0.7-1.3
    
    # Factor 3: Case complexity (based on reopening history)
    complexity_factor = 1.0
    if case.reopened_status == "REOPENED":
        complexity_factor = 1.5  # Reopened cases take 50% longer
    elif case.reopened_status == "CLOSED_AFTER_REOPENING":
        complexity_factor = 1.3
    
    # Factor 4: Hearing frequency pattern
    hearings = db.query(Hearing).filter(
        Hearing.cnr_number == cnr_number
    ).order_by(Hearing.business_on_date).all()
    
    hearing_gaps = []
    for i in range(1, len(hearings)):
        gap = (hearings[i].business_on_date - hearings[i-1].business_on_date).days
        if gap > 0:
            hearing_gaps.append(gap)
    
    hearing_freq_factor = 1.0
    if hearing_gaps:
        avg_gap = np.mean(hearing_gaps)
        if avg_gap > 60:  # Slow progress (>2 months between hearings)
            hearing_freq_factor = 1.4
        elif avg_gap < 30:  # Fast progress (<1 month between hearings)
            hearing_freq_factor = 0.8
    
    # Factor 5: Urgency score adjustment
    urgency_factor = 1.0
    if case.urgency_score:
        if case.urgency_score > 80:
            urgency_factor = 0.7  # High urgency = 30% faster
        elif case.urgency_score > 60:
            urgency_factor = 0.85
        elif case.urgency_score < 30:
            urgency_factor = 1.2  # Low urgency = 20% slower
    
    # Factor 6: Time of year (court vacation effect)
    current_month = datetime.now().month
    seasonal_factor = 1.0
    if current_month in [4, 5, 6, 12]:  # Common vacation months
        seasonal_factor = 1.15  # 15% slower during vacations
    
    # 3. Calculate weighted prediction
    base_prediction = stage_avg
    
    # Apply factors with different weights
    weighted_factors = {
        'stage_historical': 0.35,
        'judge_efficiency': 0.20,
        'case_complexity': 0.15,
        'hearing_frequency': 0.15,
        'urgency_score': 0.10,
        'seasonal': 0.05
    }
    
    adjusted_prediction = base_prediction * (
        (judge_factor * weighted_factors['judge_efficiency']) +
        (complexity_factor * weighted_factors['case_complexity']) +
        (hearing_freq_factor * weighted_factors['hearing_frequency']) +
        (urgency_factor * weighted_factors['urgency_score']) +
        (seasonal_factor * weighted_factors['seasonal']) +
        weighted_factors['stage_historical']  # stage_historical is baseline
    )
    
    predicted_days = int(max(30, adjusted_prediction))  # Minimum 30 days
    
    # 4. Calculate confidence based on data availability
    confidence_factors = []
    if same_stage_cases:
        confidence_factors.append(0.3)
    if case.assigned_judge_name and judge_perf:
        confidence_factors.append(0.25)
    if hearings:
        confidence_factors.append(0.2)
    if case.urgency_score is not None:
        confidence_factors.append(0.15)
    if case.reopened_status:
        confidence_factors.append(0.1)
    
    confidence = sum(confidence_factors) if confidence_factors else 0.5
    
    return {
        "cnr_number": cnr_number,
        "current_stage": case.current_stage,
        "predicted_disposal_days": predicted_days,
        "confidence": round(confidence, 2),
        "factors_applied": {
            "stage_historical_days": int(stage_avg),
            "judge_efficiency_factor": round(judge_factor, 2),
            "complexity_factor": round(complexity_factor, 2),
            "hearing_frequency_factor": round(hearing_freq_factor, 2),
            "urgency_factor": round(urgency_factor, 2),
            "seasonal_factor": round(seasonal_factor, 2)
        },
        "recommendation": generate_recommendation(
            predicted_days, 
            case.current_stage,
            judge_factor,
            hearing_freq_factor
        )
    }


def generate_recommendation(days: int, stage: str, judge_factor: float, hearing_factor: float) -> str:
    """Generate specific recommendations based on prediction factors."""
    recommendations = []
    
    if days > 365:
        recommendations.append("Case likely to exceed 1 year - consider priority listing")
    
    if judge_factor > 1.1:
        recommendations.append(f"Judge's average disposal time is {int((judge_factor-1)*100)}% above court average")
    
    if hearing_factor > 1.2:
        recommendations.append("Hearing gaps are long - request consecutive dates")
    
    if stage == "Evidence":
        recommendations.append("Evidence stage - consider pre-trial conferences to streamline")
    elif stage == "Arguments":
        recommendations.append("Arguments stage - ensure all documents are ready for final hearing")
    
    return " | ".join(recommendations) if recommendations else "Normal progression expected"


# ---------------------------------------------------------
# ENHANCED BOTTLENECK DETECTION
# ---------------------------------------------------------
'''
@router.get("/bottleneck-risk")
async def predict_bottlenecks(
    threshold_days: int = Query(180),
    db: Session = Depends(get_db),
):
    """
    Identify stages at risk using multiple metrics.
    """
    
    # Get stages with pending cases and multiple metrics
    stage_analysis = db.execute(text("""
        SELECT 
            c.current_stage,
            COUNT(c.id) as case_count,
            AVG(c.days_pending) as avg_days_pending,
            AVG(CASE WHEN c.urgency_score > 70 THEN 1 ELSE 0 END) as high_urgency_ratio,
            AVG(CASE WHEN c.reopened_status = 'REOPENED' THEN 1 ELSE 0 END) as reopened_ratio,
            AVG(c.disposal_days) as historical_avg_disposal
        FROM cases c
        WHERE c.current_status = 'Pending' 
          AND c.current_stage IS NOT NULL
        GROUP BY c.current_stage
        HAVING COUNT(c.id) > 5  -- Ignore stages with very few cases
        ORDER BY avg_days_pending DESC
    """)).fetchall()
    
    bottlenecks = []
    
    for stage, count, avg_days, urgency_ratio, reopened_ratio, historical_avg in stage_analysis:
        if avg_days and avg_days > threshold_days:
            
            # Calculate risk score (0-100)
            risk_score = min(100, int(
                (avg_days / 365) * 40 +  # Time factor (40% weight)
                (urgency_ratio or 0) * 20 +  # Urgency factor (20% weight)
                (reopened_ratio or 0) * 20 +  # Complexity factor (20% weight)
                (count / 100) * 20  # Volume factor (20% weight, normalized)
            ))
            
            risk_level = "Critical" if risk_score > 80 else "High" if risk_score > 60 else "Medium"
            
            bottlenecks.append({
                "stage": stage,
                "pending_cases": count,
                "avg_days_pending": int(avg_days),
                "historical_avg_disposal": int(historical_avg) if historical_avg else None,
                "high_urgency_cases": f"{int((urgency_ratio or 0)*100)}%",
                "reopened_cases": f"{int((reopened_ratio or 0)*100)}%",
                "risk_score": risk_score,
                "risk_level": risk_level,
                "recommended_actions": get_stage_specific_actions(stage, avg_days)
            })
    
    return {
        "threshold_days": threshold_days,
        "bottlenecks": bottlenecks,
        "total_bottlenecks": len(bottlenecks),
        "total_pending_cases": sum(b['pending_cases'] for b in bottlenecks)
    }

'''
def get_stage_specific_actions(stage: str, avg_days: float) -> list:
    """Get stage-specific recommendations."""
    actions = []
    
    if stage == "Evidence":
        actions = [
            "Implement case management hearings",
            "Set evidence completion deadlines",
            "Consider video-conferencing for witnesses"
        ]
    elif stage == "Arguments":
        actions = [
            "Schedule final hearing blocks",
            "Pre-circulate written submissions",
            "Limit adjournments strictly"
        ]
    elif stage == "Admission":
        actions = [
            "Screen for merit at admission stage",
            "Use summary judgment procedures",
            "Early referral to mediation"
        ]
    elif stage == "Orders/Judgement":
        actions = [
            "Set judgment writing timelines",
            "Assign dedicated judgment writing weeks",
            "Use standardized templates for common orders"
        ]
    else:
        actions = [
            "Review case listing practices",
            "Monitor individual case progress",
            "Implement early neutral evaluation"
        ]
    
    if avg_days > 365:
        actions.insert(0, "Create priority disposal list for oldest cases")
    
    return actions


# ---------------------------------------------------------
# NEXT HEARING DATE PREDICTION
# ---------------------------------------------------------

@router.get("/next-hearing/{cnr_number}")
async def predict_next_hearing(
    cnr_number: str,
    db: Session = Depends(get_db),
):
    """
    Predict next hearing date based on historical patterns.
    """
    
    case = db.query(Case).filter(Case.cnr_number == cnr_number).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    if case.current_status == "Disposed":
        return {"cnr_number": cnr_number, "prediction": "Case disposed", "next_hearing": None}
    
    # Get hearing history
    hearings = db.query(Hearing).filter(
        Hearing.cnr_number == cnr_number
    ).order_by(Hearing.business_on_date.desc()).limit(5).all()
    
    if len(hearings) < 2:
        # Insufficient data - use court average
        court_gap = db.execute(text("""
            SELECT AVG(gap_days) 
            FROM (
                SELECT EXTRACT(DAY FROM (h2.business_on_date - h1.business_on_date)) as gap_days
                FROM hearings h1
                JOIN hearings h2 ON h1.cnr_number = h2.cnr_number 
                    AND h2.business_on_date > h1.business_on_date
                WHERE h1.court_name = :court
                LIMIT 1000
            ) gaps
        """), {"court": case.court_name}).scalar() or 45
        
        predicted_gap = int(court_gap)
    else:
        # Calculate weighted average of gaps (more recent = higher weight)
        gaps = []
        weights = []
        for i in range(len(hearings)-1):
            gap = (hearings[i].business_on_date - hearings[i+1].business_on_date).days
            if gap > 0:
                gaps.append(gap)
                weights.append(i+1)  # Weight increases with recency
        
        if gaps:
            predicted_gap = int(np.average(gaps, weights=weights[:len(gaps)]))
        else:
            predicted_gap = 45
    
    # Adjust for stage
    if case.current_stage == "Arguments":
        predicted_gap = max(30, predicted_gap)  # Arguments should be frequent
    elif case.current_stage == "Evidence":
        predicted_gap = min(90, predicted_gap)  # Evidence shouldn't have huge gaps
    
    # Adjust for urgency
    if case.urgency_score and case.urgency_score > 70:
        predicted_gap = max(14, int(predicted_gap * 0.7))  # Minimum 2 weeks, 30% faster
    
    # Calculate predicted date
    last_hearing = hearings[0].business_on_date if hearings else datetime.now()
    predicted_date = last_hearing + timedelta(days=predicted_gap)
    
    # Avoid weekends
    if predicted_date.weekday() >= 5:  # Saturday or Sunday
        predicted_date += timedelta(days=(7 - predicted_date.weekday()))
    
    return {
        "cnr_number": cnr_number,
        "current_stage": case.current_stage,
        "last_hearing_date": last_hearing.date().isoformat() if hearings else None,
        "predicted_next_hearing": predicted_date.date().isoformat(),
        "predicted_gap_days": predicted_gap,
        "confidence": 0.7 if len(hearings) >= 3 else 0.5,
        "basis": f"Based on {len(hearings)} previous hearings" if hearings else "Based on court averages"
    }