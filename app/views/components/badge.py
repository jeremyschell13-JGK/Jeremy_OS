"""Small colored pill/badge component used for statuses and priorities."""

from __future__ import annotations

import customtkinter as ctk

from app.config import Theme


class Badge(ctk.CTkLabel):
    """A small rounded label used to render a status or priority tag."""

    def __init__(self, master, text: str, color: str, **kwargs) -> None:
        super().__init__(
            master,
            text=text,
            fg_color=color,
            text_color="#0a0a0a" if _is_light(color) else "#ffffff",
            corner_radius=Theme.CORNER_RADIUS_SM,
            font=(Theme.FONT_FAMILY, 11, "bold"),
            padx=10,
            pady=3,
            **kwargs,
        )


def _is_light(hex_color: str) -> bool:
    """Rough luminance check so badge text stays readable on any fill color."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) < 6:
        return False
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
    luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    return luminance > 0.6
