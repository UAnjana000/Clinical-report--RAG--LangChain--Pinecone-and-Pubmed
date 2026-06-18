"""Rule-based abnormality engine. PURE PYTHON — never an LLM call.

Compares MedicalValues against ReferenceRanges to flag status low/normal/high.
"""

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.medical import MedicalValue
from app.models.reference import ReferenceRange


@dataclass
class Finding:
    analyte: str
    value: float
    unit: str
    status: str  # low | normal | high
    low: float | None
    high: float | None


def normalize_sex(gender: str | None) -> str:
    if not gender:
        return "any"
    g = gender.strip().lower()
    if g in ("m", "male"):
        return "M"
    if g in ("f", "female"):
        return "F"
    return "any"


def classify(value: float, low: float | None, high: float | None) -> str:
    """One-sided bounds allowed (nullable). low < bound -> 'low', > high -> 'high'."""
    if low is not None and value < low:
        return "low"
    if high is not None and value > high:
        return "high"
    return "normal"


def pick_reference(db: Session, analyte: str, sex: str) -> ReferenceRange | None:
    """Prefer a sex-specific range, fall back to 'any'."""
    rows = db.scalars(select(ReferenceRange).where(ReferenceRange.analyte == analyte)).all()
    if not rows:
        return None
    by_scope = {r.sex_scope: r for r in rows}
    return by_scope.get(sex) or by_scope.get("any") or rows[0]


def evaluate_report(db: Session, report_id: int, gender: str | None) -> list[Finding]:
    """Classify every MedicalValue in a report. Updates each row's status + ref bounds."""
    sex = normalize_sex(gender)
    values = db.scalars(
        select(MedicalValue).where(MedicalValue.report_id == report_id)
    ).all()

    findings: list[Finding] = []
    for mv in values:
        ref = pick_reference(db, mv.analyte, sex)
        low = ref.low if ref else mv.reference_low
        high = ref.high if ref else mv.reference_high
        status = classify(mv.value, low, high)

        mv.status = status
        mv.reference_low = low
        mv.reference_high = high

        findings.append(
            Finding(analyte=mv.analyte, value=mv.value, unit=mv.unit, status=status, low=low, high=high)
        )
    return findings


def abnormal_findings(findings: list[Finding]) -> list[Finding]:
    return [f for f in findings if f.status in ("low", "high")]
