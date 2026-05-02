from __future__ import annotations

import logging

from app.db.health import get_database_health_status
from app.db.session import engine
from app.models import Base


logger = logging.getLogger(__name__)


def init_database() -> None:
    Base.metadata.create_all(bind=engine)


def check_database_connection() -> bool:
    health = get_database_health_status()
    if health.error:
        logger.warning("Database health check failed: %s", health.error)
    return health.status == "connected"
