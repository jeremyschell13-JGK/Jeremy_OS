"""Knowledge base article model — a lightweight wiki/notes system."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin

KB_CATEGORIES = ("Engineering", "Reference", "How-To", "Personal", "Process", "General")


class KnowledgeArticle(Base, IntPKMixin, TimestampMixin):
    """A knowledge-base entry: reference material, how-tos, engineering notes."""

    __tablename__ = "knowledge_articles"

    title: Mapped[str] = mapped_column(String(250), nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="General", nullable=False)
    tags: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)  # comma-separated
    content_markdown: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_pinned: Mapped[bool] = mapped_column(default=False, nullable=False)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<KnowledgeArticle id={self.id} title={self.title!r}>"

    @property
    def tag_list(self) -> list[str]:
        """Parsed list of tags from the comma-separated storage field."""
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(",") if t.strip()]
