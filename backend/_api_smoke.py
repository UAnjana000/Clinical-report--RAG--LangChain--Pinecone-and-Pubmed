"""API smoke test: register -> login -> profile -> vitals -> report -> questionnaire -> analysis."""

import json
import tempfile
from pathlib import Path

import httpx

BASE = "http://127.0.0.1:8001"
EMAIL = "api-smoke@example.com"
PASSWORD = "testpass123"


def make_lab_pdf(path: Path) -> None:
    """Minimal PDF with extractable text for pdfplumber."""
    lines = [
        "Hemoglobin: 9.5 g/dL (12-15)",
        "MCV: 72 fL (80-100)",
        "Ferritin: 8 ng/mL (13-150)",
        "TSH: 7.2 mIU/L (0.4-4.5)",
        "Free T4: 0.6 ng/dL (0.8-1.8)",
        "LDL: 175 mg/dL (0-100)",
        "Triglycerides: 240 mg/dL (0-150)",
    ]
    text = "\\n".join(lines)
    # Minimal PDF 1.4 single-page with text stream
    stream = f"BT /F1 10 Tf 50 750 Td ({text.replace('(', '\\(').replace(')', '\\)')}) Tj ET"
    objects = []
    objects.append("1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj")
    objects.append("2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1 >>endobj")
    objects.append(
        "3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        "/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>endobj"
    )
    objects.append(f"4 0 obj<< /Length {len(stream)} >>stream\n{stream}\nendstream endobj")
    objects.append("5 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj")

    body = "%PDF-1.4\n"
    offsets = [0]
    for obj in objects:
        offsets.append(len(body))
        body += obj + "\n"
    xref_pos = len(body)
    body += f"xref\n0 {len(offsets)}\n0000000000 65535 f \n"
    for off in offsets[1:]:
        body += f"{off:010d} 00000 n \n"
    body += f"trailer<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF"
    path.write_bytes(body.encode("latin-1"))


def main():
    c = httpx.Client(base_url=BASE, timeout=180.0)

    # health
    r = c.get("/health")
    assert r.status_code == 200, r.text
    print("health OK")

    # register (ignore 409 if already exists)
    r = c.post(
        "/api/auth/register",
        json={
            "name": "API Smoke",
            "email": EMAIL,
            "password": PASSWORD,
            "gender": "F",
            "age": 35,
        },
    )
    assert r.status_code in (201, 409), r.text
    print("register OK")

    # login
    r = c.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert r.status_code == 200, r.text
    tokens = r.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    print("login OK")

    # profile
    r = c.put("/api/patients/me", headers=headers, json={"city": "Bangalore", "state": "Karnataka"})
    assert r.status_code == 200, r.text
    print("profile OK")

    # vitals
    r = c.post(
        "/api/vitals",
        headers=headers,
        json={"heart_rate": 78, "bp_systolic": 120, "bp_diastolic": 80, "spo2": 98, "blood_sugar": 95},
    )
    assert r.status_code == 201, r.text
    print("vitals OK")

    # upload report
    with tempfile.TemporaryDirectory() as tmp:
        pdf_path = Path(tmp) / "panel.pdf"
        make_lab_pdf(pdf_path)
        with pdf_path.open("rb") as f:
            r = c.post(
                "/api/reports",
                headers=headers,
                files={"file": ("panel.pdf", f, "application/pdf")},
                data={"title": "Smoke Panel", "report_type": "bloodwork"},
            )
    assert r.status_code == 201, r.text
    report_id = r.json()["report"]["id"]
    print(f"upload OK report_id={report_id} parsed={r.json()['parsed_count']}")

    # questionnaire
    r = c.get(f"/api/questionnaire/{report_id}", headers=headers)
    assert r.status_code == 200, r.text
    branches = r.json()
    print(f"questionnaire OK branches={len(branches)}")

    if branches:
        r = c.post(
            "/api/questionnaire",
            headers=headers,
            json={
                "report_id": report_id,
                "responses": [
                    {"finding": branches[0]["finding"], "question": branches[0]["questions"][0], "answer": "yes"}
                ],
            },
        )
        assert r.status_code == 201, r.text
        print("questionnaire submit OK")

    # analysis
    r = c.post("/api/analysis", headers=headers, json={"report_id": report_id})
    assert r.status_code == 200, r.text
    result = r.json()
    assert "disclaimer" in result and result["disclaimer"]
    assert "conditions" in result
    print(f"analysis OK conditions={len(result['conditions'])} disclaimer present")

    # history
    r = c.get("/api/history/reports", headers=headers)
    assert r.status_code == 200, r.text
    r = c.get("/api/history/trends", headers=headers)
    assert r.status_code == 200, r.text
    print("history/trends OK")

    print("ALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    main()
