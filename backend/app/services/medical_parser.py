"""Regex-based medical value extractor from OCR text.

Extracts {test, value, unit, reference} and normalizes analyte names to match
seeded ReferenceRanges where possible.
"""

import re
from dataclasses import dataclass

# Map common OCR aliases -> canonical analyte names from ReferenceRanges seed.
ANALYTE_ALIASES: dict[str, str] = {
    "hb": "Hemoglobin",
    "hemoglobin": "Hemoglobin",
    "hgb": "Hemoglobin",
    "rbc": "RBC",
    "wbc": "WBC",
    "platelets": "Platelets",
    "plt": "Platelets",
    "mcv": "MCV",
    "mch": "MCH",
    "mchc": "MCHC",
    "hematocrit": "Hematocrit",
    "hct": "Hematocrit",
    "total cholesterol": "Total cholesterol",
    "cholesterol": "Total cholesterol",
    "ldl": "LDL",
    "hdl": "HDL",
    "triglycerides": "Triglycerides",
    "tg": "Triglycerides",
    "vldl": "VLDL",
    "hba1c": "HbA1c",
    "hb a1c": "HbA1c",
    "glycated hemoglobin": "HbA1c",
    "fasting glucose": "Fasting plasma glucose",
    "fasting blood sugar": "Fasting plasma glucose",
    "fbs": "Fasting plasma glucose",
    "fpg": "Fasting plasma glucose",
    "glucose": "Fasting plasma glucose",
    "tsh": "TSH",
    "free t4": "Free T4",
    "ft4": "Free T4",
    "free t3": "Free T3",
    "ft3": "Free T3",
    "alt": "ALT (SGPT)",
    "sgpt": "ALT (SGPT)",
    "ast": "AST (SGOT)",
    "sgot": "AST (SGOT)",
    "alp": "ALP",
    "ggt": "GGT",
    "total bilirubin": "Total bilirubin",
    "bilirubin": "Total bilirubin",
    "albumin": "Albumin",
    "creatinine": "Creatinine",
    "bun": "Blood urea nitrogen (BUN)",
    "urea": "Blood urea nitrogen (BUN)",
    "egfr": "eGFR",
    "uric acid": "Uric acid",
    "sodium": "Sodium",
    "potassium": "Potassium",
    "ferritin": "Ferritin",
    "vitamin b12": "Vitamin B12",
    "b12": "Vitamin B12",
}

# test name ... value unit ... optional reference range
_LINE_PATTERN = re.compile(
    r"^[\s\*\-]*"
    r"(?P<test>[A-Za-z][A-Za-z0-9\s\(\)\-/]+?)"
    r"[\s:]+"
    r"(?P<value>\d+\.?\d*)"
    r"\s*"
    r"(?P<unit>[a-zA-Z%/µμ°\^0-9\.]+)?"
    r"(?:\s*[\(\[]?\s*(?P<ref>[\d\.\-\s]+(?:\s*[-–]\s*[\d\.]+)?)\s*[\)\]]?)?"
    r"\s*$",
    re.MULTILINE,
)


@dataclass
class ParsedValue:
    test: str
    value: float
    unit: str
    reference: str | None


def normalize_analyte(name: str) -> str:
    key = name.strip().lower()
    for alias in sorted(ANALYTE_ALIASES, key=len, reverse=True):
        if alias in key:
            return ANALYTE_ALIASES[alias]
    return name.strip()


def parse_reference(ref: str | None) -> tuple[float | None, float | None]:
    if not ref:
        return None, None
    ref = ref.strip()
    if "–" in ref:
        parts = ref.split("–")
    elif "-" in ref:
        parts = ref.split("-")
    else:
        return None, None
    try:
        low = float(parts[0].strip())
        high = float(parts[1].strip()) if len(parts) > 1 else None
        return low, high
    except ValueError:
        return None, None


def parse_medical_text(text: str) -> list[ParsedValue]:
    results: list[ParsedValue] = []
    seen: set[str] = set()

    for match in _LINE_PATTERN.finditer(text):
        test_raw = match.group("test").strip()
        if len(test_raw) < 2:
            continue
        try:
            value = float(match.group("value"))
        except (TypeError, ValueError):
            continue
        unit = (match.group("unit") or "").strip() or "—"
        ref = match.group("ref")
        test = normalize_analyte(test_raw)
        if test.lower() in seen:
            continue
        seen.add(test.lower())
        results.append(ParsedValue(test=test, value=value, unit=unit, reference=ref))

    # Fallback: looser "Name: value unit" lines
    if not results:
        loose = re.compile(
            r"(?P<test>[A-Za-z][A-Za-z0-9\s\(\)\-/]{1,40}?)\s*[:=]\s*(?P<value>\d+\.?\d*)\s*(?P<unit>[a-zA-Z%/µμ°\^0-9\.]+)?",
            re.IGNORECASE,
        )
        for match in loose.finditer(text):
            test = normalize_analyte(match.group("test").strip())
            if test.lower() in seen:
                continue
            seen.add(test.lower())
            results.append(
                ParsedValue(
                    test=test,
                    value=float(match.group("value")),
                    unit=(match.group("unit") or "—").strip(),
                    reference=None,
                )
            )

    return results
