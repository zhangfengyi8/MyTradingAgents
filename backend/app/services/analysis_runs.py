from __future__ import annotations

from sqlalchemy.orm import Session

from app.repositories.analysis_runs import AnalysisRunRepository
from app.schemas.analysis import AnalysisRunPayload, AnalysisTaskAccepted, AnalysisTaskStatus
from app.workers import get_analysis_task_queue


class AnalysisRunService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = AnalysisRunRepository(session)

    def create_and_run(self, payload: AnalysisRunPayload) -> AnalysisTaskAccepted:
        request = payload.to_request()
        entity = self.repository.create_pending(request)
        self.session.commit()
        self.session.refresh(entity)

        get_analysis_task_queue().enqueue(entity.id, payload)

        return self.repository.to_accepted_response(entity)

    def get_status(self, task_id: int) -> AnalysisTaskStatus | None:
        entity = self.repository.get_by_id(task_id)
        if entity is None:
            return None
        return self.repository.to_status_response(entity)
