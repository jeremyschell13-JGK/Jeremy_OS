"""Shared declarative mixins used by every model in the application."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column


class TimestampMixin:
    """Adds created_at / updated_at columns, auto-managed by the app layer."""

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class IntPKMixin:
    """Adds a standard auto-incrementing integer primary key named `id`."""

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
