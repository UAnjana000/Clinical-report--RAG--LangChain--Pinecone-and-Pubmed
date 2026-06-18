from sqlalchemy import ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class Disease(Base):
    __tablename__ = "diseases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    specialist: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommended_tests: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    symptoms: Mapped[list["DiseaseSymptom"]] = relationship(
        back_populates="disease", cascade="all, delete-orphan"
    )
    markers: Mapped[list["DiseaseMarker"]] = relationship(
        back_populates="disease", cascade="all, delete-orphan"
    )


class DiseaseSymptom(Base):
    __tablename__ = "disease_symptoms"
    __table_args__ = (Index("ix_disease_symptoms_disease_id", "disease_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id", ondelete="CASCADE"), nullable=False)
    symptom: Mapped[str] = mapped_column(String(255), nullable=False)

    disease: Mapped["Disease"] = relationship(back_populates="symptoms")


class DiseaseMarker(Base):
    __tablename__ = "disease_markers"
    __table_args__ = (Index("ix_disease_markers_disease_id", "disease_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    disease_id: Mapped[int] = mapped_column(ForeignKey("diseases.id", ondelete="CASCADE"), nullable=False)
    analyte: Mapped[str] = mapped_column(String(100), nullable=False)
    direction: Mapped[str] = mapped_column(String(20), nullable=False)

    disease: Mapped["Disease"] = relationship(back_populates="markers")
