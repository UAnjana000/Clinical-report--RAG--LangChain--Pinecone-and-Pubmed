from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TrendHistoryCreate(BaseModel):
    analyte: str
    value: float
    unit: str
    status: str = "normal"
    recorded_at: datetime | None = None


class TrendHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    analyte: str
    value: float
    unit: str
    status: str
    recorded_at: datetime
