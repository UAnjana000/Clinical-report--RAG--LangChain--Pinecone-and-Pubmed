from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base


class TestCatalog(Base):
    __tablename__ = "test_catalog"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    test: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    cost_inr: Mapped[float] = mapped_column(Float, nullable=False)
    observed_range: Mapped[str | None] = mapped_column(String(100), nullable=True)
    turnaround: Mapped[str] = mapped_column(String(50), nullable=False)
    confidence: Mapped[str | None] = mapped_column(String(50), nullable=True)
