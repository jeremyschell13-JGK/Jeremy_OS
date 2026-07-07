"""Reusable card-style containers for dashboard widgets and list rows."""

from __future__ import annotations

from typing import Callable, Optional

import customtkinter as ctk

from app.config import Theme


class Card(ctk.CTkFrame):
    """Base rounded surface card matching the app's dark theme."""

    def __init__(self, master, **kwargs) -> None:
        kwargs.setdefault("fg_color", Theme.BG_CARD)
        kwargs.setdefault("corner_radius", Theme.CORNER_RADIUS_LG)
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("border_color", Theme.BORDER)
        super().__init__(master, **kwargs)


class StatCard(Card):
    """A dashboard KPI widget: big number, label, and optional accent color.

    If `on_click` is provided, the whole card becomes clickable (cursor
    changes to a hand on hover) and invokes the callback with no arguments.
    """

    def __init__(
        self,
        master,
        title: str,
        value: str,
        subtitle: str = "",
        accent: str = Theme.ACCENT,
        on_click: Optional[Callable[[], None]] = None,
        **kwargs,
    ) -> None:
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)

        accent_bar = ctk.CTkFrame(self, fg_color=accent, width=4, corner_radius=2)
        accent_bar.grid(row=0, column=0, rowspan=3, sticky="nsw", padx=(0, 0), pady=8)

        title_label = ctk.CTkLabel(
            self,
            text=title.upper(),
            font=(Theme.FONT_FAMILY, 11, "bold"),
            text_color=Theme.TEXT_SECONDARY,
            anchor="w",
        )
        title_label.grid(row=0, column=1, sticky="w", padx=(14, 16), pady=(14, 0))

        value_label = ctk.CTkLabel(
            self,
            text=value,
            font=(Theme.FONT_FAMILY, 28, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            anchor="w",
        )
        value_label.grid(row=1, column=1, sticky="w", padx=(14, 16))

        subtitle_label: Optional[ctk.CTkLabel] = None
        if subtitle:
            subtitle_label = ctk.CTkLabel(
                self,
                text=subtitle,
                font=(Theme.FONT_FAMILY, 11),
                text_color=Theme.TEXT_MUTED,
                anchor="w",
            )
            subtitle_label.grid(row=2, column=1, sticky="w", padx=(14, 16), pady=(0, 14))
        else:
            ctk.CTkLabel(self, text="", height=1).grid(row=2, column=1, pady=(0, 10))

        if on_click is not None:
            clickable_widgets = [self, title_label, value_label]
            if subtitle_label is not None:
                clickable_widgets.append(subtitle_label)
            for widget in clickable_widgets:
                widget.configure(cursor="hand2")
                widget.bind("<Button-1>", lambda _e: on_click())
                widget.bind("<Enter>", lambda _e: self.configure(border_color=accent))
                widget.bind("<Leave>", lambda _e: self.configure(border_color=Theme.BORDER))


class SectionHeader(ctk.CTkFrame):
    """A row containing a section title and an optional action button."""

    def __init__(
        self,
        master,
        title: str,
        action_text: Optional[str] = None,
        on_action: Optional[Callable[[], None]] = None,
        **kwargs,
    ) -> None:
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)

        label = ctk.CTkLabel(
            self,
            text=title,
            font=(Theme.FONT_FAMILY, 18, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            anchor="w",
        )
        label.grid(row=0, column=0, sticky="w")

        if action_text and on_action:
            button = ctk.CTkButton(
                self,
                text=action_text,
                width=140,
                height=32,
                corner_radius=Theme.CORNER_RADIUS_SM,
                fg_color=Theme.ACCENT,
                hover_color=Theme.ACCENT_HOVER,
                font=(Theme.FONT_FAMILY, 12, "bold"),
                command=on_action,
            )
            button.grid(row=0, column=1, sticky="e")
