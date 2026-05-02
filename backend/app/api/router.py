from fastapi import APIRouter

from app.api.v1.analysis import router as analysis_router


api_router = APIRouter()
api_router.include_router(analysis_router, prefix="/api/v1/analysis", tags=["analysis"])

