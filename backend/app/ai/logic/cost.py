"""Test cost math. PURE PYTHON — never an LLM call.

Resolves recommended test names against the TestCatalog and sums cost/turnaround.
Cost values in the catalog are illustrative pending clinical/commercial review.
"""

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import TestCatalog


@dataclass
class TestCostItem:
    test: str
    cost_inr: float | None
    turnaround: str | None
    matched: bool


@dataclass
class CostBreakdown:
    items: list[TestCostItem] = field(default_factory=list)
    total_cost_inr: float = 0.0
    test_count: int = 0


def _match_catalog(db: Session, name: str) -> TestCatalog | None:
    """Match by exact name first, then a loose case-insensitive contains."""
    exact = db.scalar(select(TestCatalog).where(TestCatalog.test == name))
    if exact:
        return exact
    needle = name.strip().lower()
    for row in db.scalars(select(TestCatalog)).all():
        catalog_name = row.test.lower()
        if needle in catalog_name or catalog_name in needle:
            return row
    return None


def price_tests(db: Session, test_names: list[str]) -> CostBreakdown:
    breakdown = CostBreakdown()
    seen: set[str] = set()
    for name in test_names:
        key = name.strip().lower()
        if key in seen:
            continue
        seen.add(key)

        row = _match_catalog(db, name)
        if row:
            breakdown.items.append(
                TestCostItem(test=row.test, cost_inr=row.cost_inr, turnaround=row.turnaround, matched=True)
            )
            breakdown.total_cost_inr += row.cost_inr
        else:
            breakdown.items.append(TestCostItem(test=name, cost_inr=None, turnaround=None, matched=False))

    breakdown.test_count = len(breakdown.items)
    return breakdown
