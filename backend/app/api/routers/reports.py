import logging
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.config import get_settings
from app.database.session import get_db
from app.models.medical import MedicalValue
from app.models.report import Report, ReportFile
from app.models.trend import TrendHistory
from app.models.user import User
from app.schemas.medical import MedicalValueRead
from app.schemas.report import ReportRead
from app.services.medical_parser import parse_medical_text, parse_reference
from app.services.ocr import UnreadableFileError, extract_text

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reports", tags=["reports"])

ALLOWED_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/jpg",
    "image/png",
}
ALLOWED_EXT = {".pdf", ".jpg", ".jpeg", ".png"}


def _ensure_upload_dir() -> Path:
    settings = get_settings()
    path = Path(settings.UPLOAD_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


@router.get("", response_model=list[ReportRead])
def list_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.scalars(
        select(Report).where(Report.user_id == current_user.id).order_by(Report.uploaded_at.desc())
    ).all()


@router.get("/{report_id}", response_model=ReportRead)
def get_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.scalar(select(Report).where(Report.id == report_id, Report.user_id == current_user.id))
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    return report


@router.post("", status_code=status.HTTP_201_CREATED)
def upload_report(
    file: UploadFile = File(...),
    title: str = Form(...),
    report_type: str | None = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content_type = (file.content_type or "").lower()
    ext = Path(file.filename or "").suffix.lower()
    if content_type not in ALLOWED_TYPES and ext not in ALLOWED_EXT:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Unsupported file type. Allowed: PDF, JPG, PNG.",
        )

    upload_dir = _ensure_upload_dir()
    safe_name = f"{uuid.uuid4().hex}{ext or '.bin'}"
    dest = upload_dir / safe_name

    try:
        content = file.file.read()
        dest.write_bytes(content)
    except OSError as exc:
        logger.error("File save failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to save file") from exc

    report = Report(user_id=current_user.id, title=title, report_type=report_type, status="processing")
    db.add(report)
    db.flush()

    report_file = ReportFile(
        report_id=report.id,
        filename=file.filename or safe_name,
        file_path=str(dest),
        content_type=content_type or None,
        size=len(content),
    )
    db.add(report_file)

    try:
        raw_text = extract_text(str(dest), content_type)
        parsed = parse_medical_text(raw_text)
    except UnreadableFileError as exc:
        report.status = "failed"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not extract medical values from file: {exc}",
        ) from exc

    if not parsed:
        report.status = "failed"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No medical test values could be parsed from the uploaded file.",
        )

    medical_values: list[MedicalValue] = []
    for item in parsed:
        ref_low, ref_high = parse_reference(item.reference)
        mv = MedicalValue(
            report_id=report.id,
            analyte=item.test,
            value=item.value,
            unit=item.unit,
            reference_low=ref_low,
            reference_high=ref_high,
        )
        db.add(mv)
        medical_values.append(mv)

        db.add(
            TrendHistory(
                user_id=current_user.id,
                analyte=item.test,
                value=item.value,
                unit=item.unit,
            )
        )

    report.status = "ready"
    try:
        db.commit()
        db.refresh(report)
        for mv in medical_values:
            db.refresh(mv)
    except SQLAlchemyError as exc:
        db.rollback()
        if dest.exists():
            os.remove(dest)
        logger.error("Report persistence failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to save report data") from exc

    return {
        "report": ReportRead.model_validate(report),
        "medical_values": [MedicalValueRead.model_validate(mv) for mv in medical_values],
        "parsed_count": len(medical_values),
    }
