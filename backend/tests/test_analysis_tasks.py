from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db import get_db
from app.models import Base
from app.repositories.analysis_runs import AnalysisRunRepository
from app.schemas.analysis import AnalysisResponse, AnalysisRunPayload, PortfolioPosition
from app.services.analysis_runs import AnalysisRunService
from app.workers.analysis_queue import AnalysisTaskJob, AnalysisTaskQueue


class RecordingQueue:
    def __init__(self) -> None:
        self.jobs: list[tuple[int, AnalysisRunPayload]] = []

    def enqueue(self, task_id: int, payload: AnalysisRunPayload) -> None:
        self.jobs.append((task_id, payload))


class SuccessfulPortfolioService:
    def run(self, request, progress_callback=None):
        if progress_callback is not None:
            progress_callback("market_scan", 50, "扫描中")
            progress_callback("finalizing", 95, "整理中")

        return AnalysisResponse(
            analysis_date=request.analysis_date,
            investment_amount=request.investment_amount,
            risk_profile=request.risk_profile,
            investment_horizon=request.investment_horizon,
            market_summary="测试市场摘要",
            recommended_portfolio=[
                PortfolioPosition(
                    ticker="AAPL",
                    company_name="Apple",
                    sector="Technology",
                    weight=0.4,
                    amount=4000,
                    shares_hint=10,
                    rating="BUY",
                    confidence=0.82,
                    risk_level="medium",
                    reason="测试推荐理由",
                )
            ],
            cash_ratio=0.6,
            cash_amount=6000,
            buying_instructions=["先买入 AAPL"],
            risk_disclaimer="测试免责声明",
        )


class FailingPortfolioService:
    def run(self, request, progress_callback=None):
        raise RuntimeError("simulated worker failure")


@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, future=True)
    try:
        yield factory
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def db_session(session_factory):
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


def test_analysis_run_service_creates_pending_task_and_enqueues(monkeypatch, db_session):
    queue = RecordingQueue()
    monkeypatch.setattr("app.services.analysis_runs.get_analysis_task_queue", lambda: queue)

    service = AnalysisRunService(db_session)
    accepted = service.create_and_run(
        AnalysisRunPayload(
            investment_amount=10000,
            analysis_date="2026-04-07",
            risk_profile="balanced",
            investment_horizon="mid_term",
        )
    )

    assert accepted.status == "pending"
    assert accepted.stage == "queued"
    assert len(queue.jobs) == 1
    assert queue.jobs[0][0] == accepted.task_id

    entity = AnalysisRunRepository(db_session).get_by_id(accepted.task_id)
    assert entity is not None
    assert entity.status == "pending"
    assert entity.status_message == "任务已创建，等待后台执行"


def test_analysis_task_api_returns_pending_status(monkeypatch, session_factory):
    queue = RecordingQueue()
    monkeypatch.setattr("app.services.analysis_runs.get_analysis_task_queue", lambda: queue)

    from app.main import create_app

    app = create_app()

    def override_get_db():
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        create_response = client.post(
            "/api/v1/analysis/tasks",
            json={
                "investment_amount": 8000,
                "analysis_date": "2026-04-07",
                "risk_profile": "balanced",
                "investment_horizon": "mid_term",
            },
        )
        assert create_response.status_code == 200
        accepted = create_response.json()
        assert accepted["status"] == "pending"
        assert accepted["stage"] == "queued"

        status_response = client.get(f"/api/v1/analysis/tasks/{accepted['task_id']}")
        assert status_response.status_code == 200
        status_payload = status_response.json()
        assert status_payload["status"] == "pending"
        assert status_payload["result"] is None

    assert len(queue.jobs) == 1


def test_analysis_task_queue_marks_completed(session_factory):
    payload = AnalysisRunPayload(
        investment_amount=12000,
        analysis_date="2026-04-07",
        risk_profile="balanced",
        investment_horizon="mid_term",
    )
    session = session_factory()
    entity = AnalysisRunRepository(session).create_pending(payload.to_request())
    session.commit()
    session.refresh(entity)
    task_id = entity.id
    session.close()

    queue = AnalysisTaskQueue(
        session_factory=session_factory,
        portfolio_service_factory=SuccessfulPortfolioService,
        min_stage_duration=0,
        min_completion_delay=0,
    )

    queue._process_job(AnalysisTaskJob(task_id=task_id, payload=payload))

    session = session_factory()
    entity = AnalysisRunRepository(session).get_by_id(task_id)
    assert entity is not None
    assert entity.status == "completed"
    assert entity.stage == "completed"
    assert entity.progress == 100
    result = json.loads(entity.result_json)
    assert result["market_summary"] == "测试市场摘要"
    session.close()


def test_analysis_task_queue_marks_failed(session_factory):
    payload = AnalysisRunPayload(
        investment_amount=12000,
        analysis_date="2026-04-07",
        risk_profile="balanced",
        investment_horizon="mid_term",
    )
    session = session_factory()
    entity = AnalysisRunRepository(session).create_pending(payload.to_request())
    session.commit()
    session.refresh(entity)
    task_id = entity.id
    session.close()

    queue = AnalysisTaskQueue(
        session_factory=session_factory,
        portfolio_service_factory=FailingPortfolioService,
        min_stage_duration=0,
        min_completion_delay=0,
    )

    queue._process_job(AnalysisTaskJob(task_id=task_id, payload=payload))

    session = session_factory()
    entity = AnalysisRunRepository(session).get_by_id(task_id)
    assert entity is not None
    assert entity.status == "failed"
    assert entity.stage == "failed"
    assert entity.error_message == "simulated worker failure"
    session.close()
