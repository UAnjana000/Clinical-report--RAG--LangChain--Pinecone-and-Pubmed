from datetime import datetime

from pydantic import BaseModel, ConfigDict


class VitalCreate(BaseModel):
    height: float | None = None
    weight: float | None = None
    bmi: float | None = None
    bp_systolic: float | None = None
    bp_diastolic: float | None = None
    heart_rate: float | None = None
    temperature: float | None = None
    spo2: float | None = None
    blood_sugar: float | None = None
    respiratory_rate: float | None = None
    recorded_at: datetime | None = None


class VitalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    recorded_at: datetime
    height: float | None
    weight: float | None
    bmi: float | None
    bp_systolic: float | None
    bp_diastolic: float | None
    heart_rate: float | None
    temperature: float | None
    spo2: float | None
    blood_sugar: float | None
    respiratory_rate: float | None
