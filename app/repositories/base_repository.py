"""
Generic repository base class implementing the Repository Pattern.

Concrete repositories subclass BaseRepository[ModelType] and inherit CRUD
operations for free, adding only their own domain-specific queries.
"""

from __future__ import annotations

from typing import Generic, Sequence, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db.base import SessionLocal

ModelType = TypeVar("ModelType")


class BaseRepository(Generic[ModelType]):
    """Provides standard CRUD operations for a single SQLAlchemy model.

    Each method opens and closes its own short-lived session so that the
    UI/service layer never has to manage SQLAlchemy sessions directly.
    """

    model: Type[ModelType]

    def __init__(self, model: Type[ModelType]) -> None:
        self.model = model

    def _session(self) -> Session:
        return SessionLocal()

    def get_by_id(self, entity_id: int) -> ModelType | None:
        """Fetch a single row by primary key, or None if not found."""
        session = self._session()
        try:
            return session.get(self.model, entity_id)
        finally:
            session.close()

    def get_all(self) -> Sequence[ModelType]:
        """Fetch every row for this model."""
        session = self._session()
        try:
            return session.scalars(select(self.model)).all()
        finally:
            session.close()

    def add(self, entity: ModelType) -> ModelType:
        """Insert a new row and return it with its generated primary key set."""
        session = self._session()
        try:
            session.add(entity)
            session.commit()
            session.refresh(entity)
            return entity
        finally:
            session.close()

    def update(self, entity: ModelType) -> ModelType:
        """Merge changes on a detached entity back into the database."""
        session = self._session()
        try:
            merged = session.merge(entity)
            session.commit()
            session.refresh(merged)
            return merged
        finally:
            session.close()

    def delete(self, entity_id: int) -> bool:
        """Delete a row by primary key. Returns True if a row was deleted."""
        session = self._session()
        try:
            entity = session.get(self.model, entity_id)
            if entity is None:
                return False
            session.delete(entity)
            session.commit()
            return True
        finally:
            session.close()

    def count(self) -> int:
        """Return the total number of rows for this model."""
        session = self._session()
        try:
            return len(session.scalars(select(self.model)).all())
        finally:
            session.close()
