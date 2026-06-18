"""Typed state shared across the analysis graph nodes."""

from typing import Any, TypedDict


class AnalysisState(TypedDict, total=False):
    # Inputs
    patient_id: int
    report_id: int

    # Loaded context
    gender: str | None

    # Deterministic outputs
    findings: list[dict[str, Any]]
    abnormal: list[dict[str, Any]]
    questionnaire: list[dict[str, Any]]
    evidence_chunks: list[dict[str, Any]]
    citations: list[dict[str, Any]]
    evidence_by_disease: dict[str, float]
    ranked: list[dict[str, Any]]
    recommended_tests: list[dict[str, Any]]
    cost: dict[str, Any]
    burden: dict[str, Any]
    trends: list[dict[str, Any]]

    # LLM output
    report_text: str

    # Diagnostics
    warnings: list[str]
