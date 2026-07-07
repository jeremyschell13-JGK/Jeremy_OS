"""Repository for Task entities."""

from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import select

from app.models.task import Task
from app.repositories.base_repository import BaseRepository


class TaskRepository(BaseRepository[Task]):
    """Data access for Task rows with common dashboard/list queries."""

    def __init__(self) -> None:
        super().__init__(Task)

    def get_open(self) -> list[Task]:
        """All tasks that are not yet completed, sorted soonest due-date first."""
        session = self._session()
        try:
            stmt = (
                select(Task)
                .where(Task.status != "Completed")
                .order_by(Task.due_date.is_(None), Task.due_date.asc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_due_today(self) -> list[Task]:
        """Open tasks whose due date is today."""
        session = self._session()
        try:
            today = date.today()
            stmt = select(Task).where(Task.due_date == today).where(Task.status != "Completed")
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_due_this_week(self) -> list[Task]:
        """Open tasks due within the next 7 days (inclusive of today)."""
        session = self._session()
        try:
            today = date.today()
            week_out = today + timedelta(days=7)
            stmt = (
                select(Task)
                .where(Task.due_date.is_not(None))
                .where(Task.due_date >= today)
                .where(Task.due_date <= week_out)
                .where(Task.status != "Completed")
                .order_by(Task.due_date.asc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_overdue(self) -> list[Task]:
        """Open tasks whose due date has already passed."""
        session = self._session()
        try:
            today = date.today()
            stmt = (
                select(Task)
                .where(Task.due_date.is_not(None))
                .where(Task.due_date < today)
                .where(Task.status != "Completed")
                .order_by(Task.due_date.asc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_by_domain(self, domain: str) -> list[Task]:
        """All tasks tagged with a specific life domain."""
        session = self._session()
        try:
            stmt = select(Task).where(Task.domain == domain).order_by(Task.created_at.desc())
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_by_project(self, project_id: int) -> list[Task]:
        """All tasks belonging to a specific project."""
        session = self._session()
        try:
            stmt = select(Task).where(Task.project_id == project_id).order_by(Task.due_date.asc())
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def search(self, query: str) -> list[Task]:
        """Case-insensitive search over title and description."""
        session = self._session()
        try:
            like_pattern = f"%{query.lower()}%"
            stmt = select(Task).where(
                (Task.title.ilike(like_pattern)) | (Task.description.ilike(like_pattern))
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()
