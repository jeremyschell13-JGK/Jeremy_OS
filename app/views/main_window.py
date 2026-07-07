"""Main application window: hosts the sidebar and the routed content area."""

from __future__ import annotations

import customtkinter as ctk

from app.config import AppMeta, Theme
from app.views.ai_assistant_view import AIAssistantView
from app.views.calendar_view import CalendarView
from app.views.components.sidebar import Sidebar
from app.views.dashboard_view import DashboardView
from app.views.document_vault_view import DocumentVaultView
from app.views.engineering_view import EngineeringView
from app.views.finance_view import FinanceView
from app.views.inbox_view import InboxView
from app.views.knowledge_base_view import KnowledgeBaseView
from app.views.notes_view import NotesView
from app.views.projects_view import ProjectsView
from app.views.property_view import PropertyView
from app.views.reports_view import ReportsView
from app.views.settings_view import SettingsView
from app.views.tasks_view import TasksView
from app.views.vehicles_view import VehiclesView

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class MainWindow(ctk.CTk):
    """Top-level window: sidebar + a swappable content frame."""

    def __init__(self) -> None:
        super().__init__()
        self.title(f"{AppMeta.NAME} — {AppMeta.OWNER}")
        self.geometry("1360x860")
        self.minsize(1100, 700)
        self.configure(fg_color=Theme.BG_PRIMARY)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.sidebar = Sidebar(self, on_navigate=self.navigate_to)
        self.sidebar.grid(row=0, column=0, sticky="ns")

        self.content_container = ctk.CTkFrame(self, fg_color=Theme.BG_PRIMARY, corner_radius=0)
        self.content_container.grid(row=0, column=1, sticky="nsew")
        self.content_container.grid_rowconfigure(0, weight=1)
        self.content_container.grid_columnconfigure(0, weight=1)

        self._view_cache: dict[str, ctk.CTkBaseClass] = {}
        self._current_view: ctk.CTkBaseClass | None = None

        self.navigate_to("dashboard")

    def navigate_to(self, key: str) -> None:
        """Swap the visible content frame to the module identified by `key`."""
        self.sidebar.set_active(key)

        if self._current_view is not None:
            self._current_view.grid_forget()

        view = self._view_cache.get(key)
        if view is None:
            view = self._create_view(key)
            self._view_cache[key] = view

        view.grid(row=0, column=0, sticky="nsew")
        if hasattr(view, "refresh"):
            view.refresh()
        self._current_view = view

    def _create_view(self, key: str) -> ctk.CTkBaseClass:
        """Instantiate the CTk frame/view registered for a given nav key."""
        builders = {
            "dashboard": lambda: DashboardView(self.content_container, on_navigate=self.navigate_to),
            "projects": lambda: ProjectsView(self.content_container),
            "tasks": lambda: TasksView(self.content_container),
            "engineering": lambda: EngineeringView(self.content_container),
            "finance": lambda: FinanceView(self.content_container),
            "vehicles": lambda: VehiclesView(self.content_container),
            "property": lambda: PropertyView(self.content_container),
            "notes": lambda: NotesView(self.content_container),
            "inbox": lambda: InboxView(self.content_container),
            "knowledge_base": lambda: KnowledgeBaseView(self.content_container),
            "calendar": lambda: CalendarView(self.content_container),
            "settings": lambda: SettingsView(self.content_container),
            "document_vault": lambda: DocumentVaultView(self.content_container),
            "reports": lambda: ReportsView(self.content_container),
            "ai_assistant": lambda: AIAssistantView(self.content_container),
        }
        builder = builders.get(key)
        if builder is not None:
            return builder()

        from app.views.coming_soon_view import ComingSoonView

        return ComingSoonView(self.content_container, module_key=key)
