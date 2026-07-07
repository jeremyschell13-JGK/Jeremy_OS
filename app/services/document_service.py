"""Business logic for the Document Vault module.

Physical files are copied into Paths.VAULT_DIR under a UUID-based stored
filename (to avoid collisions), while the original filename, category, and
description are tracked in the Document table for browsing/search.
"""

from __future__ import annotations

import mimetypes
import shutil
import uuid
from pathlib import Path

from app.config import Paths
from app.models.document import Document
from app.repositories.document_repository import DocumentRepository
from app.services.activity_log_service import ActivityLogService


class DocumentService:
    """Coordinates file storage on disk with Document metadata in SQLite."""

    def __init__(
        self, repository: DocumentRepository | None = None, activity_log: ActivityLogService | None = None
    ) -> None:
        self._repo = repository or DocumentRepository()
        self._activity = activity_log or ActivityLogService()
        Paths.VAULT_DIR.mkdir(parents=True, exist_ok=True)

    def import_file(self, source_path: str, category: str = "Other", description: str = "") -> Document:
        """Copy a file into the vault and record its metadata.

        Raises FileNotFoundError if source_path does not exist.
        """
        source = Path(source_path)
        if not source.exists() or not source.is_file():
            raise FileNotFoundError(f"File not found: {source_path}")

        stored_filename = f"{uuid.uuid4().hex}{source.suffix}"
        destination = Paths.VAULT_DIR / stored_filename
        shutil.copy2(source, destination)

        mime_type, _ = mimetypes.guess_type(source.name)
        document = Document(
            original_filename=source.name,
            stored_filename=stored_filename,
            category=category,
            description=description.strip() or None,
            file_size_bytes=destination.stat().st_size,
            mime_type=mime_type,
        )
        created = self._repo.add(document)
        self._activity.log(
            module="Document Vault", action="create", summary=f"Uploaded '{created.original_filename}'",
            entity_type="Document", entity_id=created.id,
        )
        return created

    def update_document(self, document: Document) -> Document:
        """Persist metadata changes (category/description) for a document."""
        return self._repo.update(document)

    def delete_document(self, document_id: int) -> bool:
        """Delete a document's metadata row and its physical file on disk."""
        document = self._repo.get_by_id(document_id)
        if document is None:
            return False
        stored_path = Paths.VAULT_DIR / document.stored_filename
        if stored_path.exists():
            stored_path.unlink()
        deleted = self._repo.delete(document_id)
        if deleted:
            self._activity.log(
                module="Document Vault", action="delete", summary=f"Deleted '{document.original_filename}'",
                entity_type="Document", entity_id=document_id,
            )
        return deleted

    def get_file_path(self, document: Document) -> Path:
        """Return the absolute path to a document's physical file in the vault."""
        return Paths.VAULT_DIR / document.stored_filename

    def get_all_documents(self) -> list[Document]:
        """All documents, most recently added first."""
        return self._repo.get_all_sorted()

    def get_by_category(self, category: str) -> list[Document]:
        """All documents in a specific category."""
        return self._repo.get_by_category(category)

    def search(self, query: str) -> list[Document]:
        """Search documents by filename/description substring."""
        return self._repo.search(query)

    @staticmethod
    def format_size(size_bytes: int) -> str:
        """Human-readable file size (KB/MB)."""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        if size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        return f"{size_bytes / (1024 * 1024):.1f} MB"
