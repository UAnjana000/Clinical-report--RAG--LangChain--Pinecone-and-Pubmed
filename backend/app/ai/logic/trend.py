"""Trend direction analysis. PURE PYTHON — never an LLM call.

Compares the latest value per analyte against prior TrendHistory entries.
"""

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.trend import TrendHistory

# Relative change below this fraction is treated as stable.
_STABLE_BAND = 0.05


@dataclass
class TrendResult:
    analyte: str
    direction: str  # increasing | decreasing | stable | insufficient_data
    latest: float | None
    previous: float | None


def _direction(latest: float, previous: float) -> str:
    if previous == 0:
        return "increasing" if latest > 0 else "stable"
    change = (latest - previous) / abs(previous)
    if change > _STABLE_BAND:
        return "increasing"
    if change < -_STABLE_BAND:
        return "decreasing"
    return "stable"


def analyze_trends(db: Session, user_id: int, analytes: list[str]) -> list[TrendResult]:
    results: list[TrendResult] = []
    for analyte in analytes:
        rows = db.scalars(
            select(TrendHistory)
            .where(TrendHistory.user_id == user_id, TrendHistory.analyte == analyte)
            .order_by(TrendHistory.recorded_at.desc())
        ).all()

        if len(rows) < 2:
            latest = rows[0].value if rows else None
            results.append(TrendResult(analyte=analyte, direction="insufficient_data", latest=latest, previous=None))
            continue

        latest, previous = rows[0].value, rows[1].value
        results.append(
            TrendResult(analyte=analyte, direction=_direction(latest, previous), latest=latest, previous=previous)
        )
    return results
