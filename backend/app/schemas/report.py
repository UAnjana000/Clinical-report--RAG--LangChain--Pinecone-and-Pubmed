from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReportCreate(BaseModel):
    title: str
    report_type: str | None = None
    status: str = "pending"


class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    report_type: str | None
    status: str
    uploaded_at: datetime


class ReportFileCreate(BaseModel):
    filename: str
    file_path: str
    content_type: str | None = None
    size: int | None = None


class ReportFileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int
    filename: str
    file_path: str
    content_type: str | None
    size: int | None
    uploaded_at: datetime
