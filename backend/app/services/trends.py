"""Clinical trend direction labels (improving/worsening/stable).

Maps raw increasing/decreasing to patient-facing labels using a direction-of-good
map per analyte. Simplified project defaults — tunable, not clinical authority.
"""

from app.ai.logic import trend as trend_logic

# analyte -> "higher" means better (else lower is better)
HIGHER_IS_BETTER = {"Hemoglobin", "HDL", "eGFR", "Albumin"}

TREND_ANALYTES = {
    "Hb": "Hemoglobin",
    "HbA1c": "HbA1c",
    "TSH": "TSH",
    "cholesterol": "Total cholesterol",
}


def clinical_direction(analyte: str, raw_direction: str) -> str:
    """Convert increasing/decreasing/stable to improving/worsening/stable."""
    if raw_direction in ("insufficient_data", "stable"):
        return raw_direction if raw_direction == "insufficient_data" else "stable"

    higher_better = analyte in HIGHER_IS_BETTER
    if raw_direction == "increasing":
        return "improving" if higher_better else "worsening"
    if raw_direction == "decreasing":
        return "worsening" if higher_better else "improving"
    return "stable"


def analyze_clinical_trends(db, user_id: int, analyte_keys: list[str] | None = None) -> list[dict]:
    keys = analyte_keys or list(TREND_ANALYTES.keys())
    canonical = [TREND_ANALYTES[k] for k in keys]
    results = trend_logic.analyze_trends(db, user_id, canonical)

    out = []
    for key, result in zip(keys, results):
        out.append(
            {
                "key": key,
                "analyte": result.analyte,
                "direction": clinical_direction(result.analyte, result.direction),
                "raw_direction": result.direction,
                "latest": result.latest,
                "previous": result.previous,
            }
        )
    return out
