import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError

from app.ai.errors import AIServiceError
from app.api import api_router
from app.config import get_settings
from app.database.session import SessionLocal, init_db
from app.models.disease import Disease
from app.utils.disclaimer import CLINICAL_DISCLAIMER, SHORT_DISCLAIMER

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    try:
        if not settings.JWT_SECRET:
            raise RuntimeError(
                "JWT_SECRET is not set in samsung.env. "
                "Add a strong random secret before starting the server."
            )
        Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
        init_db()
    except Exception as exc:
        logger.error("Startup failed: %s", exc)
        raise
    yield


app = FastAPI(
    title="DeepCare",
    description="Clinical decision support — informational only, not a medical diagnosis.",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.exception_handler(AIServiceError)
async def ai_service_error_handler(_request: Request, exc: AIServiceError):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(SQLAlchemyError)
async def db_error_handler(_request: Request, exc: SQLAlchemyError):
    logger.error("Database error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "A database error occurred."})


@app.exception_handler(Exception)
async def generic_error_handler(_request: Request, exc: Exception):
    logger.error("Unhandled error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "An internal server error occurred."})


@app.get("/health")
def health():
    with SessionLocal() as db:
        disease_count = db.query(func.count(Disease.id)).scalar() or 0
    seed_warning = (
        "Database is not seeded. Run `python -m app.seed` in the backend directory."
        if disease_count == 0
        else None
    )
    return {
        "status": "ok",
        "disclaimer": CLINICAL_DISCLAIMER,
        "short_disclaimer": SHORT_DISCLAIMER,
        "seed_warning": seed_warning,
    }
