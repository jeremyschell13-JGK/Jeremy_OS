"""Property investment models."""

from __future__ import annotations

from datetime import date
from typing import Optional

from sqlalchemy import Date, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin

PROPERTY_STATUSES = ("Owned", "Under Contract", "Considering", "Sold", "Rented Out")


class Property(Base, IntPKMixin, TimestampMixin):
    """A real-estate asset being owned, rented, or evaluated."""

    __tablename__ = "properties"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    address: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="Considering", nullable=False)
    purchase_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    current_value: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    monthly_rent_income: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    monthly_expenses: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    mortgage_balance: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    purchase_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    expenses: Mapped[list["PropertyExpense"]] = relationship(
        "PropertyExpense", back_populates="property_asset", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Property id={self.id} name={self.name!r}>"

    @property
    def monthly_cash_flow(self) -> float:
        """Rental income minus recurring expenses (mortgage not included)."""
        rent = float(self.monthly_rent_income or 0)
        expenses = float(self.monthly_expenses or 0)
        return rent - expenses


class PropertyExpense(Base, IntPKMixin, TimestampMixin):
    """A one-off or recurring expense tied to a specific property."""

    __tablename__ = "property_expenses"

    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    property_asset: Mapped["Property"] = relationship("Property", back_populates="expenses")

    description: Mapped[str] = mapped_column(String(250), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    incurred_on: Mapped[date] = mapped_column(Date, nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<PropertyExpense id={self.id} amount={self.amount}>"
