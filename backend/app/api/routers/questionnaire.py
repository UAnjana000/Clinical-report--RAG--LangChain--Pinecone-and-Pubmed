import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.ai.logic.abnormality import evaluate_report
from app.ai.logic.questionnaire import generate_questionnaire
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.questionnaire import QuestionnaireResponse
from app.models.report import Report
from app.models.user import User
from app.schemas.api import QuestionnaireBranchRead, QuestionnaireSubmitRequest
from app.schemas.questionnaire import QuestionnaireResponseRead

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/questionnaire", tags=["questionnaire"])


def _get_user_report(db: Session, report_id: int, user_id: int) -> Report:
    report = db.scalar(select(Report).where(Report.id == report_id, Report.user_id == user_id))
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    return report


@router.get("/{report_id}", response_model=list[QuestionnaireBranchRead])
def get_questions(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_user_report(db, report_id, current_user.id)
    findings = evaluate_report(db, report_id, current_user.gender)
    db.commit()
    branches = generate_questionnaire(findings)
    return [QuestionnaireBranchRead(finding=b.finding, questions=b.questions) for b in branches]


@router.post("", response_model=list[QuestionnaireResponseRead], status_code=status.HTTP_201_CREATED)
def submit_responses(
    body: QuestionnaireSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_user_report(db, body.report_id, current_user.id)
    if not body.responses:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="No responses provided")

    saved: list[QuestionnaireResponse] = []
    for item in body.responses:
        row = QuestionnaireResponse(
            user_id=current_user.id,
            report_id=body.report_id,
            finding=item.finding,
            question=item.question,
            answer=item.answer,
        )
        db.add(row)
        saved.append(row)

    try:
        db.commit()
        for row in saved:
            db.refresh(row)
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Questionnaire save failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to save responses") from exc
    return saved
