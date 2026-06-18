from sqlalchemy import Float, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base


class ReferenceRange(Base):
    __tablename__ = "reference_ranges"
    __table_args__ = (
        UniqueConstraint("analyte", "sex_scope", name="uq_reference_ranges_analyte_sex"),
        Index("ix_reference_ranges_analyte", "analyte"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analyte: Mapped[str] = mapped_column(String(100), nullable=False)
    unit: Mapped[str] = mapped_column(String(50), nullable=False)
    low: Mapped[float | None] = mapped_column(Float, nullable=True)
    high: Mapped[float | None] = mapped_column(Float, nullable=True)
    sex_scope: Mapped[str] = mapped_column(String(10), nullable=False, default="any")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[str | None] = mapped_column(String(50), nullable=True)
