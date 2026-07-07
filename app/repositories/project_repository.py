"""Repository for Project entities."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.project import Project
from app.repositories.base_repository import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    """Data access for Project rows, including task-eager-loaded fetches."""

    def __init__(self) -> None:
        super().__init__(Project)

    def get_active(self) -> list[Project]:
        """Return all non-archived, non-completed projects."""
        session = self._session()
        try:
            stmt = (
                select(Project)
                .where(Project.is_archived.is_(False))
                .where(Project.status != "Completed")
                .order_by(Project.due_date.is_(None), Project.due_date.asc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_with_tasks(self, project_id: int) -> Project | None:
        """Fetch a single project with its tasks eagerly loaded."""
        session = self._session()
        try:
            stmt = select(Project).where(Project.id == project_id).options(selectinload(Project.tasks))
            return session.scalars(stmt).first()
        finally:
            session.close()

    def get_by_category(self, category: str) -> list[Project]:
        """Return all projects in a given category, newest first."""
        session = self._session()
        try:
            stmt = (
                select(Project)
                .where(Project.category == category)
                .order_by(Project.created_at.desc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()
