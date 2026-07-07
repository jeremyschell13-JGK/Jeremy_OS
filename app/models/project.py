"""Project model — used by both the Projects module and Engineering module."""

from __future__ import annotations

from datetime import date
from typing import Optional

from sqlalchemy import Date, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin

PROJECT_STATUSES = ("Not Started", "In Progress", "Blocked", "On Hold", "Completed")
PROJECT_CATEGORIES = ("General", "Engineering", "Personal", "Property", "Finance")


class Project(Base, IntPKMixin, TimestampMixin):
    """A body of work with a goal, timeline, and associated tasks."""

    __tablename__ = "projects"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(50), default="General", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Not Started", nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="Medium", nullable=False)
    start_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    due_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    progress_percent: Mapped[int] = mapped_column(default=0, nullable=False)
    is_archived: Mapped[bool] = mapped_column(default=False, nullable=False)
    color_tag: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    tasks: Mapped[list["Task"]] = relationship(  # noqa: F821
        "Task", back_populates="project", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"<Project id={self.id} name={self.name!r} status={self.status!r}>"
