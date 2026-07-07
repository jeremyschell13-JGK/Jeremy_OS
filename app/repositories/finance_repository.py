"""Repositories for Finance accounts and transactions."""

from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.finance import FinanceAccount, FinanceTransaction
from app.repositories.base_repository import BaseRepository


class FinanceAccountRepository(BaseRepository[FinanceAccount]):
    """Data access for FinanceAccount rows."""

    def __init__(self) -> None:
        super().__init__(FinanceAccount)

    def get_active(self) -> list[FinanceAccount]:
        """All non-archived accounts."""
        session = self._session()
        try:
            stmt = select(FinanceAccount).where(FinanceAccount.is_archived.is_(False))
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_with_transactions(self, account_id: int) -> FinanceAccount | None:
        """Fetch a single account with its transactions eagerly loaded."""
        session = self._session()
        try:
            stmt = (
                select(FinanceAccount)
                .where(FinanceAccount.id == account_id)
                .options(selectinload(FinanceAccount.transactions))
            )
            return session.scalars(stmt).first()
        finally:
            session.close()


class FinanceTransactionRepository(BaseRepository[FinanceTransaction]):
    """Data access for FinanceTransaction rows."""

    def __init__(self) -> None:
        super().__init__(FinanceTransaction)

    def get_by_account(self, account_id: int) -> list[FinanceTransaction]:
        """All transactions for a specific account, most recent first."""
        session = self._session()
        try:
            stmt = (
                select(FinanceTransaction)
                .where(FinanceTransaction.account_id == account_id)
                .order_by(FinanceTransaction.occurred_at.desc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_between(self, start: date, end: date) -> list[FinanceTransaction]:
        """All transactions with occurred_at in [start, end], inclusive."""
        session = self._session()
        try:
            stmt = (
                select(FinanceTransaction)
                .where(FinanceTransaction.occurred_at >= start)
                .where(FinanceTransaction.occurred_at <= end)
                .order_by(FinanceTransaction.occurred_at.desc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_recent(self, limit: int = 20) -> list[FinanceTransaction]:
        """Most recent N transactions across all accounts."""
        session = self._session()
        try:
            stmt = select(FinanceTransaction).order_by(FinanceTransaction.occurred_at.desc()).limit(limit)
            return list(session.scalars(stmt).all())
        finally:
            session.close()
