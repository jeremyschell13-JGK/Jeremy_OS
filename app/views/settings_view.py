"""Settings module — backup management, app info, and storage locations."""

from __future__ import annotations

import subprocess
import sys

import customtkinter as ctk

from app.config import AppMeta, Paths, Theme
from app.core.db.backup import BackupManager
from app.repositories.settings_repository import SettingsRepository
from app.services.ai_assistant_service import AVAILABLE_MODELS, AIAssistantService
from app.views.components.cards import Card, SectionHeader
from app.views.components.dialogs import ConfirmDialog


class SettingsView(ctk.CTkScrollableFrame):
    """Backup/restore controls, storage locations, and app metadata."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.backup_manager = BackupManager()
        self.settings_repo = SettingsRepository()
        self.ai_service = AIAssistantService()
        self.grid_columnconfigure(0, weight=1)
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the Settings screen from current data."""
        for child in self.winfo_children():
            child.destroy()

        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 16))
        ctk.CTkLabel(
            header_row, text="Settings", font=(Theme.FONT_FAMILY, 26, "bold"), text_color=Theme.TEXT_PRIMARY,
        ).pack(anchor="w")

        self._build_backup_panel()
        self._build_ai_panel()
        self._build_storage_panel()
        self._build_about_panel()

    def _build_backup_panel(self) -> None:
        panel = Card(self)
        panel.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "Backups", "Create Backup Now", self._create_backup_now).grid(
            row=0, column=0, sticky="ew", padx=18, pady=(16, 8)
        )

        ctk.CTkLabel(
            panel,
            text=(
                "Jeremy OS automatically backs up your database before every schema migration, "
                "and at most once every 12 hours during normal use. The most recent 30 backups are kept."
            ),
            font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_SECONDARY, anchor="w",
            wraplength=760, justify="left",
        ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 12))

        backups = self.backup_manager.list_backups()
        if not backups:
            ctk.CTkLabel(
                panel, text="No backups yet.", text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 12),
            ).grid(row=2, column=0, sticky="w", padx=18, pady=(0, 18))
            return

        for i, backup in enumerate(backups[:10], start=2):
            self._build_backup_row(panel, backup, i)
        ctk.CTkLabel(panel, text="", height=6).grid(row=len(backups[:10]) + 2, column=0)

    def _build_backup_row(self, parent: ctk.CTkFrame, backup, row: int) -> None:
        line = ctk.CTkFrame(parent, fg_color="transparent")
        line.grid(row=row, column=0, sticky="ew", padx=18, pady=4)
        line.grid_columnconfigure(0, weight=1)

        size_kb = backup.size_bytes / 1024
        label_text = (
            f"{backup.created_at.strftime('%b %d, %Y %H:%M')}  ·  {backup.reason}  ·  {size_kb:,.0f} KB"
        )
        ctk.CTkLabel(
            line, text=label_text, font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_PRIMARY, anchor="w",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            line, text="Restore", width=80, height=26, fg_color=Theme.WARNING, hover_color="#c98a2f",
            font=(Theme.FONT_FAMILY, 11), text_color="#0a0a0a",
            command=lambda b=backup: self._confirm_restore(b),
        ).grid(row=0, column=1, sticky="e")

    def _create_backup_now(self) -> None:
        self.backup_manager.create_backup(reason="manual")
        self.refresh()

    def _confirm_restore(self, backup) -> None:
        ConfirmDialog(
            self, title="Restore Backup",
            message=(
                f"Restore database from the backup created on "
                f"{backup.created_at.strftime('%b %d, %Y %H:%M')}?\n\n"
                "Your current database will be safety-backed-up first, then replaced. "
                "You must restart Jeremy OS after this completes."
            ),
            on_confirm=lambda: self._restore_backup(backup),
        )

    def _restore_backup(self, backup) -> None:
        self.backup_manager.restore_backup(backup.path)
        self.refresh()

    def _build_ai_panel(self) -> None:
        panel = Card(self)
        panel.grid(row=2, column=0, sticky="ew", pady=(0, 16))
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "AI Assistant").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        ctk.CTkLabel(
            panel,
            text=(
                "The AI Assistant uses your own Anthropic API key, sent directly from this app to "
                "Anthropic's servers. Your key is stored locally in this app's database and is never "
                "shared anywhere else. Get a key at console.anthropic.com."
            ),
            font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_SECONDARY, anchor="w",
            wraplength=760, justify="left",
        ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 12))

        key_row = ctk.CTkFrame(panel, fg_color="transparent")
        key_row.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 10))
        key_row.grid_columnconfigure(0, weight=1)

        existing_key = self.ai_service.get_api_key() or ""
        masked = ("\u2022" * 12 + existing_key[-4:]) if existing_key else ""
        self.api_key_entry = ctk.CTkEntry(
            key_row, placeholder_text="sk-ant-...", fg_color=Theme.BG_INPUT, border_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY, height=34, show="\u2022",
        )
        if masked:
            self.api_key_entry.insert(0, existing_key)
        self.api_key_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        ctk.CTkButton(
            key_row, text="Save Key", width=100, height=34, fg_color=Theme.ACCENT, hover_color=Theme.ACCENT_HOVER,
            command=self._save_api_key,
        ).grid(row=0, column=1)

        model_row = ctk.CTkFrame(panel, fg_color="transparent")
        model_row.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 16))

        ctk.CTkLabel(
            model_row, text="Model:", font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_SECONDARY,
        ).pack(side="left", padx=(0, 10))

        self.model_menu = ctk.CTkOptionMenu(
            model_row, values=AVAILABLE_MODELS, fg_color=Theme.BG_INPUT, button_color=Theme.ACCENT,
            button_hover_color=Theme.ACCENT_HOVER, text_color=Theme.TEXT_PRIMARY,
            command=self._save_model, width=220,
        )
        self.model_menu.set(self.ai_service.get_model())
        self.model_menu.pack(side="left")

    def _save_api_key(self) -> None:
        key = self.api_key_entry.get().strip()
        if key:
            self.ai_service.set_api_key(key)
        self.refresh()

    def _save_model(self, value: str) -> None:
        self.ai_service.set_model(value)

    def _build_storage_panel(self) -> None:
        panel = Card(self)
        panel.grid(row=3, column=0, sticky="ew", pady=(0, 16))
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "Storage Locations").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        locations = [
            ("Database", Paths.DATABASE_FILE),
            ("Backups", Paths.BACKUPS_DIR),
            ("Document Vault", Paths.VAULT_DIR),
            ("Logs", Paths.LOGS_DIR),
        ]
        for i, (label, path) in enumerate(locations, start=1):
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", padx=18, pady=4)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row, text=label, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_SECONDARY, width=140,
                anchor="w",
            ).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(
                row, text=str(path), font=(Theme.FONT_FAMILY_MONO, 11), text_color=Theme.TEXT_MUTED, anchor="w",
            ).grid(row=0, column=1, sticky="w")

            open_btn = ctk.CTkButton(
                row, text="Open Folder", width=100, height=26, fg_color=Theme.BG_INPUT,
                hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, font=(Theme.FONT_FAMILY, 11),
                command=lambda p=path: self._open_folder(p),
            )
            open_btn.grid(row=0, column=2, sticky="e")

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(locations) + 1, column=0)

    def _open_folder(self, path) -> None:
        folder = path if path.is_dir() else path.parent
        folder.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            subprocess.Popen(["explorer", str(folder)])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(folder)])
        else:
            subprocess.Popen(["xdg-open", str(folder)])

    def _build_about_panel(self) -> None:
        panel = Card(self)
        panel.grid(row=4, column=0, sticky="ew", pady=(0, 16))
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "About").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        info_lines = [
            f"{AppMeta.NAME} v{AppMeta.VERSION}",
            f"Owner: {AppMeta.OWNER} ({AppMeta.ORG})",
            f"Schema version target: {AppMeta.DB_SCHEMA_TARGET_VERSION}",
        ]
        for i, line in enumerate(info_lines, start=1):
            ctk.CTkLabel(
                panel, text=line, font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_SECONDARY, anchor="w",
            ).grid(row=i, column=0, sticky="w", padx=18, pady=2)

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(info_lines) + 1, column=0)
