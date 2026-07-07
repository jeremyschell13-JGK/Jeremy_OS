"""
SQLAlchemy engine, session factory, and declarative base.

All models inherit from `Base`. All repositories obtain sessions via
`SessionLocal()` or the `session_scope()` context manager for automatic
commit/rollback handling.
"""

from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import Paths

logger = logging.getLogger("jeremy_os.db")

Paths.ensure_all()

DATABASE_URL = f"sqlite:///{Paths.DATABASE_FILE}"

engine: Engine = create_engine(
    DATABASE_URL,
    echo=False,
    future=True,
    connect_args={"check_same_thread": False},
)


@event.listens_for(engine, "connect")
def _set_sqlite_pragmas(dbapi_connection, _connection_record) -> None:
    """Enable foreign key enforcement and sane journaling on every connection."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.close()


class Base(DeclarativeBase):
    """Declarative base class shared by every ORM model in the app."""


SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


@contextmanager
def session_scope() -> Generator[Session, None, None]:
    """Provide a transactional session scope for a series of operations.

    Commits on success, rolls back on exception, always closes.
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        logger.exception("Session rolled back due to an exception")
        raise
    finally:
        session.close()


def init_engine_metadata() -> None:
    """Import all model modules so their tables register on Base.metadata.

    This must be called before create_all()/migrations run.
    """
    from app.models import (  # noqa: F401  (import for side effects)
        activity_log,
        calendar_event,
        document,
        finance,
        inbox_message,
        knowledge_article,
        note,
        project,
        property_asset,
        settings,
        task,
        vehicle,
    )
