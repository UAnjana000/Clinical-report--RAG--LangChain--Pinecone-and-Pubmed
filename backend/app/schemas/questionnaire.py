from datetime import datetime

from pydantic import BaseModel, ConfigDict


class QuestionnaireResponseCreate(BaseModel):
    report_id: int | None = None
    finding: str
    question: str
    answer: str | None = None


class QuestionnaireResponseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    report_id: int | None
    finding: str
    question: str
    answer: str | None
    created_at: datetime
