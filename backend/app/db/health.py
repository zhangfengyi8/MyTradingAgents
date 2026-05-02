from __future__ import annotations

from dataclasses import asdict, dataclass

from sqlalchemy import text

from app.db.session import engine


@dataclass
class DatabaseHealthStatus:
    status: str
    error: str | None = None


def get_database_health_status() -> DatabaseHealthStatus:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return DatabaseHealthStatus(status="connected")
    except Exception as exc:
        return DatabaseHealthStatus(status="unavailable", error=str(exc))


def get_database_health_payload() -> dict[str, str | None]:
    return asdict(get_database_health_status())
