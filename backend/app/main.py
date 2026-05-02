from __future__ import annotations

from contextlib import asynccontextmanager
import logging
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.settings import settings
from app.db import init_database
from app.db.health import get_database_health_payload
from app.workers import get_analysis_task_queue


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        init_database()
    except Exception:
        # Database bootstrap should not prevent local API startup during early scaffold phases.
        pass

    task_queue = get_analysis_task_queue()
    task_queue.start()
    try:
        yield
    finally:
        task_queue.stop()


def create_app() -> FastAPI:
    app = FastAPI(
        title="MyTradingAgents Backend",
        version="0.1.0",
        description="AI 投研与资产配置 MVP 后端服务",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health() -> dict:
        database = get_database_health_payload()
        return {
            "status": "ok" if database["status"] == "connected" else "degraded",
            "database": database,
            "cors_origins": settings.cors_origins,
            "env_file": str(settings.env_file_path),
        }

    app.include_router(api_router)
    return app


app = create_app()
