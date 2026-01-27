# backend/app/api/export.py

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import io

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
from app.api.auth import get_current_user

router = APIRouter()

def normalize_name(name: str) -> str:
    return (
        name.upper()
        .replace(".", "")
        .replace(",", "")
        .replace(" ", "")
        .strip()
    )

# 1. EXPORT CASE SEARCH (CNR) → PDF

@router.get("/search/cnr/{cnr_number}/pdf")
async def export_case_by_cnr_pdf(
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

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 40

    # Title
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, f"Case Report – {case.cnr_number}")
    y -= 30

    # Case details
    pdf.setFont("Helvetica", 10)
    fields = [
        ("Case Number", case.case_number),
        ("Case Type", case.case_type),
        ("Court", case.court_name),
        ("Status", case.current_status),
        ("Current Stage", case.current_stage),
        ("Date Filed", case.date_filed),
        ("Decision Date", case.decision_date),
        ("Days Pending", case.days_pending),
        ("Disposal Days", case.disposal_days),
        ("Urgency Score", case.urgency_score),
        ("Nature of Disposal", case.nature_of_disposal_outcome),
    ]

    for label, value in fields:
        if y < 60:
            pdf.showPage()
            y = height - 40
            pdf.setFont("Helvetica", 10)
        pdf.drawString(40, y, f"{label}: {value if value is not None else '—'}")
        y -= 14

    # Hearings
    y -= 20
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(40, y, "Hearing History")
    y -= 20
    pdf.setFont("Helvetica", 9)

    for h in hearings:
        if y < 60:
            pdf.showPage()
            y = height - 40
            pdf.setFont("Helvetica", 9)

        pdf.drawString(
            40,
            y,
            f"{h.business_on_date} | {h.stage} | {h.purpose_of_hearing}",
        )
        y -= 12

    pdf.showPage()
    pdf.save()
    buffer.seek(0)

    return Response(
        buffer.getvalue(),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=case_{cnr_number}.pdf"
        },
    )


# 2. EXPORT JUDGE SEARCH → PDF

@router.get("/search/judge/{judge_id}/pdf")
async def export_judge_profile_pdf(
    judge_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    judge = db.query(Judge).filter(Judge.id == judge_id).first()
    if not judge:
        raise HTTPException(status_code=404, detail="Judge not found")

    user = db.query(User).filter(User.id == judge.user_id).first()

    performance = (
        db.query(JudgePerformance)
        .filter(
            normalize_name(JudgePerformance.judge_name)
            == normalize_name(judge.name)
        )
        .first()
    )

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    y = A4[1] - 40

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, f"Judge Profile – {judge.name}")
    y -= 30

    pdf.setFont("Helvetica", 11)
    pdf.drawString(40, y, f"Court: {user.court if user else '—'}")
    y -= 15
    pdf.drawString(40, y, f"Specialization: {user.specialization if user else '—'}")
    y -= 30

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(40, y, "Performance Metrics")
    y -= 20
    pdf.setFont("Helvetica", 10)

    if performance:
        metrics = [
            ("Efficiency Score", performance.efficiency_score),
            ("Cases Disposed", performance.cases_disposed),
            ("Pending Cases", performance.pending_cases),
            ("Clearance Rate", performance.clearance_rate),
            ("Avg Disposal Days", performance.avg_disposal_days),
        ]
        for label, value in metrics:
            pdf.drawString(40, y, f"{label}: {value}")
            y -= 14
    else:
        pdf.drawString(40, y, "Performance data not found")

    pdf.showPage()
    pdf.save()
    buffer.seek(0)

    return Response(
        buffer.getvalue(),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=judge_{judge.id}.pdf"
        },
    )


# 3. EXPORT LAWYER SEARCH → PDF

@router.get("/search/lawyer/{lawyer_id}/pdf")
async def export_lawyer_profile_pdf(
    lawyer_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lawyer = db.query(Lawyer).filter(Lawyer.id == lawyer_id).first()
    if not lawyer:
        raise HTTPException(status_code=404, detail="Lawyer not found")

    user = db.query(User).filter(User.id == lawyer.user_id).first()

    performance = (
        db.query(LawyerPerformance)
        .filter(
            normalize_name(LawyerPerformance.lawyer_name)
            == normalize_name(lawyer.name)
        )
        .first()
    )

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    y = A4[1] - 40

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, f"Lawyer Profile – {lawyer.name}")
    y -= 30

    pdf.setFont("Helvetica", 11)
    pdf.drawString(40, y, f"Firm: {user.firm_name if user else '—'}")
    y -= 15
    pdf.drawString(40, y, f"Practice Areas: {user.practice_areas if user else '—'}")
    y -= 30

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(40, y, "Performance Metrics")
    y -= 20
    pdf.setFont("Helvetica", 10)

    if performance:
        metrics = [
            ("Active Cases", performance.active_cases),
            ("Success Rate", performance.success_rate),
            ("Years Experience", performance.years_experience),
        ]
        for label, value in metrics:
            pdf.drawString(40, y, f"{label}: {value}")
            y -= 14
    else:
        pdf.drawString(40, y, "Performance data not found")

    pdf.showPage()
    pdf.save()
    buffer.seek(0)

    return Response(
        buffer.getvalue(),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=lawyer_{lawyer.id}.pdf"
        },
    )
