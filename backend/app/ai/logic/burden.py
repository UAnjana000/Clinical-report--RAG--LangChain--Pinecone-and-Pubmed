"""Burden analysis. PURE PYTHON — never an LLM call.

Weighted formula and caps are project-defined tunable constants (clinical spec
section 5), not clinical values.

    Burden = cost_weight*cost_norm + time_weight*time_norm + test_weight*test_norm
"""

from dataclasses import dataclass

COST_WEIGHT = 0.5
TIME_WEIGHT = 0.3
TEST_WEIGHT = 0.2

COST_CAP = 3000.0  # INR
TIME_CAP = 5.0  # days
TEST_COUNT_CAP = 6.0

LOW_THRESHOLD = 0.33
HIGH_THRESHOLD = 0.66


def turnaround_to_days(turnaround: str | None) -> int:
    """Map a catalog turnaround string to days for time normalization."""
    if not turnaround:
        return 1
    t = turnaround.lower()
    if "1" in t and "2" in t:  # "1-2 days"
        return 2
    if "next" in t:
        return 1
    if "same" in t:
        return 0
    return 1


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def classify(score: float) -> str:
    if score < LOW_THRESHOLD:
        return "Low"
    if score <= HIGH_THRESHOLD:
        return "Medium"
    return "High"


@dataclass
class BurdenResult:
    score: float
    classification: str
    total_cost_inr: float
    total_time_days: int
    test_count: int


def compute_burden(total_cost_inr: float, turnarounds: list[str | None], test_count: int) -> BurdenResult:
    total_time_days = sum(turnaround_to_days(t) for t in turnarounds)

    cost_norm = _clamp01(total_cost_inr / COST_CAP)
    time_norm = _clamp01(total_time_days / TIME_CAP)
    test_norm = _clamp01(test_count / TEST_COUNT_CAP)

    score = COST_WEIGHT * cost_norm + TIME_WEIGHT * time_norm + TEST_WEIGHT * test_norm
    score = round(_clamp01(score), 4)

    return BurdenResult(
        score=score,
        classification=classify(score),
        total_cost_inr=total_cost_inr,
        total_time_days=total_time_days,
        test_count=test_count,
    )
