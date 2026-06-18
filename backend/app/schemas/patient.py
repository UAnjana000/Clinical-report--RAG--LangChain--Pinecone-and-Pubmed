from pydantic import BaseModel, EmailStr


class PatientUpdate(BaseModel):
    name: str | None = None
    age: int | None = None
    gender: str | None = None
    height: float | None = None
    weight: float | None = None
    city: str | None = None
    state: str | None = None
