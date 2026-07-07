"""
Global configuration for Jeremy OS.

Centralizes filesystem paths, application constants, and theme tokens so
that every other module has a single source of truth to import from.
"""

from __future__ import annotations

import os
from pathlib import Path


class Paths:
    """Resolves and creates all filesystem locations used by the app."""

    # Root of the application (the folder containing this file's parent).
    ROOT: Path = Path(__file__).resolve().parent.parent

    DATA_DIR: Path = ROOT / "data"
    BACKUPS_DIR: Path = DATA_DIR / "backups"
    ATTACHMENTS_DIR: Path = DATA_DIR / "attachments"
    VAULT_DIR: Path = DATA_DIR / "vault"
    EXPORTS_DIR: Path = DATA_DIR / "exports"
    LOGS_DIR: Path = DATA_DIR / "logs"
    ASSETS_DIR: Path = ROOT / "assets"

    DATABASE_FILE: Path = DATA_DIR / "jeremy_os.db"

    @classmethod
    def ensure_all(cls) -> None:
        """Create every managed directory if it does not already exist."""
        for directory in (
            cls.DATA_DIR,
            cls.BACKUPS_DIR,
            cls.ATTACHMENTS_DIR,
            cls.VAULT_DIR,
            cls.EXPORTS_DIR,
            cls.LOGS_DIR,
            cls.ASSETS_DIR,
        ):
            directory.mkdir(parents=True, exist_ok=True)


class AppMeta:
    """Static application metadata."""

    NAME = "Jeremy OS"
    VERSION = "0.1.0"
    OWNER = "Jeremy"
    ORG = "EIS"
    DB_SCHEMA_TARGET_VERSION = 1  # bumped by each migration script


class Theme:
    """Design tokens for the CustomTkinter dark theme.

    Kept centralized so every view/component references the same
    palette instead of hard-coding hex values.
    """

    # Base surfaces
    BG_PRIMARY = "#0f1115"
    BG_SECONDARY = "#151821"
    BG_SIDEBAR = "#11131a"
    BG_CARD = "#1a1e29"
    BG_CARD_HOVER = "#232936"
    BG_INPUT = "#1c202b"
    BORDER = "#262b38"

    # Accent
    ACCENT = "#5865f2"
    ACCENT_HOVER = "#4752c4"
    ACCENT_SOFT = "#262c48"

    # Status colors
    SUCCESS = "#2fbf71"
    WARNING = "#e8a33d"
    DANGER = "#e5484d"
    INFO = "#3d9be8"

    # Text
    TEXT_PRIMARY = "#f2f3f5"
    TEXT_SECONDARY = "#9aa0ac"
    TEXT_MUTED = "#5f6673"

    # Fonts
    FONT_FAMILY = "Segoe UI"
    FONT_FAMILY_MONO = "Consolas"

    RADIUS = 10
    SIDEBAR_WIDTH = 230
    CORNER_RADIUS_SM = 6
    CORNER_RADIUS_LG = 14


PRIORITY_COLORS = {
    "Low": Theme.INFO,
    "Medium": Theme.WARNING,
    "High": Theme.DANGER,
    "Critical": "#ff3860",
}

STATUS_COLORS = {
    "Not Started": Theme.TEXT_MUTED,
    "In Progress": Theme.INFO,
    "Blocked": Theme.DANGER,
    "Completed": Theme.SUCCESS,
    "On Hold": Theme.WARNING,
}
