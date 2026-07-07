"""Document vault model — metadata for stored files."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin

DOCUMENT_CATEGORIES = (
    "Engineering",
    "Finance",
    "Vehicles",
    "Property",
    "Personal",
    "Legal",
    "Insurance",
    "Other",
)


class Document(Base, IntPKMixin, TimestampMixin):
    """Metadata record for a file stored in the vault's attachments directory.

    The physical file itself lives under Paths.VAULT_DIR / stored_filename;
    this row tracks its original name, category, and description for search.
    """

    __tablename__ = "documents"

    original_filename: Mapped[str] = mapped_column(String(300), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(300), nullable=False, unique=True)
    category: Mapped[str] = mapped_column(String(50), default="Other", nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_size_bytes: Mapped[int] = mapped_column(default=0, nullable=False)
    mime_type: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Document id={self.id} name={self.original_filename!r}>"
