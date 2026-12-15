from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: int | None = None
    gender: str | None = None
    height: float | None = None
    weight: float | None = None
    city: str | None = None
    state: str | None = None
    password: str


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    age: int | None
    gender: str | None
    height: float | None
    weight: float | None
    city: str | None
    state: str | None
    is_active: bool
    is_guest: bool
    created_at: datetime
    updated_at: datetime
