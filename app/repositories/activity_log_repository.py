"""Repository for ActivityLogEntry rows."""

from __future__ import annotations

from sqlalchemy import select

from app.models.activity_log import ActivityLogEntry
from app.repositories.base_repository import BaseRepository


class ActivityLogRepository(BaseRepository[ActivityLogEntry]):
    """Data access for the append-only activity log."""

    def __init__(self) -> None:
        super().__init__(ActivityLogEntry)

    def get_recent(self, limit: int = 50) -> list[ActivityLogEntry]:
        """Return the most recent N activity log entries, newest first."""
        session = self._session()
        try:
            stmt = select(ActivityLogEntry).order_by(ActivityLogEntry.created_at.desc()).limit(limit)
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_by_module(self, module: str, limit: int = 50) -> list[ActivityLogEntry]:
        """Return recent activity restricted to a single module."""
        session = self._session()
        try:
            stmt = (
                select(ActivityLogEntry)
                .where(ActivityLogEntry.module == module)
                .order_by(ActivityLogEntry.created_at.desc())
                .limit(limit)
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()
