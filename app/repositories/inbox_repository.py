"""Repository for InboxMessage entities."""

from __future__ import annotations

from sqlalchemy import select

from app.models.inbox_message import InboxMessage
from app.repositories.base_repository import BaseRepository


class InboxRepository(BaseRepository[InboxMessage]):
    """Data access for the unified Inbox capture list."""

    def __init__(self) -> None:
        super().__init__(InboxMessage)

    def get_active(self) -> list[InboxMessage]:
        """All non-archived inbox items, newest first."""
        session = self._session()
        try:
            stmt = (
                select(InboxMessage)
                .where(InboxMessage.is_archived.is_(False))
                .order_by(InboxMessage.created_at.desc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_unread_count(self) -> int:
        """Count of active, unread inbox items."""
        session = self._session()
        try:
            stmt = (
                select(InboxMessage)
                .where(InboxMessage.is_archived.is_(False))
                .where(InboxMessage.is_read.is_(False))
            )
            return len(session.scalars(stmt).all())
        finally:
            session.close()

    def get_archived(self) -> list[InboxMessage]:
        """All archived inbox items, newest first."""
        session = self._session()
        try:
            stmt = (
                select(InboxMessage)
                .where(InboxMessage.is_archived.is_(True))
                .order_by(InboxMessage.created_at.desc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()
