"""Idempotent database seeding for reference data."""

import logging
import sys

from sqlalchemy.exc import SQLAlchemyError

from app.database.session import SessionLocal, init_db
from app.seed.diseases import seed_diseases
from app.seed.reference_ranges import seed_reference_ranges
from app.seed.test_catalog import seed_test_catalog

logger = logging.getLogger(__name__)


def run_seed() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    try:
        init_db()
    except SQLAlchemyError as exc:
        logger.error("Failed to initialize database: %s", exc)
        sys.exit(1)

    db = SessionLocal()
    try:
        ref_count = seed_reference_ranges(db)
        disease_count = seed_diseases(db)
        catalog_count = seed_test_catalog(db)
        db.commit()
        logger.info(
            "Seed complete: %d reference ranges, %d diseases, %d catalog tests inserted.",
            ref_count,
            disease_count,
            catalog_count,
        )
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Seed failed, rolled back: %s", exc)
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
