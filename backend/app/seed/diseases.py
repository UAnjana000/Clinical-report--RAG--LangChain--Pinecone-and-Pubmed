from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.disease import Disease, DiseaseMarker, DiseaseSymptom

DISEASE_DATA: list[dict] = [
    {
        "name": "Iron Deficiency Anemia",
        "specialist": "Hematologist",
        "description": "Anemia caused by insufficient iron stores.",
        "recommended_tests": ["CBC", "Ferritin", "Iron Studies (Fe/TIBC)"],
        "symptoms": [
            "fatigue",
            "dizziness",
            "pallor",
            "breathlessness",
            "cold extremities",
            "brittle nails",
        ],
        "markers": [
            {"analyte": "Hemoglobin", "direction": "low"},
            {"analyte": "MCV", "direction": "low"},
            {"analyte": "MCH", "direction": "low"},
            {"analyte": "Ferritin", "direction": "low"},
        ],
    },
    {
        "name": "Vitamin B12 Deficiency",
        "specialist": "Physician / Hematologist",
        "description": "Deficiency of vitamin B12 affecting hematologic and neurologic function.",
        "recommended_tests": ["Vitamin B12", "CBC", "Folate"],
        "symptoms": ["fatigue", "tingling/numbness", "memory issues", "glossitis"],
        "markers": [
            {"analyte": "Vitamin B12", "direction": "low"},
            {"analyte": "MCV", "direction": "high"},
            {"analyte": "Hemoglobin", "direction": "low"},
        ],
    },
    {
        "name": "Hypothyroidism",
        "specialist": "Endocrinologist",
        "description": "Underactive thyroid gland.",
        "recommended_tests": ["Thyroid Profile (T3/T4/TSH)", "anti-TPO"],
        "symptoms": [
            "cold intolerance",
            "weight gain",
            "fatigue",
            "dry skin",
            "constipation",
        ],
        "markers": [
            {"analyte": "TSH", "direction": "high"},
            {"analyte": "Free T4", "direction": "low"},
        ],
    },
    {
        "name": "Hyperthyroidism",
        "specialist": "Endocrinologist",
        "description": "Overactive thyroid gland.",
        "recommended_tests": ["Thyroid Profile (T3/T4/TSH)", "anti-TPO/TRAb"],
        "symptoms": [
            "heat intolerance",
            "weight loss",
            "palpitations",
            "anxiety",
            "tremor",
        ],
        "markers": [
            {"analyte": "TSH", "direction": "low"},
            {"analyte": "Free T4", "direction": "high"},
            {"analyte": "Free T3", "direction": "high"},
        ],
    },
    {
        "name": "Type 2 Diabetes",
        "specialist": "Endocrinologist / Diabetologist",
        "description": "Chronic hyperglycemia from insulin resistance and relative insulin deficiency.",
        "recommended_tests": ["HbA1c", "Fasting Blood Sugar", "OGTT"],
        "symptoms": [
            "increased thirst",
            "frequent urination",
            "fatigue",
            "blurred vision",
        ],
        "markers": [
            {"analyte": "HbA1c", "direction": "high"},
            {"analyte": "Fasting plasma glucose", "direction": "high"},
        ],
    },
    {
        "name": "Prediabetes",
        "specialist": "Physician / Endocrinologist",
        "description": "Impaired glucose regulation below diabetes thresholds.",
        "recommended_tests": ["HbA1c", "Fasting Blood Sugar"],
        "symptoms": ["usually asymptomatic"],
        "markers": [
            {"analyte": "HbA1c", "direction": "high"},
            {"analyte": "Fasting plasma glucose", "direction": "high"},
        ],
    },
    {
        "name": "Dyslipidemia",
        "specialist": "Cardiologist / Physician",
        "description": "Abnormal lipid levels increasing cardiovascular risk.",
        "recommended_tests": ["Lipid Profile"],
        "symptoms": ["usually asymptomatic"],
        "markers": [
            {"analyte": "LDL", "direction": "high"},
            {"analyte": "Total cholesterol", "direction": "high"},
            {"analyte": "Triglycerides", "direction": "high"},
            {"analyte": "HDL", "direction": "low"},
        ],
    },
    {
        "name": "Chronic Kidney Disease",
        "specialist": "Nephrologist",
        "description": "Progressive loss of kidney function.",
        "recommended_tests": ["Kidney Function Test", "eGFR", "urine ACR"],
        "symptoms": ["edema", "fatigue", "reduced urine output", "high BP"],
        "markers": [
            {"analyte": "Creatinine", "direction": "high"},
            {"analyte": "eGFR", "direction": "low"},
            {"analyte": "Blood urea nitrogen (BUN)", "direction": "high"},
        ],
    },
    {
        "name": "Liver dysfunction / NAFLD",
        "specialist": "Hepatologist / Gastroenterologist",
        "description": "Hepatic injury or non-alcoholic fatty liver disease.",
        "recommended_tests": ["Liver Function Test", "abdominal ultrasound", "viral hepatitis panel"],
        "symptoms": [
            "often asymptomatic",
            "fatigue",
            "RUQ discomfort",
            "jaundice (advanced)",
        ],
        "markers": [
            {"analyte": "ALT (SGPT)", "direction": "high"},
            {"analyte": "AST (SGOT)", "direction": "high"},
            {"analyte": "ALP", "direction": "high"},
            {"analyte": "Total bilirubin", "direction": "high"},
            {"analyte": "Albumin", "direction": "low"},
        ],
    },
]


def seed_diseases(db: Session) -> int:
    inserted = 0
    for row in DISEASE_DATA:
        disease = db.scalar(select(Disease).where(Disease.name == row["name"]))
        if disease:
            continue
        disease = Disease(
            name=row["name"],
            specialist=row["specialist"],
            description=row["description"],
            recommended_tests=row["recommended_tests"],
        )
        db.add(disease)
        db.flush()

        for symptom in row["symptoms"]:
            db.add(DiseaseSymptom(disease_id=disease.id, symptom=symptom))
        for marker in row["markers"]:
            db.add(DiseaseMarker(disease_id=disease.id, **marker))
        inserted += 1
    return inserted
