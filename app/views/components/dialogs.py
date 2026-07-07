"""Reusable modal dialog helpers."""

from __future__ import annotations

from typing import Callable, Optional

import customtkinter as ctk

from app.config import Theme


class ConfirmDialog(ctk.CTkToplevel):
    """A simple Yes/No confirmation modal."""

    def __init__(self, master, title: str, message: str, on_confirm: Callable[[], None]) -> None:
        super().__init__(master)
        self.title(title)
        self.geometry("420x180")
        self.configure(fg_color=Theme.BG_SECONDARY)
        self.resizable(False, False)
        self.grab_set()
        self.transient(master)

        label = ctk.CTkLabel(
            self,
            text=message,
            font=(Theme.FONT_FAMILY, 13),
            text_color=Theme.TEXT_PRIMARY,
            wraplength=360,
            justify="left",
        )
        label.pack(padx=24, pady=(24, 16), fill="both", expand=True)

        button_row = ctk.CTkFrame(self, fg_color="transparent")
        button_row.pack(padx=24, pady=(0, 20), fill="x")

        cancel_btn = ctk.CTkButton(
            button_row,
            text="Cancel",
            fg_color=Theme.BG_CARD,
            hover_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY,
            command=self.destroy,
        )
        cancel_btn.pack(side="left", expand=True, fill="x", padx=(0, 8))

        def _confirm() -> None:
            self.destroy()
            on_confirm()

        confirm_btn = ctk.CTkButton(
            button_row,
            text="Confirm",
            fg_color=Theme.DANGER,
            hover_color="#c93f43",
            command=_confirm,
        )
        confirm_btn.pack(side="left", expand=True, fill="x", padx=(8, 0))


class FormDialog(ctk.CTkToplevel):
    """A generic scrollable modal form container.

    Callers add widgets to `self.form` (a CTkFrame) and then call
    `add_actions(on_save)` to append Save/Cancel buttons at the bottom.
    """

    def __init__(self, master, title: str, width: int = 460, height: int = 520) -> None:
        super().__init__(master)
        self.title(title)
        self.geometry(f"{width}x{height}")
        self.configure(fg_color=Theme.BG_SECONDARY)
        self.grab_set()
        self.transient(master)
        self.resizable(False, False)

        header = ctk.CTkLabel(
            self,
            text=title,
            font=(Theme.FONT_FAMILY, 18, "bold"),
            text_color=Theme.TEXT_PRIMARY,
        )
        header.pack(anchor="w", padx=24, pady=(20, 10))

        self.form = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.form.pack(fill="both", expand=True, padx=24, pady=(0, 10))
        self.form.grid_columnconfigure(0, weight=1)

        self._button_row = ctk.CTkFrame(self, fg_color="transparent")
        self._button_row.pack(fill="x", padx=24, pady=(0, 20))

    def add_actions(self, on_save: Callable[[], None], save_label: str = "Save") -> None:
        """Attach Cancel / Save buttons to the bottom of the dialog."""
        cancel_btn = ctk.CTkButton(
            self._button_row,
            text="Cancel",
            fg_color=Theme.BG_CARD,
            hover_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY,
            command=self.destroy,
        )
        cancel_btn.pack(side="left", expand=True, fill="x", padx=(0, 8))

        save_btn = ctk.CTkButton(
            self._button_row,
            text=save_label,
            fg_color=Theme.ACCENT,
            hover_color=Theme.ACCENT_HOVER,
            command=on_save,
        )
        save_btn.pack(side="left", expand=True, fill="x", padx=(8, 0))

    def labeled_entry(
        self, row: int, label: str, placeholder: str = "", initial: str = ""
    ) -> ctk.CTkEntry:
        """Add a label + single-line entry pair to the form grid and return the entry."""
        lbl = ctk.CTkLabel(
            self.form, text=label, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_SECONDARY, anchor="w"
        )
        lbl.grid(row=row * 2, column=0, sticky="w", pady=(10, 2))
        entry = ctk.CTkEntry(
            self.form,
            placeholder_text=placeholder,
            fg_color=Theme.BG_INPUT,
            border_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY,
            height=34,
        )
        if initial:
            entry.insert(0, initial)
        entry.grid(row=row * 2 + 1, column=0, sticky="ew")
        return entry

    def labeled_textbox(
        self, row: int, label: str, initial: str = "", height: int = 90
    ) -> ctk.CTkTextbox:
        """Add a label + multi-line textbox pair to the form grid and return the textbox."""
        lbl = ctk.CTkLabel(
            self.form, text=label, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_SECONDARY, anchor="w"
        )
        lbl.grid(row=row * 2, column=0, sticky="w", pady=(10, 2))
        box = ctk.CTkTextbox(
            self.form, height=height, fg_color=Theme.BG_INPUT, border_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY
        )
        if initial:
            box.insert("1.0", initial)
        box.grid(row=row * 2 + 1, column=0, sticky="ew")
        return box

    def labeled_optionmenu(
        self, row: int, label: str, values: list[str], initial: Optional[str] = None
    ) -> ctk.CTkOptionMenu:
        """Add a label + dropdown pair to the form grid and return the option menu."""
        lbl = ctk.CTkLabel(
            self.form, text=label, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_SECONDARY, anchor="w"
        )
        lbl.grid(row=row * 2, column=0, sticky="w", pady=(10, 2))
        var = ctk.StringVar(value=initial or (values[0] if values else ""))
        menu = ctk.CTkOptionMenu(
            self.form,
            values=values,
            variable=var,
            fg_color=Theme.BG_INPUT,
            button_color=Theme.ACCENT,
            button_hover_color=Theme.ACCENT_HOVER,
            text_color=Theme.TEXT_PRIMARY,
        )
        menu.grid(row=row * 2 + 1, column=0, sticky="ew")
        return menu
