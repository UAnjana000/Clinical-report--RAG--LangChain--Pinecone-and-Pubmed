from pathlib import Path
from unittest import TestCase

from app.services.medical_parser import parse_medical_text
from app.services.ocr import extract_text_from_pdf


class SampleReportTest(TestCase):
    def test_sample_report_extracts_all_results(self):
        report = (
            Path(__file__).resolve().parents[2]
            / "frontend/public/samples/deepcare-sample-lab-report.pdf"
        )
        parsed = parse_medical_text(extract_text_from_pdf(str(report)))
        self.assertEqual(
            {result.test: (result.value, result.unit) for result in parsed},
            {
                "Hemoglobin": (10.8, "g/dL"),
                "MCV": (74, "fL"),
                "HbA1c": (6.2, "%"),
                "Fasting plasma glucose": (116, "mg/dL"),
                "TSH": (5.8, "mIU/L"),
                "Free T4": (1.1, "ng/dL"),
                "Total cholesterol": (228, "mg/dL"),
                "LDL": (151, "mg/dL"),
                "HDL": (43, "mg/dL"),
                "Triglycerides": (170, "mg/dL"),
            },
        )
