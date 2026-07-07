"""Task model — the core unit of work tracked across all life domains."""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin

TASK_STATUSES = ("Not Started", "In Progress", "Blocked", "Completed")
TASK_PRIORITIES = ("Low", "Medium", "High", "Critical")
TASK_DOMAINS = (
    "Engineering",
    "Personal",
    "Finance",
    "Vehicles",
    "Property",
    "Knowledge Base",
    "General",
)


class Task(Base, IntPKMixin, TimestampMixin):
    """A single actionable item, optionally linked to a Project."""

    __tablename__ = "tasks"

    title: Mapped[str] = mapped_column(String(250), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="Not Started", nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="Medium", nullable=False)
    domain: Mapped[str] = mapped_column(String(30), default="General", nullable=False)
    due_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_recurring: Mapped[bool] = mapped_column(default=False, nullable=False)
    recurrence_rule: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    project_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=True
    )
    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="tasks")  # noqa: F821

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Task id={self.id} title={self.title!r} status={self.status!r}>"

    @property
    def is_overdue(self) -> bool:
        """True if the task has a due date in the past and is not completed."""
        if self.due_date is None or self.status == "Completed":
            return False
        return self.due_date < date.today()
