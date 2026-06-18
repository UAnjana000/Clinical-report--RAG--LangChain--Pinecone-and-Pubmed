from pydantic import BaseModel, ConfigDict


class TestCatalogCreate(BaseModel):
    test: str
    cost_inr: float
    observed_range: str | None = None
    turnaround: str
    confidence: str | None = None


class TestCatalogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    test: str
    cost_inr: float
    observed_range: str | None
    turnaround: str
    confidence: str | None
