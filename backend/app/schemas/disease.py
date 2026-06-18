from pydantic import BaseModel, ConfigDict


class DiseaseCreate(BaseModel):
    name: str
    specialist: str
    description: str | None = None
    recommended_tests: list[str] = []


class DiseaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    specialist: str
    description: str | None
    recommended_tests: list[str]


class DiseaseSymptomCreate(BaseModel):
    symptom: str


class DiseaseSymptomRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    disease_id: int
    symptom: str


class DiseaseMarkerCreate(BaseModel):
    analyte: str
    direction: str


class DiseaseMarkerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    disease_id: int
    analyte: str
    direction: str
