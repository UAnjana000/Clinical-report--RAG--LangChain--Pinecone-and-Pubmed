import logging
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.vitals import Vital
from app.schemas.vitals import VitalCreate, VitalRead

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/vitals", tags=["vitals"])


@router.post("", response_model=VitalRead, status_code=status.HTTP_201_CREATED)
def create_vital(
    body: VitalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = body.model_dump(exclude_unset=True)
    recorded_at = data.pop("recorded_at", None) or datetime.now(UTC)

    # Auto-compute BMI when height (cm) and weight (kg) are provided.
    height = data.get("height")
    weight = data.get("weight")
    if height and weight and not data.get("bmi"):
        height_m = height / 100 if height > 3 else height
        if height_m > 0:
            data["bmi"] = round(weight / (height_m**2), 2)

    vital = Vital(user_id=current_user.id, recorded_at=recorded_at, **data)
    try:
        db.add(vital)
        db.commit()
        db.refresh(vital)
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Vital create failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to save vitals") from exc
    return vital


@router.get("", response_model=list[VitalRead])
def list_vitals(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.scalars(
        select(Vital).where(Vital.user_id == current_user.id).order_by(Vital.recorded_at.desc())
    ).all()
