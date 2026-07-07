"""Status screen shown for modules whose full UI has not shipped yet.

Jeremy OS is built incrementally, sprint by sprint. This view gives an
honest, functional status page (not a fake feature) for modules where the
database schema and backend already exist but the CustomTkinter UI is still
being built out.
"""

from __future__ import annotations

import customtkinter as ctk

from app.config import Theme
from app.views.components.cards import Card

MODULE_TITLES: dict[str, str] = {}

MODULE_STATUS: dict[str, str] = {}


class ComingSoonView(ctk.CTkFrame):
    """Displayed when a sidebar module doesn't have a dedicated UI yet."""

    def __init__(self, master, module_key: str, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        title = MODULE_TITLES.get(module_key, module_key.title())
        status = MODULE_STATUS.get(module_key, "This module is scheduled for an upcoming sprint.")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        card = Card(self)
        card.grid(row=0, column=0, padx=40, pady=40)

        heading = ctk.CTkLabel(
            card,
            text=title,
            font=(Theme.FONT_FAMILY, 24, "bold"),
            text_color=Theme.TEXT_PRIMARY,
        )
        heading.pack(padx=40, pady=(36, 8))

        body = ctk.CTkLabel(
            card,
            text=status,
            font=(Theme.FONT_FAMILY, 13),
            text_color=Theme.TEXT_SECONDARY,
            wraplength=420,
            justify="center",
        )
        body.pack(padx=40, pady=(0, 36))

    def refresh(self) -> None:
        """No dynamic data on this screen; present for interface consistency."""
        return
