"""Repository for Document metadata rows."""

from __future__ import annotations

from sqlalchemy import select

from app.models.document import Document
from app.repositories.base_repository import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    """Data access for document vault metadata."""

    def __init__(self) -> None:
        super().__init__(Document)

    def get_all_sorted(self) -> list[Document]:
        """All documents, most recently added first."""
        session = self._session()
        try:
            stmt = select(Document).order_by(Document.created_at.desc())
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_by_category(self, category: str) -> list[Document]:
        """All documents in a given category."""
        session = self._session()
        try:
            stmt = (
                select(Document)
                .where(Document.category == category)
                .order_by(Document.created_at.desc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def search(self, query: str) -> list[Document]:
        """Case-insensitive search over filename and description."""
        session = self._session()
        try:
            like_pattern = f"%{query.lower()}%"
            stmt = select(Document).where(
                (Document.original_filename.ilike(like_pattern)) | (Document.description.ilike(like_pattern))
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()
