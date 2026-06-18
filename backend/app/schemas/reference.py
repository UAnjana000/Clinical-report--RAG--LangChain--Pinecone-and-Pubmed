from pydantic import BaseModel, ConfigDict


class ReferenceRangeCreate(BaseModel):
    analyte: str
    unit: str
    low: float | None = None
    high: float | None = None
    sex_scope: str = "any"
    notes: str | None = None
    confidence: str | None = None


class ReferenceRangeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    analyte: str
    unit: str
    low: float | None
    high: float | None
    sex_scope: str
    notes: str | None
    confidence: str | None
