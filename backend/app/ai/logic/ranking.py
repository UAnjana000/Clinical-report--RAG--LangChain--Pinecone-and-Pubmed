"""Deterministic disease ranking. PURE PYTHON for all numbers.

Probabilities come from a marker/symptom-match score blended with RAG evidence.
The LLM may only author the rationale text elsewhere — never these numbers.
"""

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.ai.logic.abnormality import Finding
from app.models.disease import Disease

# Blend weights for the combined match score (project-defined, tunable).
MARKER_WEIGHT = 0.6
SYMPTOM_WEIGHT = 0.2
EVIDENCE_WEIGHT = 0.2


@dataclass
class DiseaseScore:
    disease_id: int
    name: str
    specialist: str
    recommended_tests: list[str]
    marker_match: float
    symptom_match: float
    evidence: float
    raw_score: float
    probability: float = 0.0
    matched_markers: list[str] = field(default_factory=list)


def _marker_match_ratio(disease: Disease, abnormal: dict[str, str]) -> tuple[float, list[str]]:
    """Fraction of the disease's markers whose direction matches an abnormal finding."""
    if not disease.markers:
        return 0.0, []
    matched = [
        m.analyte
        for m in disease.markers
        if abnormal.get(m.analyte) == m.direction
    ]
    return len(matched) / len(disease.markers), matched


def _symptom_match_ratio(disease: Disease, reported_symptoms: set[str]) -> float:
    if not disease.symptoms or not reported_symptoms:
        return 0.0
    names = {s.symptom.lower() for s in disease.symptoms}
    overlap = names & {s.lower() for s in reported_symptoms}
    return len(overlap) / len(names)


def rank_diseases(
    db: Session,
    findings: list[Finding],
    *,
    reported_symptoms: set[str] | None = None,
    evidence_by_disease: dict[str, float] | None = None,
) -> list[DiseaseScore]:
    """Score and normalize candidate diseases into probabilities (deterministic)."""
    abnormal = {f.analyte: f.status for f in findings if f.status in ("low", "high")}
    reported_symptoms = reported_symptoms or set()
    evidence_by_disease = evidence_by_disease or {}

    diseases = db.scalars(
        select(Disease).options(selectinload(Disease.markers), selectinload(Disease.symptoms))
    ).all()

    scored: list[DiseaseScore] = []
    for disease in diseases:
        marker_match, matched = _marker_match_ratio(disease, abnormal)
        if marker_match == 0.0:
            continue  # only surface diseases with at least one matching marker
        symptom_match = _symptom_match_ratio(disease, reported_symptoms)
        evidence = max(0.0, min(1.0, evidence_by_disease.get(disease.name, 0.0)))

        raw = MARKER_WEIGHT * marker_match + SYMPTOM_WEIGHT * symptom_match + EVIDENCE_WEIGHT * evidence
        scored.append(
            DiseaseScore(
                disease_id=disease.id,
                name=disease.name,
                specialist=disease.specialist,
                recommended_tests=list(disease.recommended_tests or []),
                marker_match=round(marker_match, 4),
                symptom_match=round(symptom_match, 4),
                evidence=round(evidence, 4),
                raw_score=round(raw, 4),
                matched_markers=matched,
            )
        )

    total = sum(s.raw_score for s in scored)
    if total > 0:
        for s in scored:
            s.probability = round(s.raw_score / total, 4)

    scored.sort(key=lambda s: s.probability, reverse=True)
    return scored
