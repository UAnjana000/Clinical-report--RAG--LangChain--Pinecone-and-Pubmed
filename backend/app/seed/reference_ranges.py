# Cost and reference-range values are illustrative pending clinical review.
# Questionnaire branch map (spec §3) and burden formula (spec §5) deferred to later prompts.

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.reference import ReferenceRange

REFERENCE_RANGE_DATA: list[dict] = [
    # CBC
    {"analyte": "Hemoglobin", "unit": "g/dL", "low": 13.0, "high": 17.0, "sex_scope": "M", "confidence": "sourced"},
    {"analyte": "Hemoglobin", "unit": "g/dL", "low": 12.0, "high": 15.0, "sex_scope": "F", "confidence": "sourced"},
    {"analyte": "RBC", "unit": "10^6/µL", "low": 4.5, "high": 5.9, "sex_scope": "M", "confidence": "standard"},
    {"analyte": "RBC", "unit": "10^6/µL", "low": 4.0, "high": 5.2, "sex_scope": "F", "confidence": "standard"},
    {"analyte": "WBC", "unit": "/µL", "low": 4500.0, "high": 11000.0, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "Platelets", "unit": "/µL", "low": 150000.0, "high": 400000.0, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "Hematocrit", "unit": "%", "low": 40.0, "high": 54.0, "sex_scope": "M", "confidence": "standard"},
    {"analyte": "Hematocrit", "unit": "%", "low": 36.0, "high": 48.0, "sex_scope": "F", "confidence": "standard"},
    {"analyte": "MCV", "unit": "fL", "low": 80.0, "high": 100.0, "sex_scope": "any", "confidence": "standard"},
    {"analyte": "MCH", "unit": "pg", "low": 27.0, "high": 33.0, "sex_scope": "any", "confidence": "standard"},
    {"analyte": "MCHC", "unit": "g/dL", "low": 32.0, "high": 36.0, "sex_scope": "any", "confidence": "standard"},
    # Lipid profile
    {
        "analyte": "Total cholesterol",
        "unit": "mg/dL",
        "low": None,
        "high": 200.0,
        "sex_scope": "any",
        "notes": "200–239 borderline, ≥240 high",
        "confidence": "sourced",
    },
    {
        "analyte": "LDL",
        "unit": "mg/dL",
        "low": None,
        "high": 100.0,
        "sex_scope": "any",
        "notes": "100–129 near-optimal, 130–159 borderline, 160–189 high, ≥190 very high",
        "confidence": "sourced",
    },
    {
        "analyte": "HDL",
        "unit": "mg/dL",
        "low": 40.0,
        "high": None,
        "sex_scope": "any",
        "notes": "flag low if <40; ≥60 protective",
        "confidence": "sourced",
    },
    {
        "analyte": "Triglycerides",
        "unit": "mg/dL",
        "low": None,
        "high": 150.0,
        "sex_scope": "any",
        "notes": "150–199 borderline, 200–499 high, ≥500 very high",
        "confidence": "sourced",
    },
    {"analyte": "VLDL", "unit": "mg/dL", "low": None, "high": 30.0, "sex_scope": "any", "confidence": "standard"},
    # HbA1c & glucose
    {
        "analyte": "HbA1c",
        "unit": "%",
        "low": None,
        "high": 5.7,
        "sex_scope": "any",
        "notes": "5.7–6.4 prediabetes, ≥6.5 diabetes",
        "confidence": "sourced",
    },
    {
        "analyte": "Fasting plasma glucose",
        "unit": "mg/dL",
        "low": 70.0,
        "high": 100.0,
        "sex_scope": "any",
        "notes": "100–125 prediabetes, ≥126 diabetes",
        "confidence": "sourced",
    },
    # Thyroid
    {
        "analyte": "TSH",
        "unit": "mIU/L",
        "low": 0.4,
        "high": 4.5,
        "sex_scope": "any",
        "notes": "high → hypothyroid risk, low → hyperthyroid risk",
        "confidence": "sourced",
    },
    {"analyte": "Free T4", "unit": "ng/dL", "low": 0.8, "high": 1.8, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "Free T3", "unit": "pg/mL", "low": 2.3, "high": 4.2, "sex_scope": "any", "confidence": "sourced"},
    # LFT
    {"analyte": "ALT (SGPT)", "unit": "U/L", "low": 7.0, "high": 40.0, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "AST (SGOT)", "unit": "U/L", "low": 10.0, "high": 40.0, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "ALP", "unit": "U/L", "low": 44.0, "high": 147.0, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "GGT", "unit": "U/L", "low": 0.0, "high": 50.0, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "Total bilirubin", "unit": "mg/dL", "low": 0.1, "high": 1.2, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "Direct bilirubin", "unit": "mg/dL", "low": 0.0, "high": 0.3, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "Albumin", "unit": "g/dL", "low": 3.5, "high": 5.0, "sex_scope": "any", "confidence": "sourced"},
    {"analyte": "Total protein", "unit": "g/dL", "low": 6.0, "high": 8.3, "sex_scope": "any", "confidence": "sourced"},
    # KFT
    {"analyte": "Creatinine", "unit": "mg/dL", "low": 0.7, "high": 1.3, "sex_scope": "M", "confidence": "sourced"},
    {"analyte": "Creatinine", "unit": "mg/dL", "low": 0.6, "high": 1.1, "sex_scope": "F", "confidence": "sourced"},
    {"analyte": "Blood urea nitrogen (BUN)", "unit": "mg/dL", "low": 7.0, "high": 20.0, "sex_scope": "any", "confidence": "sourced"},
    {
        "analyte": "eGFR",
        "unit": "mL/min/1.73m²",
        "low": 90.0,
        "high": None,
        "sex_scope": "any",
        "notes": "flag low if <90; <60 suggests CKD",
        "confidence": "sourced",
    },
    {"analyte": "Uric acid", "unit": "mg/dL", "low": 3.4, "high": 7.0, "sex_scope": "M", "confidence": "standard"},
    {"analyte": "Uric acid", "unit": "mg/dL", "low": 2.4, "high": 6.0, "sex_scope": "F", "confidence": "standard"},
    {"analyte": "Sodium", "unit": "mmol/L", "low": 135.0, "high": 145.0, "sex_scope": "any", "confidence": "standard"},
    {"analyte": "Potassium", "unit": "mmol/L", "low": 3.5, "high": 5.1, "sex_scope": "any", "confidence": "standard"},
    # Iron / B12
    {
        "analyte": "Ferritin",
        "unit": "ng/mL",
        "low": 30.0,
        "high": 400.0,
        "sex_scope": "M",
        "notes": "iron deficiency typically <30",
        "confidence": "standard",
    },
    {"analyte": "Ferritin", "unit": "ng/mL", "low": 13.0, "high": 150.0, "sex_scope": "F", "confidence": "standard"},
    {
        "analyte": "Vitamin B12",
        "unit": "pg/mL",
        "low": 200.0,
        "high": 900.0,
        "sex_scope": "any",
        "notes": "deficiency <200",
        "confidence": "standard",
    },
]


def seed_reference_ranges(db: Session) -> int:
    inserted = 0
    for row in REFERENCE_RANGE_DATA:
        exists = db.scalar(
            select(ReferenceRange.id).where(
                ReferenceRange.analyte == row["analyte"],
                ReferenceRange.sex_scope == row["sex_scope"],
            )
        )
        if exists:
            continue
        db.add(ReferenceRange(**row))
        inserted += 1
    return inserted
