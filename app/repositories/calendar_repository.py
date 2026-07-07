"""Repository for CalendarEvent entities."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import select

from app.models.calendar_event import CalendarEvent
from app.repositories.base_repository import BaseRepository


class CalendarRepository(BaseRepository[CalendarEvent]):
    """Data access for calendar events."""

    def __init__(self) -> None:
        super().__init__(CalendarEvent)

    def get_between(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        """All events with start_at in [start, end), sorted chronologically."""
        session = self._session()
        try:
            stmt = (
                select(CalendarEvent)
                .where(CalendarEvent.start_at >= start)
                .where(CalendarEvent.start_at < end)
                .order_by(CalendarEvent.start_at.asc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_upcoming(self, limit: int = 10) -> list[CalendarEvent]:
        """Upcoming events from now onward, soonest first."""
        session = self._session()
        try:
            stmt = (
                select(CalendarEvent)
                .where(CalendarEvent.start_at >= datetime.now())
                .order_by(CalendarEvent.start_at.asc())
                .limit(limit)
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()
