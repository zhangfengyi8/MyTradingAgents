from __future__ import annotations

import json
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.analysis_run import AnalysisRun
from app.schemas.analysis import AnalysisRequest, AnalysisResponse, AnalysisTaskAccepted, AnalysisTaskStatus


class AnalysisRunRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create_pending(self, request: AnalysisRequest) -> AnalysisRun:
        entity = AnalysisRun(
            status="pending",
            stage="queued",
            progress=5,
            status_message="任务已创建，等待后台执行",
            investment_amount=request.investment_amount,
            analysis_date=request.analysis_date,
            risk_profile=request.risk_profile,
            investment_horizon=request.investment_horizon,
        )
        self.session.add(entity)
        self.session.flush()
        return entity

    def get_by_id(self, analysis_run_id: int) -> Optional[AnalysisRun]:
        stmt = select(AnalysisRun).where(AnalysisRun.id == analysis_run_id)
        return self.session.execute(stmt).scalar_one_or_none()

    def mark_running(self, entity: AnalysisRun, stage: str, progress: int, status_message: str) -> AnalysisRun:
        entity.status = "running"
        entity.stage = stage
        entity.progress = progress
        entity.status_message = status_message
        self.session.add(entity)
        self.session.flush()
        return entity

    def mark_completed(self, entity: AnalysisRun, response: AnalysisResponse) -> AnalysisRun:
        entity.status = "completed"
        entity.stage = "completed"
        entity.progress = 100
        entity.status_message = "分析完成，正在准备结果页面"
        entity.result_json = json.dumps(response.to_dict(), ensure_ascii=False)
        self.session.add(entity)
        self.session.flush()
        return entity

    def mark_failed(self, entity: AnalysisRun, error_message: str) -> AnalysisRun:
        entity.status = "failed"
        entity.stage = "failed"
        entity.progress = 100
        entity.status_message = "分析失败，请稍后重试"
        entity.error_message = error_message
        self.session.add(entity)
        self.session.flush()
        return entity

    def to_accepted_response(self, entity: AnalysisRun) -> AnalysisTaskAccepted:
        return AnalysisTaskAccepted(
            task_id=entity.id,
            status=entity.status,
            stage=entity.stage,
            progress=entity.progress,
            status_message=entity.status_message,
        )

    def to_status_response(self, entity: AnalysisRun) -> AnalysisTaskStatus:
        parsed_result = json.loads(entity.result_json) if entity.result_json else None
        return AnalysisTaskStatus(
            task_id=entity.id,
            status=entity.status,
            stage=entity.stage,
            progress=entity.progress,
            status_message=entity.status_message,
            result=parsed_result,
            error_message=entity.error_message,
        )
