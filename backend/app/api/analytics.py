# backend/app/api/analytics.py

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
import statistics

from app.core.database import get_db
from app.models.database_models import (
    Case, Hearing, CourtMetrics
)
from app.utils.cache_manager import cache_manager

router = APIRouter()

def _severity_by_days(days: float) -> str:
    if days >= 365:
        return "critical"
    if days >= 180:
        return "high"
    if days >= 90:
        return "medium"
    return "low"

# Tab 1: CASE FUNNEL (from hearings table stages)

@router.get("/case-funnel")
async def case_funnel(
    year: Optional[int] = Query(None),
    court: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    latest_hearing_sq = (
        db.query(
            Hearing.cnr_number.label("cnr_number"),
            func.max(Hearing.id).label("latest_id"),
        )
        .filter(Hearing.stage.isnot(None))
        .group_by(Hearing.cnr_number)
        .subquery()
    )

    query = (
        db.query(
            Hearing.stage,
            func.count().label("case_count"),
        )
        .join(
            latest_hearing_sq,
            Hearing.id == latest_hearing_sq.c.latest_id,
        )
    )

    if year:
        query = query.filter(extract("year", Hearing.sync_date) == year)

    if court:
        query = query.filter(Hearing.court_name.ilike(f"%{court}%"))

    rows = query.group_by(Hearing.stage).all()

    total_cases = sum(r.case_count for r in rows)

    stages = [
        {
            "stage": stage,
            "case_count": count,
            "percentage": round((count / total_cases) * 100, 2)
            if total_cases else 0,
        }
        for stage, count in rows
    ]

    stages.sort(key=lambda x: x["case_count"], reverse=True)

    return {
        "total_cases": total_cases,
        "stages": stages,
        "note": "Stage derived from latest hearing record per case",
    }


@router.get("/stage-duration-analysis")
async def stage_duration_analysis(
    year: Optional[int] = Query(None),
    court: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):

    query = db.query(
        Hearing.stage,
        func.count(Hearing.id).label("hearing_count"),
    ).filter(
        Hearing.stage.isnot(None)
    )

    if year:
        query = query.filter(extract("year", Hearing.sync_date) == year)

    if court:
        query = query.filter(Hearing.court_name.ilike(f"%{court}%"))

    rows = query.group_by(Hearing.stage).all()

    analysis = []

    # Conservative assumption: ~30 days per hearing gap
    AVG_GAP_DAYS = 30

    for stage, hearing_count in rows:
        estimated_days = hearing_count * AVG_GAP_DAYS

        analysis.append({
            #cnr
            "stage": stage,
            "estimated_avg_days_in_stage": estimated_days,
            "hearing_count": hearing_count,
            "severity": _severity_by_days(estimated_days),
        })

    analysis.sort(
        key=lambda x: x["estimated_avg_days_in_stage"],
        reverse=True
    )

    return {
        "stages": analysis,
        "note": "Duration estimated using hearing frequency due to inconsistent date fields",
    }

# Tab 2: COURT PERFORMANCE (from court_metrics table)
@router.get("/court-performance")
async def court_performance(
    year: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):

    query = db.query(CourtMetrics).filter(
        CourtMetrics.metric_type == "monthly_performance"
    )

    if year:
        query = query.filter(CourtMetrics.year == year)

    metrics = query.order_by(
        CourtMetrics.year.asc(),
        CourtMetrics.month.asc()
    ).all()

    if not metrics:
        return {
            "metrics": [],
            "summary": None,
            "note": "No court_metrics data available for selected filters",
        }

    total_filed = sum(m.cases_filed for m in metrics)
    total_disposed = sum(m.cases_disposed for m in metrics)
    total_months = len(metrics) if metrics else 1

    # Calculate average clearance rate
    clearance_rates = [m.clearance_rate for m in metrics if m.clearance_rate is not None]
    avg_clearance_rate = statistics.mean(clearance_rates) if clearance_rates else 0
    
    # Calculate average disposal days
    disposal_days = [m.avg_disposal_days for m in metrics if m.avg_disposal_days is not None]
    avg_disposal_days = statistics.mean(disposal_days) if disposal_days else 0
    # Build time series
    time_series = []
    for m in metrics:
        time_series.append({
            "period": f"{m.year}-{m.month:02d}",
            "cases_filed": m.cases_filed,
            "cases_disposed": m.cases_disposed,
            "pending_cases": m.pending_cases,
            "clearance_rate": round(m.clearance_rate, 2) if m.clearance_rate else None,
            "avg_disposal_days": round(m.avg_disposal_days, 1) if m.avg_disposal_days else None,
        })

    latest = metrics[-1]

    summary = {
        "latest_period": f"{latest.year}-{latest.month:02d}",
        "cases_filed": round(total_filed / total_months, 0),  # Average per month
        "cases_disposed": round(total_disposed / total_months, 2),  # Average per month
        "pending_cases": latest.pending_cases, 
        "clearance_rate": round(avg_clearance_rate, 2),  # Average of all months
        "avg_disposal_days": round(avg_disposal_days, 1),  # Average of all months
    }

    insights = []

    if latest.clearance_rate is not None:
        if latest.clearance_rate >= 80:
            insights.append("High clearance efficiency observed.")
        elif latest.clearance_rate >= 60:
            insights.append("Moderate clearance efficiency.")
        else:
            insights.append("Low clearance efficiency compared to historical norms.")

    if latest.avg_disposal_days is not None:
        if latest.avg_disposal_days > 365:
            insights.append("Average disposal time exceeds one year.")
        elif latest.avg_disposal_days > 180:
            insights.append("Average disposal time between six months and one year.")
        else:
            insights.append("Average disposal time within reasonable bounds.")

    return {
        "summary": summary,
        "time_series": time_series,
        "insights": insights,
        "note": "All metrics sourced from court_metrics table",
    }


# Tab 3: FILING YEAR vs AVG DISPOSAL DAYS
@router.get("/filing-vs-disposal")
async def filing_vs_disposal(
    court: Optional[str] = Query(None),
    case_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):

    query = db.query(
        Case.filing_year,
        func.avg(Case.disposal_days).label("avg_disposal"),
        func.count(Case.id).label("case_count"),
    ).filter(
        Case.current_status == "Disposed",
        Case.disposal_days.isnot(None),
        Case.filing_year.isnot(None),
    )

    if court:
        query = query.filter(Case.court_name.ilike(f"%{court}%"))
    if case_type:
        query = query.filter(Case.case_type == case_type)

    rows = (
        query.group_by(Case.filing_year)
        .order_by(Case.filing_year.asc())
        .all()
    )

    if not rows:
        return {
            "trend": [],
            "summary": None,
            "note": "No disposed cases available for selected filters",
        }

    trend = []
    for year, avg_days, count in rows:
        trend.append({
            "filing_year": year,
            "avg_disposal_days": round(avg_days, 1),
            "disposed_cases": count,
        })

    # Year-over-year change
    yoy = []
    for i in range(1, len(trend)):
        prev = trend[i - 1]["avg_disposal_days"]
        curr = trend[i]["avg_disposal_days"]

        change_pct = ((curr - prev) / prev * 100) if prev > 0 else None
        yoy.append({
            "from_year": trend[i - 1]["filing_year"],
            "to_year": trend[i]["filing_year"],
            "change_pct": round(change_pct, 1) if change_pct is not None else None,
            "direction": "increase" if change_pct and change_pct > 0 else "decrease",
        })

    # Overall narrative
    overall_avg = statistics.mean([t["avg_disposal_days"] for t in trend])

    summary = {
        "years_covered": len(trend),
        "latest_year": trend[-1]["filing_year"],
        "latest_avg_disposal": trend[-1]["avg_disposal_days"],
        "overall_avg_disposal_days": round(overall_avg, 1),
        "trend_direction": (
            "improving"
            if len(trend) >= 2 and trend[-1]["avg_disposal_days"] < trend[0]["avg_disposal_days"]
            else "worsening"
        ),
    }

    return {
        "trend": trend,
        "yoy_change": yoy,
        "summary": summary,
        "note": "Disposed cases only; averages computed per filing year",
    }

# Tab 4: STAGE TRANSITION SANKEY

@router.get("/stage-transition-sankey")
async def stage_transition_sankey(
    year: Optional[int] = Query(None),
    court: Optional[str] = Query(None),
    limit_cases: int = Query(2000, ge=500, le=5000),
    db: Session = Depends(get_db),
):
    query = db.query(
        Hearing.cnr_number,
        Hearing.stage,
        Hearing.business_on_date,
    ).filter(
        Hearing.stage.isnot(None),
        Hearing.business_on_date.isnot(None),
    )

    if year:
        query = query.filter(extract("year", Hearing.business_on_date) == year)

    if court:
        query = query.filter(Hearing.court_name.ilike(f"%{court}%"))

    hearings = (
        query
        .order_by(
            Hearing.cnr_number.asc(),
            Hearing.business_on_date.asc()
        )
        .limit(limit_cases * 10)
        .all()
    )

    # Group stages by case
    by_case: Dict[str, List[str]] = {}

    for cnr, stage, _ in hearings:
        by_case.setdefault(cnr, []).append(stage)

    # Count transitions
    transition_counts: Dict[str, int] = {}

    for stages in by_case.values():
        for i in range(1, len(stages)):
            prev_stage = stages[i - 1]
            curr_stage = stages[i]

            if prev_stage == curr_stage:
                continue

            key = f"{prev_stage}→{curr_stage}"
            transition_counts[key] = transition_counts.get(key, 0) + 1

    if not transition_counts:
        return {
            "nodes": [],
            "links": [],
            "summary": None,
            "note": "No stage transitions available",
        }

    # Build Sankey nodes
    all_stages = set()
    for k in transition_counts:
        src, tgt = k.split("→")
        all_stages.add(src)
        all_stages.add(tgt)

    stage_list = sorted(all_stages)
    index = {stage: i for i, stage in enumerate(stage_list)}

    nodes = [{"id": index[s], "name": s} for s in stage_list]

    # Build Sankey links
    links = []
    for k, count in transition_counts.items():
        src, tgt = k.split("→")
        links.append({
            "source": index[src],
            "target": index[tgt],
            "value": count,
            "transition": k,
        })

    links.sort(key=lambda x: x["value"], reverse=True)

    return {
        "nodes": nodes,
        "links": links,
        "summary": {
            "total_transitions": sum(transition_counts.values()),
            "unique_transitions": len(transition_counts),
            "most_common_transition": max(
                transition_counts.items(), key=lambda x: x[1]
            )[0],
        },
        "note": "Transitions derived from chronological hearing order",
    }


# HOME PAGE SUMMARY METRICS

from sqlalchemy import func
@router.get("/summary")
async def analytics_summary(db: Session = Depends(get_db)):
    from sqlalchemy import func
    from datetime import datetime, timedelta

    one_year_ago = datetime.utcnow() - timedelta(days=365)

    total_cases = db.query(func.count(Case.id)).scalar()

    pending_cases = db.query(func.count(Case.id)).filter(
        Case.current_status == "Pending"
    ).scalar()

    disposed_cases = db.query(func.count(Case.id)).filter(
        Case.current_status == "Disposed"
    ).scalar()

    avg_days_pending = db.query(func.avg(Case.days_pending)).filter(
        Case.current_status == "Pending",
        Case.days_pending.isnot(None)
    ).scalar()

    long_pending = db.query(func.count(Case.id)).filter(
        Case.current_status == "Pending",
        Case.days_pending > 365
    ).scalar()

    # Bottleneck stage
    bottleneck = (
        db.query(
            Case.current_stage,
            func.avg(Case.days_pending).label("avg_days")
        )
        .filter(
            Case.current_status == "Pending",
            Case.current_stage.isnot(None),
            Case.days_pending.isnot(None)
        )
        .group_by(Case.current_stage)
        .order_by(func.avg(Case.days_pending).desc())
        .first()
    )

    return {
        "total_cases": total_cases or 0,
        "pending_cases": pending_cases or 0,
        "disposed_cases": disposed_cases or 0,
        "avg_days_pending": round(avg_days_pending or 0, 1),
        "pending_over_1_year": long_pending or 0,
        "bottleneck_stage": bottleneck[0] if bottleneck else None,
        "bottleneck_avg_days": round(bottleneck[1], 1) if bottleneck else None,
    }