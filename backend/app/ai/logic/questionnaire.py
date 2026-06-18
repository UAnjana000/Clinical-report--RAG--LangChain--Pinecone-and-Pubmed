"""Dynamic questionnaire generator (rule/template-driven).

Maps abnormal findings -> question branches from the clinical spec (section 3).
The generator decides which branches fire; an LLM may only rephrase wording,
never choose which questions to ask.
"""

from dataclasses import dataclass

from app.ai.logic.abnormality import Finding

# Branch key -> (predicate over (analyte, status), questions). Predicates are checked
# against abnormal findings; matching branches fire.
_BRANCHES: dict[str, dict] = {
    "Low hemoglobin": {
        "match": [("Hemoglobin", "low")],
        "questions": [
            "Do you feel persistent fatigue?",
            "Do you feel dizzy or lightheaded?",
            "Any shortness of breath?",
            "How long have symptoms lasted?",
            "(If female) Do you have heavy menstrual bleeding?",
            "Any blood in stool?",
        ],
    },
    "High TSH": {
        "match": [("TSH", "high")],
        "questions": [
            "Do you often feel cold?",
            "Unexplained weight gain?",
            "Persistent tiredness?",
            "Dry skin or hair?",
            "Constipation?",
        ],
    },
    "Low TSH / high T4": {
        "match": [("TSH", "low"), ("Free T4", "high")],
        "questions": [
            "Palpitations?",
            "Heat intolerance?",
            "Unexplained weight loss?",
            "Anxiety or hand tremor?",
        ],
    },
    "High HbA1c / glucose": {
        "match": [("HbA1c", "high"), ("Fasting plasma glucose", "high")],
        "questions": [
            "Increased thirst?",
            "Frequent urination?",
            "Blurred vision?",
            "Family history of diabetes?",
            "Recent unexplained weight change?",
        ],
    },
    "High LDL / cholesterol": {
        "match": [("LDL", "high"), ("Total cholesterol", "high")],
        "questions": [
            "Family history of heart disease?",
            "Do you smoke?",
            "What is your activity level?",
            "Diet high in fried/fatty food?",
            "Any chest discomfort on exertion?",
        ],
    },
    "High creatinine / low eGFR": {
        "match": [("Creatinine", "high"), ("eGFR", "low")],
        "questions": [
            "Swelling in feet/face?",
            "Change in urine frequency or foaming?",
            "History of high BP?",
            "History of diabetes?",
        ],
    },
    "High liver enzymes": {
        "match": [("ALT (SGPT)", "high"), ("AST (SGOT)", "high"), ("ALP", "high")],
        "questions": [
            "Alcohol intake (frequency/amount)?",
            "Current medications or supplements?",
            "Recent yellowing of skin/eyes?",
            "Abdominal pain?",
        ],
    },
    "Low B12 / high MCV": {
        "match": [("Vitamin B12", "low"), ("MCV", "high")],
        "questions": [
            "Numbness or tingling in hands/feet?",
            "Vegetarian or vegan diet?",
            "Memory or concentration problems?",
            "Balance issues?",
        ],
    },
    "High triglycerides": {
        "match": [("Triglycerides", "high")],
        "questions": [
            "Alcohol intake?",
            "Were you fasting before the test?",
            "Diet high in carbs/sugar?",
        ],
    },
}


@dataclass
class QuestionnaireBranch:
    finding: str
    questions: list[str]


def generate_questionnaire(findings: list[Finding]) -> list[QuestionnaireBranch]:
    """Return the question branches triggered by the abnormal findings."""
    abnormal = {(f.analyte, f.status) for f in findings if f.status in ("low", "high")}
    branches: list[QuestionnaireBranch] = []
    for name, branch in _BRANCHES.items():
        if any(pair in abnormal for pair in branch["match"]):
            branches.append(QuestionnaireBranch(finding=name, questions=list(branch["questions"])))
    return branches
