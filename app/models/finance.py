"""Finance models: accounts and transactions."""

from __future__ import annotations

from datetime import date
from typing import Optional

from sqlalchemy import Date, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.base import Base
from app.models.mixins import IntPKMixin, TimestampMixin

ACCOUNT_TYPES = ("Checking", "Savings", "Credit Card", "Investment", "Loan", "Cash")
TRANSACTION_TYPES = ("Income", "Expense", "Transfer")
TRANSACTION_CATEGORIES = (
    "Salary",
    "Housing",
    "Utilities",
    "Groceries",
    "Transportation",
    "Vehicle Maintenance",
    "Property Investment",
    "Insurance",
    "Entertainment",
    "Health",
    "Savings",
    "Debt Payment",
    "Other",
)


class FinanceAccount(Base, IntPKMixin, TimestampMixin):
    """A financial account: bank account, credit card, investment, etc."""

    __tablename__ = "finance_accounts"

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    account_type: Mapped[str] = mapped_column(String(30), default="Checking", nullable=False)
    institution: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    starting_balance: Mapped[float] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    is_archived: Mapped[bool] = mapped_column(default=False, nullable=False)

    transactions: Mapped[list["FinanceTransaction"]] = relationship(
        "FinanceTransaction", back_populates="account", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<FinanceAccount id={self.id} name={self.name!r}>"


class FinanceTransaction(Base, IntPKMixin, TimestampMixin):
    """A single income/expense/transfer transaction against an account."""

    __tablename__ = "finance_transactions"

    account_id: Mapped[int] = mapped_column(ForeignKey("finance_accounts.id", ondelete="CASCADE"), nullable=False)
    account: Mapped["FinanceAccount"] = relationship("FinanceAccount", back_populates="transactions")

    transaction_type: Mapped[str] = mapped_column(String(20), default="Expense", nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="Other", nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    occurred_at: Mapped[date] = mapped_column(Date, nullable=False)
    is_recurring: Mapped[bool] = mapped_column(default=False, nullable=False)
    linked_vehicle_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("vehicles.id", ondelete="SET NULL"), nullable=True
    )
    linked_property_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("properties.id", ondelete="SET NULL"), nullable=True
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<FinanceTransaction id={self.id} amount={self.amount} type={self.transaction_type!r}>"
