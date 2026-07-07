"""Business logic for the Tasks module."""

from __future__ import annotations

from datetime import date, datetime

from app.models.task import Task
from app.repositories.task_repository import TaskRepository
from app.services.activity_log_service import ActivityLogService


class TaskService:
    """Coordinates task CRUD, completion workflow, and activity logging."""

    def __init__(
        self,
        repository: TaskRepository | None = None,
        activity_log: ActivityLogService | None = None,
    ) -> None:
        self._repo = repository or TaskRepository()
        self._activity = activity_log or ActivityLogService()

    def create_task(
        self,
        title: str,
        description: str = "",
        domain: str = "General",
        priority: str = "Medium",
        due_date: date | None = None,
        project_id: int | None = None,
    ) -> Task:
        """Create a new task and log the creation."""
        if not title.strip():
            raise ValueError("Task title cannot be empty.")
        task = Task(
            title=title.strip(),
            description=description.strip() or None,
            domain=domain,
            priority=priority,
            due_date=due_date,
            project_id=project_id,
            status="Not Started",
        )
        created = self._repo.add(task)
        self._activity.log(
            module="Tasks",
            action="create",
            summary=f"Created task '{created.title}'",
            entity_type="Task",
            entity_id=created.id,
        )
        return created

    def update_task(self, task: Task) -> Task:
        """Persist changes to an existing task."""
        updated = self._repo.update(task)
        self._activity.log(
            module="Tasks",
            action="update",
            summary=f"Updated task '{updated.title}'",
            entity_type="Task",
            entity_id=updated.id,
        )
        return updated

    def toggle_complete(self, task_id: int) -> Task | None:
        """Mark a task completed if open, or reopen it if already completed."""
        task = self._repo.get_by_id(task_id)
        if task is None:
            return None
        if task.status == "Completed":
            task.status = "Not Started"
            task.completed_at = None
            action_word = "reopened"
        else:
            task.status = "Completed"
            task.completed_at = datetime.utcnow()
            action_word = "completed"
        updated = self._repo.update(task)
        self._activity.log(
            module="Tasks",
            action=action_word,
            summary=f"Task '{updated.title}' {action_word}",
            entity_type="Task",
            entity_id=updated.id,
        )
        return updated

    def delete_task(self, task_id: int) -> bool:
        """Permanently delete a task."""
        task = self._repo.get_by_id(task_id)
        title = task.title if task else f"#{task_id}"
        deleted = self._repo.delete(task_id)
        if deleted:
            self._activity.log(
                module="Tasks",
                action="delete",
                summary=f"Deleted task '{title}'",
                entity_type="Task",
                entity_id=task_id,
            )
        return deleted

    def get_open_tasks(self) -> list[Task]:
        """All tasks not yet completed."""
        return self._repo.get_open()

    def get_due_today(self) -> list[Task]:
        """Open tasks due today."""
        return self._repo.get_due_today()

    def get_due_this_week(self) -> list[Task]:
        """Open tasks due within 7 days."""
        return self._repo.get_due_this_week()

    def get_overdue(self) -> list[Task]:
        """Open tasks past their due date."""
        return self._repo.get_overdue()

    def get_by_domain(self, domain: str) -> list[Task]:
        """Tasks filtered to a single life domain."""
        return self._repo.get_by_domain(domain)

    def get_by_project(self, project_id: int) -> list[Task]:
        """Tasks belonging to a specific project."""
        return self._repo.get_by_project(project_id)

    def search(self, query: str) -> list[Task]:
        """Search tasks by title/description substring."""
        return self._repo.search(query)

    def get_all_tasks(self) -> list[Task]:
        """Every task in the system."""
        return list(self._repo.get_all())
