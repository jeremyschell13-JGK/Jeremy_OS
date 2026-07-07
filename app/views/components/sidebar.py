"""Primary left-hand navigation sidebar."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from app.config import AppMeta, Theme

NAV_ITEMS: list[tuple[str, str]] = [
    ("Dashboard", "dashboard"),
    ("Projects", "projects"),
    ("Tasks", "tasks"),
    ("Engineering", "engineering"),
    ("Finance", "finance"),
    ("Vehicles", "vehicles"),
    ("Property", "property"),
    ("Knowledge Base", "knowledge_base"),
    ("Calendar", "calendar"),
    ("Inbox", "inbox"),
    ("Notes", "notes"),
    ("AI Assistant", "ai_assistant"),
    ("Document Vault", "document_vault"),
    ("Reports", "reports"),
    ("Settings", "settings"),
]


class Sidebar(ctk.CTkFrame):
    """Fixed-width navigation rail with a button per application module."""

    def __init__(self, master, on_navigate: Callable[[str], None], **kwargs) -> None:
        super().__init__(
            master,
            width=Theme.SIDEBAR_WIDTH,
            fg_color=Theme.BG_SIDEBAR,
            corner_radius=0,
            **kwargs,
        )
        self.on_navigate = on_navigate
        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self.active_key: str | None = None

        self.grid_propagate(False)
        self.grid_rowconfigure(len(NAV_ITEMS) + 2, weight=1)

        self._build_header()
        self._build_nav_items()
        self._build_footer()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent", height=64)
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(20, 10))
        header.grid_propagate(False)

        title = ctk.CTkLabel(
            header,
            text=AppMeta.NAME,
            font=(Theme.FONT_FAMILY, 19, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            anchor="w",
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text=f"{AppMeta.OWNER} · {AppMeta.ORG}",
            font=(Theme.FONT_FAMILY, 11),
            text_color=Theme.TEXT_MUTED,
            anchor="w",
        )
        subtitle.pack(anchor="w")

    def _build_nav_items(self) -> None:
        for index, (label, key) in enumerate(NAV_ITEMS, start=1):
            button = ctk.CTkButton(
                self,
                text=label,
                anchor="w",
                corner_radius=Theme.CORNER_RADIUS_SM,
                fg_color="transparent",
                hover_color=Theme.BG_CARD,
                text_color=Theme.TEXT_SECONDARY,
                font=(Theme.FONT_FAMILY, 13),
                height=36,
                command=lambda k=key: self._handle_click(k),
            )
            button.grid(row=index, column=0, sticky="ew", padx=14, pady=2)
            self.nav_buttons[key] = button

    def _build_footer(self) -> None:
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=len(NAV_ITEMS) + 2, column=0, sticky="sew", padx=18, pady=16)
        version_label = ctk.CTkLabel(
            footer,
            text=f"v{AppMeta.VERSION}",
            font=(Theme.FONT_FAMILY, 10),
            text_color=Theme.TEXT_MUTED,
        )
        version_label.pack(anchor="w")

    def _handle_click(self, key: str) -> None:
        self.set_active(key)
        self.on_navigate(key)

    def set_active(self, key: str) -> None:
        """Highlight the given nav key and un-highlight the previous one."""
        if self.active_key and self.active_key in self.nav_buttons:
            self.nav_buttons[self.active_key].configure(
                fg_color="transparent", text_color=Theme.TEXT_SECONDARY
            )
        if key in self.nav_buttons:
            self.nav_buttons[key].configure(
                fg_color=Theme.ACCENT_SOFT, text_color=Theme.TEXT_PRIMARY
            )
        self.active_key = key
