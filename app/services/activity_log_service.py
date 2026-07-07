"""Service for recording activity log entries from anywhere in the app."""

from __future__ import annotations

from app.models.activity_log import ActivityLogEntry
from app.repositories.activity_log_repository import ActivityLogRepository


class ActivityLogService:
    """Thin convenience wrapper so callers don't build ActivityLogEntry by hand."""

    def __init__(self, repository: ActivityLogRepository | None = None) -> None:
        self._repo = repository or ActivityLogRepository()

    def log(
        self,
        module: str,
        action: str,
        summary: str,
        entity_type: str | None = None,
        entity_id: int | None = None,
    ) -> ActivityLogEntry:
        """Record a new activity entry and return it."""
        entry = ActivityLogEntry(
            module=module,
            action=action,
            summary=summary,
            entity_type=entity_type,
            entity_id=entity_id,
        )
        return self._repo.add(entry)

    def recent(self, limit: int = 50) -> list[ActivityLogEntry]:
        """Fetch the most recent activity entries across all modules."""
        return self._repo.get_recent(limit=limit)
