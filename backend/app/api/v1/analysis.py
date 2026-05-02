from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.analysis import (
    AnalysisRequest,
    AnalysisRunPayload,
    AnalysisTaskAccepted,
    AnalysisTaskStatus,
    SyncAnalysisResponse,
)
from app.services.analysis_runs import AnalysisRunService
from app.services.portfolio_analysis import PortfolioAnalysisService


router = APIRouter()


@router.get("/health")
def analysis_health() -> dict:
    return {"status": "ok", "service": "analysis"}


@router.get("/demo", response_model=SyncAnalysisResponse)
def get_demo_analysis() -> SyncAnalysisResponse:
    service = PortfolioAnalysisService()
    result = service.run(
        AnalysisRequest(
            investment_amount=10000,
            analysis_date="2026-04-05",
            risk_profile="balanced",
            investment_horizon="mid_term",
        )
    )
    return SyncAnalysisResponse(result=result.to_dict())


@router.post("/run", response_model=SyncAnalysisResponse)
def run_analysis(payload: AnalysisRunPayload) -> SyncAnalysisResponse:
    service = PortfolioAnalysisService()
    result = service.run(payload.to_request())
    return SyncAnalysisResponse(result=result.to_dict())


@router.post("/tasks", response_model=AnalysisTaskAccepted)
def create_analysis_task(payload: AnalysisRunPayload, db: Session = Depends(get_db)) -> AnalysisTaskAccepted:
    service = AnalysisRunService(db)
    return service.create_and_run(payload)


@router.get("/tasks/{task_id}", response_model=AnalysisTaskStatus)
def get_analysis_task(task_id: int, db: Session = Depends(get_db)) -> AnalysisTaskStatus:
    service = AnalysisRunService(db)
    status = service.get_status(task_id)
    if status is None:
        raise HTTPException(status_code=404, detail="Analysis task not found")
    return status
