"""Business logic for the Inbox module."""

from __future__ import annotations

from app.models.inbox_message import InboxMessage
from app.repositories.inbox_repository import InboxRepository
from app.services.activity_log_service import ActivityLogService
from app.services.task_service import TaskService


class InboxService:
    """Coordinates inbox capture, triage, and conversion into tasks."""

    def __init__(
        self,
        repository: InboxRepository | None = None,
        activity_log: ActivityLogService | None = None,
        task_service: TaskService | None = None,
    ) -> None:
        self._repo = repository or InboxRepository()
        self._activity = activity_log or ActivityLogService()
        self._tasks = task_service or TaskService()

    def capture(self, subject: str, body: str = "", source: str = "Manual", sender: str = "") -> InboxMessage:
        """Capture a new item into the inbox."""
        if not subject.strip():
            raise ValueError("Subject cannot be empty.")
        message = InboxMessage(
            subject=subject.strip(), body=body.strip() or None, source=source, sender=sender.strip() or None
        )
        created = self._repo.add(message)
        self._activity.log(
            module="Inbox", action="create", summary=f"Captured '{created.subject}'",
            entity_type="InboxMessage", entity_id=created.id,
        )
        return created

    def mark_read(self, message_id: int) -> InboxMessage | None:
        """Mark an inbox item as read."""
        message = self._repo.get_by_id(message_id)
        if message is None:
            return None
        message.is_read = True
        return self._repo.update(message)

    def archive(self, message_id: int) -> InboxMessage | None:
        """Archive an inbox item (removes it from the active view)."""
        message = self._repo.get_by_id(message_id)
        if message is None:
            return None
        message.is_archived = True
        message.is_read = True
        updated = self._repo.update(message)
        self._activity.log(
            module="Inbox", action="archive", summary=f"Archived '{updated.subject}'",
            entity_type="InboxMessage", entity_id=message_id,
        )
        return updated

    def delete(self, message_id: int) -> bool:
        """Permanently delete an inbox item."""
        return self._repo.delete(message_id)

    def convert_to_task(
        self, message_id: int, domain: str = "General", priority: str = "Medium"
    ) -> InboxMessage | None:
        """Convert an inbox item into a real Task, then archive the inbox item."""
        message = self._repo.get_by_id(message_id)
        if message is None:
            return None
        task = self._tasks.create_task(
            title=message.subject, description=message.body or "", domain=domain, priority=priority
        )
        message.converted_to_task_id = task.id
        message.is_archived = True
        message.is_read = True
        updated = self._repo.update(message)
        self._activity.log(
            module="Inbox", action="convert", summary=f"Converted '{updated.subject}' into a task",
            entity_type="InboxMessage", entity_id=message_id,
        )
        return updated

    def get_active_messages(self) -> list[InboxMessage]:
        """All non-archived inbox items, newest first."""
        return self._repo.get_active()

    def get_unread_count(self) -> int:
        """Count of unread, active inbox items."""
        return self._repo.get_unread_count()

    def get_archived_messages(self) -> list[InboxMessage]:
        """All archived inbox items, newest first."""
        return self._repo.get_archived()
