"""Repository for Note entities."""

from __future__ import annotations

from sqlalchemy import select

from app.models.note import Note
from app.repositories.base_repository import BaseRepository


class NoteRepository(BaseRepository[Note]):
    """Data access for freeform Note rows."""

    def __init__(self) -> None:
        super().__init__(Note)

    def get_all_sorted(self) -> list[Note]:
        """All notes, pinned first, then most recently updated."""
        session = self._session()
        try:
            stmt = select(Note).order_by(Note.is_pinned.desc(), Note.updated_at.desc())
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def search(self, query: str) -> list[Note]:
        """Case-insensitive search over title and content."""
        session = self._session()
        try:
            like_pattern = f"%{query.lower()}%"
            stmt = select(Note).where((Note.title.ilike(like_pattern)) | (Note.content.ilike(like_pattern)))
            return list(session.scalars(stmt).all())
        finally:
            session.close()
