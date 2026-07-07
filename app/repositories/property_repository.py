"""Repositories for Property assets and their expenses."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.property_asset import Property, PropertyExpense
from app.repositories.base_repository import BaseRepository


class PropertyRepository(BaseRepository[Property]):
    """Data access for Property rows."""

    def __init__(self) -> None:
        super().__init__(Property)

    def get_with_expenses(self, property_id: int) -> Property | None:
        """Fetch a single property with its expenses eagerly loaded."""
        session = self._session()
        try:
            stmt = (
                select(Property)
                .where(Property.id == property_id)
                .options(selectinload(Property.expenses))
            )
            return session.scalars(stmt).first()
        finally:
            session.close()

    def get_by_status(self, status: str) -> list[Property]:
        """All properties with a given status."""
        session = self._session()
        try:
            stmt = select(Property).where(Property.status == status)
            return list(session.scalars(stmt).all())
        finally:
            session.close()


class PropertyExpenseRepository(BaseRepository[PropertyExpense]):
    """Data access for PropertyExpense rows."""

    def __init__(self) -> None:
        super().__init__(PropertyExpense)

    def get_by_property(self, property_id: int) -> list[PropertyExpense]:
        """All expenses for a specific property, most recent first."""
        session = self._session()
        try:
            stmt = (
                select(PropertyExpense)
                .where(PropertyExpense.property_id == property_id)
                .order_by(PropertyExpense.incurred_on.desc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()
