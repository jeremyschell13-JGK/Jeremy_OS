"""Calendar event model."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin

EVENT_TYPES = ("General", "Work", "Personal", "Vehicle", "Property", "Finance", "Deadline")


class CalendarEvent(Base, IntPKMixin, TimestampMixin):
    """A scheduled event with a start/end time, shown on the Calendar module."""

    __tablename__ = "calendar_events"

    title: Mapped[str] = mapped_column(String(250), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    event_type: Mapped[str] = mapped_column(String(30), default="General", nullable=False)
    start_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    all_day: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(250), nullable=True)
    linked_task_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True
    )
    reminder_minutes_before: Mapped[Optional[int]] = mapped_column(nullable=True)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<CalendarEvent id={self.id} title={self.title!r} start={self.start_at}>"
