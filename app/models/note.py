"""Freeform notes model."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin


class Note(Base, IntPKMixin, TimestampMixin):
    """A quick freeform note, independent of the structured Knowledge Base."""

    __tablename__ = "notes"

    title: Mapped[str] = mapped_column(String(250), default="Untitled Note", nullable=False)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_pinned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    color_tag: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Note id={self.id} title={self.title!r}>"
