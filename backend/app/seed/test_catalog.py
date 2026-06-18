from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import TestCatalog

TEST_CATALOG_DATA: list[dict] = [
    {
        "test": "CBC",
        "cost_inr": 300.0,
        "observed_range": "150–450",
        "turnaround": "Same day",
        "confidence": "sourced",
    },
    {
        "test": "Lipid Profile",
        "cost_inr": 350.0,
        "observed_range": "200–500",
        "turnaround": "Same day",
        "confidence": "sourced",
    },
    {
        "test": "HbA1c",
        "cost_inr": 450.0,
        "observed_range": "300–650",
        "turnaround": "Same day / next day",
        "confidence": "sourced",
    },
    {
        "test": "Thyroid Profile (T3/T4/TSH)",
        "cost_inr": 550.0,
        "observed_range": "320–800",
        "turnaround": "Next day",
        "confidence": "sourced",
    },
    {
        "test": "Liver Function Test",
        "cost_inr": 400.0,
        "observed_range": "250–600",
        "turnaround": "Same day",
        "confidence": "sourced",
    },
    {
        "test": "Kidney Function Test",
        "cost_inr": 450.0,
        "observed_range": "350–650",
        "turnaround": "Same day",
        "confidence": "estimate",
    },
    {
        "test": "Fasting Blood Sugar",
        "cost_inr": 120.0,
        "observed_range": "80–200",
        "turnaround": "Same day",
        "confidence": "estimate",
    },
    {
        "test": "Ferritin",
        "cost_inr": 500.0,
        "observed_range": "400–700",
        "turnaround": "Next day",
        "confidence": "estimate",
    },
    {
        "test": "Vitamin B12",
        "cost_inr": 800.0,
        "observed_range": "600–1300",
        "turnaround": "Next day",
        "confidence": "estimate",
    },
    {
        "test": "Iron Studies (Fe/TIBC)",
        "cost_inr": 650.0,
        "observed_range": "500–900",
        "turnaround": "Next day",
        "confidence": "estimate",
    },
]


def seed_test_catalog(db: Session) -> int:
    inserted = 0
    for row in TEST_CATALOG_DATA:
        exists = db.scalar(select(TestCatalog.id).where(TestCatalog.test == row["test"]))
        if exists:
            continue
        db.add(TestCatalog(**row))
        inserted += 1
    return inserted
