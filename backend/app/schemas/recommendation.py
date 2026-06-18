from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RecommendationCreate(BaseModel):
    report_id: int | None = None
    disease_id: int | None = None
    recommendation_type: str
    content: str
    burden_score: float | None = None
    priority: str | None = None


class RecommendationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    report_id: int | None
    disease_id: int | None
    recommendation_type: str
    content: str
    burden_score: float | None
    priority: str | None
    created_at: datetime
