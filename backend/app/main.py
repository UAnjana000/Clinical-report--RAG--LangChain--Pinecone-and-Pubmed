import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.session import init_db
from app.utils.disclaimer import CLINICAL_DISCLAIMER, SHORT_DISCLAIMER

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_db()
    except Exception as exc:
        logger.error("Startup database initialization failed: %s", exc)
        raise
    yield


app = FastAPI(
    title="DeepCare",
    description="Clinical decision support — informational only, not a medical diagnosis.",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "disclaimer": CLINICAL_DISCLAIMER,
        "short_disclaimer": SHORT_DISCLAIMER,
    }
