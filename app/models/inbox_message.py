"""Inbox model — a unified capture point for emails/messages requiring action."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin

INBOX_SOURCES = ("Email", "Manual", "Note", "System")


class InboxMessage(Base, IntPKMixin, TimestampMixin):
    """An item captured into the Inbox for later triage into Tasks/Notes/etc."""

    __tablename__ = "inbox_messages"

    subject: Mapped[str] = mapped_column(String(300), nullable=False)
    body: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source: Mapped[str] = mapped_column(String(30), default="Manual", nullable=False)
    sender: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    converted_to_task_id: Mapped[Optional[int]] = mapped_column(nullable=True)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<InboxMessage id={self.id} subject={self.subject!r}>"
