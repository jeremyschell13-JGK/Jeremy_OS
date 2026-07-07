"""Business logic for the Projects module."""

from __future__ import annotations

from datetime import date

from app.models.project import Project
from app.repositories.project_repository import ProjectRepository
from app.services.activity_log_service import ActivityLogService


class ProjectService:
    """Coordinates project CRUD with activity logging and validation."""

    def __init__(
        self,
        repository: ProjectRepository | None = None,
        activity_log: ActivityLogService | None = None,
    ) -> None:
        self._repo = repository or ProjectRepository()
        self._activity = activity_log or ActivityLogService()

    def create_project(
        self,
        name: str,
        description: str = "",
        category: str = "General",
        priority: str = "Medium",
        due_date: date | None = None,
    ) -> Project:
        """Create a new project and log the creation."""
        if not name.strip():
            raise ValueError("Project name cannot be empty.")
        project = Project(
            name=name.strip(),
            description=description.strip() or None,
            category=category,
            priority=priority,
            due_date=due_date,
            status="Not Started",
        )
        created = self._repo.add(project)
        self._activity.log(
            module="Projects",
            action="create",
            summary=f"Created project '{created.name}'",
            entity_type="Project",
            entity_id=created.id,
        )
        return created

    def update_project(self, project: Project) -> Project:
        """Persist changes to an existing project."""
        updated = self._repo.update(project)
        self._activity.log(
            module="Projects",
            action="update",
            summary=f"Updated project '{updated.name}'",
            entity_type="Project",
            entity_id=updated.id,
        )
        return updated

    def set_status(self, project_id: int, status: str) -> Project | None:
        """Change a project's status field."""
        project = self._repo.get_by_id(project_id)
        if project is None:
            return None
        project.status = status
        if status == "Completed":
            project.progress_percent = 100
        return self.update_project(project)

    def delete_project(self, project_id: int) -> bool:
        """Delete a project (cascades to its tasks)."""
        project = self._repo.get_by_id(project_id)
        name = project.name if project else f"#{project_id}"
        deleted = self._repo.delete(project_id)
        if deleted:
            self._activity.log(
                module="Projects",
                action="delete",
                summary=f"Deleted project '{name}'",
                entity_type="Project",
                entity_id=project_id,
            )
        return deleted

    def get_active_projects(self) -> list[Project]:
        """All non-archived, non-completed projects."""
        return self._repo.get_active()

    def get_all_projects(self) -> list[Project]:
        """Every project in the system."""
        return list(self._repo.get_all())

    def get_project(self, project_id: int) -> Project | None:
        """Single project with its tasks eagerly loaded."""
        return self._repo.get_with_tasks(project_id)
