from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MedicalValueCreate(BaseModel):
    analyte: str
    value: float
    unit: str
    status: str = "normal"
    reference_low: float | None = None
    reference_high: float | None = None
    recorded_at: datetime | None = None


class MedicalValueRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int
    analyte: str
    value: float
    unit: str
    status: str
    reference_low: float | None
    reference_high: float | None
    recorded_at: datetime
