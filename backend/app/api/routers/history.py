from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.report import Report
from app.models.trend import TrendHistory
from app.models.user import User
from app.schemas.report import ReportRead
from app.services.trends import TREND_ANALYTES, analyze_clinical_trends

router = APIRouter(prefix="/history", tags=["history"])


@router.get("/reports", response_model=list[ReportRead])
def report_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.scalars(
        select(Report).where(Report.user_id == current_user.id).order_by(Report.uploaded_at.desc())
    ).all()


@router.get("/trends")
def trend_series(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    summaries = analyze_clinical_trends(db, current_user.id, list(TREND_ANALYTES.keys()))

    series: dict[str, list[dict]] = {}
    for key, canonical in TREND_ANALYTES.items():
        rows = db.scalars(
            select(TrendHistory)
            .where(TrendHistory.user_id == current_user.id, TrendHistory.analyte == canonical)
            .order_by(TrendHistory.recorded_at.asc())
        ).all()
        series[key] = [
            {
                "value": r.value,
                "unit": r.unit,
                "status": r.status,
                "recorded_at": r.recorded_at.isoformat() if r.recorded_at else None,
            }
            for r in rows
        ]

    return {"summaries": summaries, "series": series}
