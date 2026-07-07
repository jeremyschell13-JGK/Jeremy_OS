"""Finance module — accounts, balances, and transaction history."""

from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from app.config import Theme
from app.models.finance import ACCOUNT_TYPES, TRANSACTION_CATEGORIES, TRANSACTION_TYPES
from app.services.finance_service import FinanceService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader, StatCard
from app.views.components.dialogs import ConfirmDialog, FormDialog

TXN_COLORS = {"Income": Theme.SUCCESS, "Expense": Theme.DANGER, "Transfer": Theme.INFO}


class FinanceView(ctk.CTkScrollableFrame):
    """Accounts overview, net worth, and a unified recent-transaction feed."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.service = FinanceService()
        self.grid_columnconfigure(0, weight=1)
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the whole Finance screen from current data."""
        for child in self.winfo_children():
            child.destroy()

        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 16))
        header_row.grid_columnconfigure(0, weight=1)
        SectionHeader(header_row, "Finance", "+ New Account", self._open_create_account_dialog).grid(
            row=0, column=0, sticky="ew"
        )

        accounts = self.service.get_active_accounts()
        net_worth = self.service.get_net_worth()
        now = datetime.now()
        month_summary = self.service.get_month_summary(now.year, now.month)

        stat_row = ctk.CTkFrame(self, fg_color="transparent")
        stat_row.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        stat_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="fin")

        StatCard(stat_row, "Net Worth", f"${net_worth:,.2f}", f"{len(accounts)} account(s)", Theme.ACCENT).grid(
            row=0, column=0, sticky="nsew", padx=6
        )
        StatCard(
            stat_row, "Income (This Month)", f"${month_summary['income']:,.2f}", "", Theme.SUCCESS
        ).grid(row=0, column=1, sticky="nsew", padx=6)
        StatCard(
            stat_row, "Expenses (This Month)", f"${month_summary['expenses']:,.2f}", "", Theme.DANGER
        ).grid(row=0, column=2, sticky="nsew", padx=6)

        accounts_panel = Card(self)
        accounts_panel.grid(row=2, column=0, sticky="ew", pady=(0, 16))
        accounts_panel.grid_columnconfigure(0, weight=1)
        SectionHeader(accounts_panel, "Accounts").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        if not accounts:
            ctk.CTkLabel(
                accounts_panel, text="No accounts yet. Add one to start tracking your finances.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 12),
            ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))
        else:
            for i, account in enumerate(accounts, start=1):
                self._build_account_row(accounts_panel, account, i)
            ctk.CTkLabel(accounts_panel, text="", height=6).grid(row=len(accounts) + 1, column=0)

        txn_panel = Card(self)
        txn_panel.grid(row=3, column=0, sticky="ew", pady=(0, 16))
        txn_panel.grid_columnconfigure(0, weight=1)
        SectionHeader(
            txn_panel, "Recent Transactions", "+ New Transaction", self._open_create_transaction_dialog
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        transactions = self.service.get_recent_transactions(limit=25)
        if not transactions:
            ctk.CTkLabel(
                txn_panel, text="No transactions logged yet.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 12),
            ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))
        else:
            for i, txn in enumerate(transactions, start=1):
                self._build_transaction_row(txn_panel, txn, i)
            ctk.CTkLabel(txn_panel, text="", height=6).grid(row=len(transactions) + 1, column=0)

    def _build_account_row(self, parent: ctk.CTkFrame, account, row: int) -> None:
        line = ctk.CTkFrame(parent, fg_color="transparent")
        line.grid(row=row, column=0, sticky="ew", padx=18, pady=4)
        line.grid_columnconfigure(0, weight=1)

        name = ctk.CTkLabel(
            line, text=f"{account.name}  ·  {account.account_type}", font=(Theme.FONT_FAMILY, 13),
            text_color=Theme.TEXT_PRIMARY, anchor="w",
        )
        name.grid(row=0, column=0, sticky="w")

        balance = self.service.get_account_balance(account.id)
        balance_label = ctk.CTkLabel(
            line, text=f"${balance:,.2f}", font=(Theme.FONT_FAMILY, 13, "bold"),
            text_color=Theme.SUCCESS if balance >= 0 else Theme.DANGER,
        )
        balance_label.grid(row=0, column=1, sticky="e", padx=(8, 12))

        delete_btn = ctk.CTkButton(
            line, text="Delete", width=64, height=26, fg_color=Theme.DANGER, hover_color="#c93f43",
            font=(Theme.FONT_FAMILY, 11), command=lambda a=account: self._confirm_delete_account(a),
        )
        delete_btn.grid(row=0, column=2, sticky="e")

    def _build_transaction_row(self, parent: ctk.CTkFrame, txn, row: int) -> None:
        line = ctk.CTkFrame(parent, fg_color="transparent")
        line.grid(row=row, column=0, sticky="ew", padx=18, pady=4)
        line.grid_columnconfigure(0, weight=1)

        desc = txn.description or txn.category
        label = ctk.CTkLabel(
            line, text=f"{desc}  ·  {txn.occurred_at.strftime('%b %d, %Y')}",
            font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_PRIMARY, anchor="w",
        )
        label.grid(row=0, column=0, sticky="w")

        Badge(line, txn.transaction_type, TXN_COLORS.get(txn.transaction_type, Theme.ACCENT)).grid(
            row=0, column=1, sticky="e", padx=(8, 8)
        )

        sign = "+" if txn.transaction_type == "Income" else "-"
        amount_label = ctk.CTkLabel(
            line, text=f"{sign}${float(txn.amount):,.2f}", font=(Theme.FONT_FAMILY, 12, "bold"),
            text_color=TXN_COLORS.get(txn.transaction_type, Theme.TEXT_PRIMARY),
        )
        amount_label.grid(row=0, column=2, sticky="e", padx=(0, 12))

        delete_btn = ctk.CTkButton(
            line, text="Delete", width=64, height=26, fg_color=Theme.BG_INPUT, hover_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY, font=(Theme.FONT_FAMILY, 11),
            command=lambda t=txn: self._delete_transaction(t.id),
        )
        delete_btn.grid(row=0, column=3, sticky="e")

    def _confirm_delete_account(self, account) -> None:
        ConfirmDialog(
            self, title="Delete Account",
            message=f"Delete '{account.name}' and all its transactions? This cannot be undone.",
            on_confirm=lambda: self._delete_account(account.id),
        )

    def _delete_account(self, account_id: int) -> None:
        self.service.delete_account(account_id)
        self.refresh()

    def _delete_transaction(self, transaction_id: int) -> None:
        self.service.delete_transaction(transaction_id)
        self.refresh()

    def _open_create_account_dialog(self) -> None:
        dialog = FormDialog(self, title="New Account", height=420)
        name_entry = dialog.labeled_entry(0, "Account Name", placeholder="e.g. Chase Checking")
        type_menu = dialog.labeled_optionmenu(1, "Type", list(ACCOUNT_TYPES), initial="Checking")
        institution_entry = dialog.labeled_entry(2, "Institution (optional)", placeholder="e.g. Chase")
        balance_entry = dialog.labeled_entry(3, "Starting Balance", placeholder="0.00")

        def _save() -> None:
            try:
                starting_balance = float(balance_entry.get().strip() or 0)
                self.service.create_account(
                    name=name_entry.get(), account_type=type_menu.get(),
                    institution=institution_entry.get(), starting_balance=starting_balance,
                )
            except ValueError:
                name_entry.configure(border_color=Theme.DANGER)
                return
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Create Account")

    def _open_create_transaction_dialog(self) -> None:
        accounts = self.service.get_active_accounts()
        if not accounts:
            self._open_create_account_dialog()
            return

        dialog = FormDialog(self, title="New Transaction", height=560)
        account_names = [a.name for a in accounts]
        account_menu = dialog.labeled_optionmenu(0, "Account", account_names, initial=account_names[0])
        type_menu = dialog.labeled_optionmenu(1, "Type", list(TRANSACTION_TYPES), initial="Expense")
        category_menu = dialog.labeled_optionmenu(2, "Category", list(TRANSACTION_CATEGORIES), initial="Other")
        amount_entry = dialog.labeled_entry(3, "Amount", placeholder="0.00")
        date_entry = dialog.labeled_entry(
            4, "Date (YYYY-MM-DD)", initial=datetime.now().strftime("%Y-%m-%d")
        )
        desc_entry = dialog.labeled_entry(5, "Description (optional)", placeholder="e.g. Grocery run")

        def _save() -> None:
            account = next((a for a in accounts if a.name == account_menu.get()), accounts[0])
            try:
                amount = float(amount_entry.get().strip())
                occurred_at = datetime.strptime(date_entry.get().strip(), "%Y-%m-%d").date()
                self.service.create_transaction(
                    account_id=account.id, transaction_type=type_menu.get(), category=category_menu.get(),
                    amount=amount, occurred_at=occurred_at, description=desc_entry.get(),
                )
            except ValueError:
                amount_entry.configure(border_color=Theme.DANGER)
                return
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Log Transaction")
