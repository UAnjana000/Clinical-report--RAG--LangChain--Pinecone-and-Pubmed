"""Throwaway end-to-end smoke test for the AI graph (services intentionally down)."""

import json

from app.database.session import SessionLocal, init_db
from app.models.medical import MedicalValue
from app.models.report import Report
from app.models.user import User
from app.ai.graph.build import run_analysis

init_db()
db = SessionLocal()

user = db.query(User).filter(User.email == "smoke@test.local").first()
if not user:
    user = User(name="Smoke Test", email="smoke@test.local", gender="F",
                hashed_password="x", age=42)
    db.add(user)
    db.flush()

report = Report(user_id=user.id, title="Smoke Panel", report_type="bloodwork", status="ready")
db.add(report)
db.flush()

values = [
    ("Hemoglobin", 9.5, "g/dL"),
    ("MCV", 72.0, "fL"),
    ("Ferritin", 8.0, "ng/mL"),
    ("TSH", 7.2, "mIU/L"),
    ("Free T4", 0.6, "ng/dL"),
    ("LDL", 175.0, "mg/dL"),
    ("Triglycerides", 240.0, "mg/dL"),
]
for analyte, val, unit in values:
    db.add(MedicalValue(report_id=report.id, analyte=analyte, value=val, unit=unit))
db.commit()

pid, rid = user.id, report.id
db.close()

result = run_analysis(pid, rid)
print(json.dumps(result, indent=2, default=str))
