from fastapi import APIRouter

from app.api.routers import analysis, auth, history, patients, questionnaire, reports, vitals

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(patients.router)
api_router.include_router(reports.router)
api_router.include_router(vitals.router)
api_router.include_router(questionnaire.router)
api_router.include_router(analysis.router)
api_router.include_router(history.router)
