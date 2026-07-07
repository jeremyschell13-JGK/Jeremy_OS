"""Business logic for the Calendar module."""

from __future__ import annotations

import calendar as calendar_module
from datetime import datetime

from app.models.calendar_event import CalendarEvent
from app.repositories.calendar_repository import CalendarRepository
from app.services.activity_log_service import ActivityLogService


class CalendarService:
    """Coordinates calendar event CRUD and month-grid data assembly."""

    def __init__(
        self, repository: CalendarRepository | None = None, activity_log: ActivityLogService | None = None
    ) -> None:
        self._repo = repository or CalendarRepository()
        self._activity = activity_log or ActivityLogService()

    def create_event(
        self,
        title: str,
        start_at: datetime,
        end_at: datetime | None = None,
        event_type: str = "General",
        description: str = "",
        location: str = "",
        all_day: bool = False,
    ) -> CalendarEvent:
        """Create a new calendar event."""
        if not title.strip():
            raise ValueError("Event title cannot be empty.")
        event = CalendarEvent(
            title=title.strip(), start_at=start_at, end_at=end_at, event_type=event_type,
            description=description.strip() or None, location=location.strip() or None, all_day=all_day,
        )
        created = self._repo.add(event)
        self._activity.log(
            module="Calendar", action="create", summary=f"Created event '{created.title}'",
            entity_type="CalendarEvent", entity_id=created.id,
        )
        return created

    def update_event(self, event: CalendarEvent) -> CalendarEvent:
        """Persist changes to an existing event."""
        return self._repo.update(event)

    def delete_event(self, event_id: int) -> bool:
        """Permanently delete a calendar event."""
        event = self._repo.get_by_id(event_id)
        title = event.title if event else f"#{event_id}"
        deleted = self._repo.delete(event_id)
        if deleted:
            self._activity.log(
                module="Calendar", action="delete", summary=f"Deleted event '{title}'",
                entity_type="CalendarEvent", entity_id=event_id,
            )
        return deleted

    def get_events_for_month(self, year: int, month: int) -> dict[int, list[CalendarEvent]]:
        """All events in a given month, grouped by day-of-month."""
        start = datetime(year, month, 1)
        end_month = month + 1 if month < 12 else 1
        end_year = year if month < 12 else year + 1
        end = datetime(end_year, end_month, 1)

        events = self._repo.get_between(start, end)
        by_day: dict[int, list[CalendarEvent]] = {}
        for event in events:
            by_day.setdefault(event.start_at.day, []).append(event)
        return by_day

    def get_upcoming_events(self, limit: int = 10) -> list[CalendarEvent]:
        """Upcoming events from now onward."""
        return self._repo.get_upcoming(limit=limit)

    @staticmethod
    def month_grid(year: int, month: int) -> list[list[int]]:
        """Return a Sunday-first calendar grid for the month (0 = blank cell)."""
        cal = calendar_module.Calendar(firstweekday=6)
        return cal.monthdayscalendar(year, month)

    @staticmethod
    def month_name(year: int, month: int) -> str:
        """Human-readable 'Month YYYY' label."""
        return datetime(year, month, 1).strftime("%B %Y")
