"""Business logic for the Notes module."""

from __future__ import annotations

from app.models.note import Note
from app.repositories.note_repository import NoteRepository
from app.services.activity_log_service import ActivityLogService


class NoteService:
    """Coordinates note CRUD and activity logging."""

    def __init__(
        self, repository: NoteRepository | None = None, activity_log: ActivityLogService | None = None
    ) -> None:
        self._repo = repository or NoteRepository()
        self._activity = activity_log or ActivityLogService()

    def create_note(self, title: str = "Untitled Note", content: str = "", color_tag: str = "") -> Note:
        """Create a new freeform note."""
        note = Note(title=title.strip() or "Untitled Note", content=content, color_tag=color_tag or None)
        created = self._repo.add(note)
        self._activity.log(
            module="Notes", action="create", summary=f"Created note '{created.title}'",
            entity_type="Note", entity_id=created.id,
        )
        return created

    def update_note(self, note: Note) -> Note:
        """Persist changes to an existing note."""
        return self._repo.update(note)

    def toggle_pin(self, note_id: int) -> Note | None:
        """Toggle the pinned state of a note."""
        note = self._repo.get_by_id(note_id)
        if note is None:
            return None
        note.is_pinned = not note.is_pinned
        return self._repo.update(note)

    def delete_note(self, note_id: int) -> bool:
        """Permanently delete a note."""
        note = self._repo.get_by_id(note_id)
        title = note.title if note else f"#{note_id}"
        deleted = self._repo.delete(note_id)
        if deleted:
            self._activity.log(
                module="Notes", action="delete", summary=f"Deleted note '{title}'",
                entity_type="Note", entity_id=note_id,
            )
        return deleted

    def get_all_notes(self) -> list[Note]:
        """All notes, pinned first, most recently updated next."""
        return self._repo.get_all_sorted()

    def search(self, query: str) -> list[Note]:
        """Search notes by title/content substring."""
        return self._repo.search(query)
