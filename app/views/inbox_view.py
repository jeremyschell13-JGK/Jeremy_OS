"""Inbox module — unified capture point with triage into Tasks."""

from __future__ import annotations

import customtkinter as ctk

from app.config import Theme
from app.models.inbox_message import INBOX_SOURCES
from app.models.task import TASK_DOMAINS, TASK_PRIORITIES
from app.services.inbox_service import InboxService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader
from app.views.components.dialogs import ConfirmDialog, FormDialog


class InboxView(ctk.CTkScrollableFrame):
    """Triage screen: capture items, then convert to tasks or archive them."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.service = InboxService()
        self.grid_columnconfigure(0, weight=1)
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the inbox list from current data."""
        for child in self.winfo_children():
            child.destroy()

        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 16))
        header_row.grid_columnconfigure(0, weight=1)
        SectionHeader(header_row, "Inbox", "+ Capture Item", self._open_create_dialog).grid(
            row=0, column=0, sticky="ew"
        )

        messages = self.service.get_active_messages()
        if not messages:
            ctk.CTkLabel(
                self, text="Inbox zero. Capture something new when it comes up.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 13),
            ).grid(row=1, column=0, sticky="w", pady=20)
            return

        for i, message in enumerate(messages, start=1):
            self._build_message_row(message, i)

    def _build_message_row(self, message, row: int) -> None:
        card = Card(self, corner_radius=Theme.CORNER_RADIUS_SM)
        card.grid(row=row, column=0, sticky="ew", pady=5)
        card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 4))
        top_row.grid_columnconfigure(0, weight=1)

        subject_text = message.subject if message.is_read else f"\u25CF  {message.subject}"
        ctk.CTkLabel(
            top_row, text=subject_text, font=(Theme.FONT_FAMILY, 14, "bold"),
            text_color=Theme.TEXT_PRIMARY, anchor="w",
        ).grid(row=0, column=0, sticky="w")

        Badge(top_row, message.source, Theme.INFO).grid(row=0, column=1, sticky="e")

        if message.body:
            ctk.CTkLabel(
                card, text=message.body, font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_SECONDARY,
                anchor="w", wraplength=700, justify="left",
            ).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 8))

        meta_bits = [message.created_at.strftime("%b %d, %Y %H:%M")]
        if message.sender:
            meta_bits.append(f"From: {message.sender}")
        ctk.CTkLabel(
            card, text="  ·  ".join(meta_bits), font=(Theme.FONT_FAMILY, 10), text_color=Theme.TEXT_MUTED, anchor="w",
        ).grid(row=2, column=0, sticky="w", padx=16, pady=(0, 10))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 14))

        ctk.CTkButton(
            button_row, text="Convert to Task", width=130, height=28, fg_color=Theme.ACCENT,
            hover_color=Theme.ACCENT_HOVER, font=(Theme.FONT_FAMILY, 11),
            command=lambda m=message: self._open_convert_dialog(m),
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            button_row, text="Archive", width=80, height=28, fg_color=Theme.BG_INPUT,
            hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, font=(Theme.FONT_FAMILY, 11),
            command=lambda m=message: self._archive(m.id),
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            button_row, text="Delete", width=64, height=28, fg_color=Theme.DANGER,
            hover_color="#c93f43", font=(Theme.FONT_FAMILY, 11),
            command=lambda m=message: self._confirm_delete(m),
        ).pack(side="left", padx=6)

        if not message.is_read:
            card.bind("<Enter>", lambda _e, m=message: self.service.mark_read(m.id))

    def _archive(self, message_id: int) -> None:
        self.service.archive(message_id)
        self.refresh()

    def _confirm_delete(self, message) -> None:
        ConfirmDialog(
            self, title="Delete Inbox Item", message=f"Delete '{message.subject}'? This cannot be undone.",
            on_confirm=lambda: self._delete(message.id),
        )

    def _delete(self, message_id: int) -> None:
        self.service.delete(message_id)
        self.refresh()

    def _open_create_dialog(self) -> None:
        dialog = FormDialog(self, title="Capture Item", height=460)
        subject_entry = dialog.labeled_entry(0, "Subject", placeholder="What came up?")
        body_box = dialog.labeled_textbox(1, "Details (optional)")
        source_menu = dialog.labeled_optionmenu(2, "Source", list(INBOX_SOURCES), initial="Manual")
        sender_entry = dialog.labeled_entry(3, "From (optional)")

        def _save() -> None:
            try:
                self.service.capture(
                    subject=subject_entry.get(), body=body_box.get("1.0", "end").strip(),
                    source=source_menu.get(), sender=sender_entry.get(),
                )
            except ValueError:
                subject_entry.configure(border_color=Theme.DANGER)
                return
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Capture")

    def _open_convert_dialog(self, message) -> None:
        dialog = FormDialog(self, title="Convert to Task", height=340)
        domain_menu = dialog.labeled_optionmenu(0, "Domain", list(TASK_DOMAINS), initial="General")
        priority_menu = dialog.labeled_optionmenu(1, "Priority", list(TASK_PRIORITIES), initial="Medium")

        def _save() -> None:
            self.service.convert_to_task(
                message_id=message.id, domain=domain_menu.get(), priority=priority_menu.get()
            )
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Create Task")
