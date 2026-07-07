"""Property module — investment portfolio overview and per-property expenses."""

from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from app.config import STATUS_COLORS, Theme
from app.models.property_asset import PROPERTY_STATUSES
from app.services.property_service import PropertyService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader, StatCard
from app.views.components.dialogs import ConfirmDialog, FormDialog


class PropertyView(ctk.CTkScrollableFrame):
    """Portfolio KPIs plus a card per property with cash flow and expenses."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.service = PropertyService()
        self.grid_columnconfigure(0, weight=1)
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the whole Property screen from current data."""
        for child in self.winfo_children():
            child.destroy()

        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 16))
        header_row.grid_columnconfigure(0, weight=1)
        SectionHeader(header_row, "Property", "+ New Property", self._open_create_dialog).grid(
            row=0, column=0, sticky="ew"
        )

        summary = self.service.get_portfolio_summary()
        stat_row = ctk.CTkFrame(self, fg_color="transparent")
        stat_row.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        stat_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="prop")

        StatCard(stat_row, "Portfolio Value", f"${summary['total_value']:,.2f}", "", Theme.ACCENT).grid(
            row=0, column=0, sticky="nsew", padx=6
        )
        StatCard(stat_row, "Total Equity", f"${summary['total_equity']:,.2f}", "", Theme.SUCCESS).grid(
            row=0, column=1, sticky="nsew", padx=6
        )
        cash_flow = summary["monthly_cash_flow"]
        StatCard(
            stat_row, "Monthly Cash Flow", f"${cash_flow:,.2f}", "",
            Theme.SUCCESS if cash_flow >= 0 else Theme.DANGER,
        ).grid(row=0, column=2, sticky="nsew", padx=6)

        properties = self.service.get_all_properties()
        if not properties:
            ctk.CTkLabel(
                self, text="No properties yet. Add one to start tracking your portfolio.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 13),
            ).grid(row=2, column=0, sticky="w", pady=20)
            return

        for i, prop in enumerate(properties, start=2):
            self._build_property_card(prop, i)

    def _build_property_card(self, prop, row: int) -> None:
        card = Card(self)
        card.grid(row=row, column=0, sticky="ew", pady=8)
        card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 4))
        top_row.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            top_row, text=prop.name, font=(Theme.FONT_FAMILY, 16, "bold"),
            text_color=Theme.TEXT_PRIMARY, anchor="w",
        )
        title.grid(row=0, column=0, sticky="w")

        Badge(top_row, prop.status, STATUS_COLORS.get(prop.status, Theme.TEXT_MUTED)).grid(
            row=0, column=1, sticky="e", padx=(0, 8)
        )

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=0, column=1, sticky="e", padx=18)

        if prop.address:
            ctk.CTkLabel(
                card, text=prop.address, font=(Theme.FONT_FAMILY, 11),
                text_color=Theme.TEXT_MUTED, anchor="w",
            ).grid(row=1, column=0, sticky="w", padx=18)

        stats_text = (
            f"Value: ${float(prop.current_value or 0):,.0f}  ·  "
            f"Rent: ${float(prop.monthly_rent_income or 0):,.0f}/mo  ·  "
            f"Cash Flow: ${prop.monthly_cash_flow:,.0f}/mo"
        )
        ctk.CTkLabel(
            card, text=stats_text, font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_SECONDARY, anchor="w",
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=18, pady=(6, 12))

        action_row = ctk.CTkFrame(card, fg_color="transparent")
        action_row.grid(row=3, column=0, columnspan=2, sticky="ew", padx=18, pady=(0, 16))

        ctk.CTkButton(
            action_row, text="Log Expense", width=110, height=28, fg_color=Theme.ACCENT,
            hover_color=Theme.ACCENT_HOVER, font=(Theme.FONT_FAMILY, 11),
            command=lambda p=prop: self._open_log_expense_dialog(p),
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            action_row, text="Edit", width=56, height=28, fg_color=Theme.BG_INPUT,
            hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, font=(Theme.FONT_FAMILY, 11),
            command=lambda p=prop: self._open_edit_dialog(p),
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            action_row, text="Delete", width=64, height=28, fg_color=Theme.DANGER,
            hover_color="#c93f43", font=(Theme.FONT_FAMILY, 11),
            command=lambda p=prop: self._confirm_delete(p),
        ).pack(side="left", padx=6)

    def _confirm_delete(self, prop) -> None:
        ConfirmDialog(
            self, title="Delete Property",
            message=f"Delete '{prop.name}' and all its expenses? This cannot be undone.",
            on_confirm=lambda: self._delete_property(prop.id),
        )

    def _delete_property(self, property_id: int) -> None:
        self.service.delete_property(property_id)
        self.refresh()

    def _open_create_dialog(self) -> None:
        dialog = FormDialog(self, title="New Property", height=680)
        name_entry = dialog.labeled_entry(0, "Property Name", placeholder="e.g. 123 Maple St Duplex")
        address_entry = dialog.labeled_entry(1, "Address (optional)")
        status_menu = dialog.labeled_optionmenu(2, "Status", list(PROPERTY_STATUSES), initial="Considering")
        price_entry = dialog.labeled_entry(3, "Purchase Price (optional)", placeholder="0.00")
        value_entry = dialog.labeled_entry(4, "Current Value (optional)", placeholder="0.00")
        rent_entry = dialog.labeled_entry(5, "Monthly Rent Income (optional)", placeholder="0.00")
        expenses_entry = dialog.labeled_entry(6, "Monthly Expenses (optional)", placeholder="0.00")
        mortgage_entry = dialog.labeled_entry(7, "Mortgage Balance (optional)", placeholder="0.00")

        def _save() -> None:
            def _f(entry) -> float | None:
                raw = entry.get().strip()
                return float(raw) if raw else None

            try:
                self.service.create_property(
                    name=name_entry.get(), address=address_entry.get(), status=status_menu.get(),
                    purchase_price=_f(price_entry), current_value=_f(value_entry),
                    monthly_rent_income=_f(rent_entry), monthly_expenses=_f(expenses_entry),
                    mortgage_balance=_f(mortgage_entry),
                )
            except ValueError:
                name_entry.configure(border_color=Theme.DANGER)
                return
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Add Property")

    def _open_edit_dialog(self, prop) -> None:
        dialog = FormDialog(self, title="Edit Property", height=680)
        name_entry = dialog.labeled_entry(0, "Property Name", initial=prop.name)
        address_entry = dialog.labeled_entry(1, "Address", initial=prop.address or "")
        status_menu = dialog.labeled_optionmenu(2, "Status", list(PROPERTY_STATUSES), initial=prop.status)
        value_entry = dialog.labeled_entry(3, "Current Value", initial=str(prop.current_value or ""))
        rent_entry = dialog.labeled_entry(4, "Monthly Rent Income", initial=str(prop.monthly_rent_income or ""))
        expenses_entry = dialog.labeled_entry(5, "Monthly Expenses", initial=str(prop.monthly_expenses or ""))
        mortgage_entry = dialog.labeled_entry(6, "Mortgage Balance", initial=str(prop.mortgage_balance or ""))

        def _save() -> None:
            def _f(entry) -> float | None:
                raw = entry.get().strip()
                return float(raw) if raw else None

            prop.name = name_entry.get().strip() or prop.name
            prop.address = address_entry.get().strip() or None
            prop.status = status_menu.get()
            prop.current_value = _f(value_entry)
            prop.monthly_rent_income = _f(rent_entry)
            prop.monthly_expenses = _f(expenses_entry)
            prop.mortgage_balance = _f(mortgage_entry)
            self.service.update_property(prop)
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Save Changes")

    def _open_log_expense_dialog(self, prop) -> None:
        dialog = FormDialog(self, title=f"Log Expense — {prop.name}", height=420)
        desc_entry = dialog.labeled_entry(0, "Description", placeholder="e.g. HVAC repair")
        amount_entry = dialog.labeled_entry(1, "Amount", placeholder="0.00")
        date_entry = dialog.labeled_entry(2, "Date (YYYY-MM-DD)", initial=datetime.now().strftime("%Y-%m-%d"))

        def _save() -> None:
            try:
                amount = float(amount_entry.get().strip())
                incurred_on = datetime.strptime(date_entry.get().strip(), "%Y-%m-%d").date()
            except ValueError:
                amount_entry.configure(border_color=Theme.DANGER)
                return
            self.service.add_expense(
                property_id=prop.id, description=desc_entry.get(), amount=amount, incurred_on=incurred_on,
            )
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Log Expense")
