from __future__ import annotations

import logging
import itertools
import queue
import threading
import time
from dataclasses import dataclass
from typing import Callable, Optional

from sqlalchemy.orm import Session, sessionmaker

from app.db import SessionLocal
from app.models.analysis_run import AnalysisRun
from app.repositories.analysis_runs import AnalysisRunRepository
from app.schemas.analysis import AnalysisRunPayload
from app.services.portfolio_analysis import PortfolioAnalysisService


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class AnalysisTaskJob:
    task_id: int
    payload: AnalysisRunPayload


class AnalysisTaskQueue:
    def __init__(
        self,
        session_factory: sessionmaker[Session] | Callable[[], Session] = SessionLocal,
        portfolio_service_factory: Callable[[], PortfolioAnalysisService] = PortfolioAnalysisService,
        min_stage_duration: float = 0.9,
        min_completion_delay: float = 0.7,
    ) -> None:
        self._session_factory = session_factory
        self._portfolio_service_factory = portfolio_service_factory
        self._min_stage_duration = min_stage_duration
        self._min_completion_delay = min_completion_delay
        self._jobs: queue.PriorityQueue[tuple[int, int, AnalysisTaskJob]] = queue.PriorityQueue()
        self._job_sequence = itertools.count()
        self._stop_event = threading.Event()
        self._worker: Optional[threading.Thread] = None
        self._lock = threading.Lock()

    def start(self) -> None:
        with self._lock:
            if self._worker is not None and self._worker.is_alive():
                return

            self._stop_event.clear()
            self._recover_pending_jobs()
            self._worker = threading.Thread(
                target=self._run_loop,
                name="analysis-task-worker",
                daemon=True,
            )
            self._worker.start()
            logger.info("analysis queue worker started")

    def stop(self, timeout: float = 5.0) -> None:
        with self._lock:
            worker = self._worker
            self._stop_event.set()

        if worker is not None:
            worker.join(timeout=timeout)

        with self._lock:
            if self._worker is worker and worker is not None and not worker.is_alive():
                self._worker = None

    def enqueue(self, task_id: int, payload: AnalysisRunPayload) -> None:
        self.start()
        self._push_job(
            AnalysisTaskJob(task_id=task_id, payload=payload),
            priority=0,
        )
        logger.info("analysis task enqueued: task_id=%s", task_id)

    def _push_job(self, job: AnalysisTaskJob, priority: int) -> None:
        self._jobs.put((priority, next(self._job_sequence), job))

    def _recover_pending_jobs(self) -> None:
        session = self._session_factory()
        try:
            pending_runs = (
                session.query(AnalysisRun)
                .filter(AnalysisRun.status == "pending")
                .order_by(AnalysisRun.id.asc())
                .all()
            )
            if pending_runs:
                logger.warning("recovering %s pending analysis task(s) from database", len(pending_runs))

            for entity in pending_runs:
                payload = AnalysisRunPayload(
                    investment_amount=entity.investment_amount,
                    analysis_date=entity.analysis_date,
                    risk_profile=entity.risk_profile,
                    investment_horizon=entity.investment_horizon,
                    max_candidates=5,
                )
                self._push_job(
                    AnalysisTaskJob(task_id=entity.id, payload=payload),
                    priority=1,
                )
        finally:
            session.close()

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                _, _, job = self._jobs.get(timeout=0.2)
            except queue.Empty:
                continue

            try:
                logger.info("analysis task picked by worker: task_id=%s", job.task_id)
                self._process_job(job)
            finally:
                self._jobs.task_done()

    def _process_job(self, job: AnalysisTaskJob) -> None:
        session = self._session_factory()
        repository = AnalysisRunRepository(session)
        portfolio_service = self._portfolio_service_factory()
        last_stage_at = time.monotonic()
        last_stage = "queued"

        try:
            entity = repository.get_by_id(job.task_id)
            if entity is None:
                logger.warning("analysis task missing in database: task_id=%s", job.task_id)
                return

            repository.mark_running(entity, "queued", 10, "后台任务已启动，准备装载分析上下文")
            session.commit()
            logger.info("analysis task running: task_id=%s", job.task_id)

            def report(stage: str, progress: int, message: str) -> None:
                nonlocal last_stage_at, last_stage

                if stage != last_stage:
                    elapsed = time.monotonic() - last_stage_at
                    if elapsed < self._min_stage_duration:
                        time.sleep(self._min_stage_duration - elapsed)
                    last_stage = stage
                    last_stage_at = time.monotonic()

                tracked = repository.get_by_id(job.task_id)
                if tracked is None:
                    return

                repository.mark_running(tracked, stage, progress, message)
                session.commit()
                logger.info(
                    "analysis task progress: task_id=%s stage=%s progress=%s message=%s",
                    job.task_id,
                    stage,
                    progress,
                    message,
                )

            result = portfolio_service.run(job.payload.to_request(), progress_callback=report)

            elapsed = time.monotonic() - last_stage_at
            if elapsed < self._min_completion_delay:
                time.sleep(self._min_completion_delay - elapsed)

            entity = repository.get_by_id(job.task_id)
            if entity is None:
                return

            repository.mark_completed(entity, result)
            session.commit()
            logger.info("analysis task completed: task_id=%s", job.task_id)
        except Exception as exc:  # pragma: no cover
            session.rollback()
            entity = repository.get_by_id(job.task_id)
            if entity is not None:
                repository.mark_failed(entity, str(exc))
                session.commit()
            logger.exception("analysis task failed: task_id=%s error=%s", job.task_id, exc)
        finally:
            session.close()


_analysis_task_queue: Optional[AnalysisTaskQueue] = None
_analysis_task_queue_lock = threading.Lock()


def get_analysis_task_queue() -> AnalysisTaskQueue:
    global _analysis_task_queue

    with _analysis_task_queue_lock:
        if _analysis_task_queue is None:
            _analysis_task_queue = AnalysisTaskQueue()
        return _analysis_task_queue


def set_analysis_task_queue(task_queue: Optional[AnalysisTaskQueue]) -> None:
    global _analysis_task_queue

    with _analysis_task_queue_lock:
        _analysis_task_queue = task_queue
