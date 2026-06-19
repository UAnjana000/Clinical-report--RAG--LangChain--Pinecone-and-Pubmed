import asyncio
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.errors import AIServiceError
from app.ai.graph.build import run_analysis
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.report import Report
from app.models.user import User
from app.schemas.api import AnalysisRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("")
async def run_report_analysis(
    body: AnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.scalar(
        select(Report).where(Report.id == body.report_id, Report.user_id == current_user.id)
    )
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    if report.status != "ready":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Report is not ready for analysis (status: {report.status})",
        )

    try:
        result = await asyncio.to_thread(run_analysis, current_user.id, body.report_id)
    except AIServiceError as exc:
        logger.error("Analysis service error: %s", exc)
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Analysis failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Analysis failed") from exc

    return result
