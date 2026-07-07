"""Business logic for the Finance module."""

from __future__ import annotations

from datetime import date

from app.models.finance import FinanceAccount, FinanceTransaction
from app.repositories.finance_repository import FinanceAccountRepository, FinanceTransactionRepository
from app.services.activity_log_service import ActivityLogService


class FinanceService:
    """Coordinates account/transaction CRUD and balance calculations."""

    def __init__(
        self,
        account_repo: FinanceAccountRepository | None = None,
        transaction_repo: FinanceTransactionRepository | None = None,
        activity_log: ActivityLogService | None = None,
    ) -> None:
        self._accounts = account_repo or FinanceAccountRepository()
        self._transactions = transaction_repo or FinanceTransactionRepository()
        self._activity = activity_log or ActivityLogService()

    # --- Accounts -----------------------------------------------------
    def create_account(
        self, name: str, account_type: str = "Checking", institution: str = "", starting_balance: float = 0.0
    ) -> FinanceAccount:
        """Create a new financial account."""
        if not name.strip():
            raise ValueError("Account name cannot be empty.")
        account = FinanceAccount(
            name=name.strip(),
            account_type=account_type,
            institution=institution.strip() or None,
            starting_balance=starting_balance,
        )
        created = self._accounts.add(account)
        self._activity.log(
            module="Finance", action="create", summary=f"Created account '{created.name}'",
            entity_type="FinanceAccount", entity_id=created.id,
        )
        return created

    def update_account(self, account: FinanceAccount) -> FinanceAccount:
        """Persist changes to an existing account."""
        updated = self._accounts.update(account)
        self._activity.log(
            module="Finance", action="update", summary=f"Updated account '{updated.name}'",
            entity_type="FinanceAccount", entity_id=updated.id,
        )
        return updated

    def delete_account(self, account_id: int) -> bool:
        """Delete an account and all its transactions (cascades)."""
        account = self._accounts.get_by_id(account_id)
        name = account.name if account else f"#{account_id}"
        deleted = self._accounts.delete(account_id)
        if deleted:
            self._activity.log(
                module="Finance", action="delete", summary=f"Deleted account '{name}'",
                entity_type="FinanceAccount", entity_id=account_id,
            )
        return deleted

    def get_active_accounts(self) -> list[FinanceAccount]:
        """All non-archived accounts."""
        return self._accounts.get_active()

    def get_account_balance(self, account_id: int) -> float:
        """Starting balance plus/minus every transaction on the account."""
        account = self._accounts.get_by_id(account_id)
        if account is None:
            return 0.0
        balance = float(account.starting_balance)
        for txn in self._transactions.get_by_account(account_id):
            if txn.transaction_type == "Income":
                balance += float(txn.amount)
            elif txn.transaction_type == "Expense":
                balance -= float(txn.amount)
            # Transfers net out at the whole-portfolio level; left as 0 impact here.
        return balance

    def get_net_worth(self) -> float:
        """Sum of every active account's calculated balance."""
        return sum(self.get_account_balance(a.id) for a in self.get_active_accounts())

    # --- Transactions ---------------------------------------------------
    def create_transaction(
        self,
        account_id: int,
        transaction_type: str,
        category: str,
        amount: float,
        occurred_at: date,
        description: str = "",
    ) -> FinanceTransaction:
        """Create a new transaction against an account."""
        if amount <= 0:
            raise ValueError("Transaction amount must be positive.")
        txn = FinanceTransaction(
            account_id=account_id,
            transaction_type=transaction_type,
            category=category,
            amount=amount,
            occurred_at=occurred_at,
            description=description.strip() or None,
        )
        created = self._transactions.add(txn)
        self._activity.log(
            module="Finance",
            action="create",
            summary=f"Logged {transaction_type.lower()} of ${amount:,.2f} ({category})",
            entity_type="FinanceTransaction",
            entity_id=created.id,
        )
        return created

    def delete_transaction(self, transaction_id: int) -> bool:
        """Delete a single transaction."""
        deleted = self._transactions.delete(transaction_id)
        if deleted:
            self._activity.log(
                module="Finance", action="delete", summary="Deleted a transaction",
                entity_type="FinanceTransaction", entity_id=transaction_id,
            )
        return deleted

    def get_transactions_for_account(self, account_id: int) -> list[FinanceTransaction]:
        """All transactions for a given account, newest first."""
        return self._transactions.get_by_account(account_id)

    def get_recent_transactions(self, limit: int = 20) -> list[FinanceTransaction]:
        """Most recent transactions across every account."""
        return self._transactions.get_recent(limit=limit)

    def get_month_summary(self, year: int, month: int) -> dict[str, float]:
        """Total income and total expenses for a given calendar month."""
        start = date(year, month, 1)
        end_month = month + 1 if month < 12 else 1
        end_year = year if month < 12 else year + 1
        end = date(end_year, end_month, 1)
        txns = [t for t in self._transactions.get_between(start, end) if t.occurred_at < end]
        income = sum(float(t.amount) for t in txns if t.transaction_type == "Income")
        expenses = sum(float(t.amount) for t in txns if t.transaction_type == "Expense")
        return {"income": income, "expenses": expenses, "net": income - expenses}
