"""Dashboard module — the application's home/overview screen."""

from __future__ import annotations

import customtkinter as ctk

from app.config import PRIORITY_COLORS, Theme
from app.services.activity_log_service import ActivityLogService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader, StatCard


class DashboardView(ctk.CTkScrollableFrame):
    """Landing screen showing KPIs, due tasks, active projects, and activity."""

    def __init__(self, master, on_navigate=None, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.task_service = TaskService()
        self.project_service = ProjectService()
        self.activity_service = ActivityLogService()
        self.on_navigate = on_navigate

        self.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="stat")
        self._build_header()
        self._build_stat_row()
        self._build_body()

    def refresh(self) -> None:
        """Rebuild the entire dashboard from current data."""
        for child in self.winfo_children():
            child.destroy()
        self._build_header()
        self._build_stat_row()
        self._build_body()

    def _build_header(self) -> None:
        header = ctk.CTkLabel(
            self,
            text="Dashboard",
            font=(Theme.FONT_FAMILY, 26, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            anchor="w",
        )
        header.grid(row=0, column=0, columnspan=4, sticky="w", padx=4, pady=(4, 16))

    def _build_stat_row(self) -> None:
        open_tasks = self.task_service.get_open_tasks()
        due_today = self.task_service.get_due_today()
        overdue = self.task_service.get_overdue()
        active_projects = self.project_service.get_active_projects()

        StatCard(
            self, "Open Tasks", str(len(open_tasks)), "Across all domains", Theme.ACCENT,
            on_click=self._go_to_tasks,
        ).grid(row=1, column=0, sticky="nsew", padx=6, pady=6)
        StatCard(
            self, "Due Today", str(len(due_today)), "Needs attention", Theme.INFO,
            on_click=self._go_to_tasks,
        ).grid(row=1, column=1, sticky="nsew", padx=6, pady=6)
        StatCard(
            self,
            "Overdue",
            str(len(overdue)),
            "Past due date" if overdue else "You're on track",
            Theme.DANGER if overdue else Theme.SUCCESS,
            on_click=self._go_to_tasks,
        ).grid(row=1, column=2, sticky="nsew", padx=6, pady=6)
        StatCard(
            self, "Active Projects", str(len(active_projects)), "In progress", Theme.WARNING,
            on_click=self._go_to_projects,
        ).grid(row=1, column=3, sticky="nsew", padx=6, pady=6)

    def _go_to_tasks(self) -> None:
        if self.on_navigate is not None:
            self.on_navigate("tasks")

    def _go_to_projects(self) -> None:
        if self.on_navigate is not None:
            self.on_navigate("projects")

    def _build_body(self) -> None:
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=2, column=0, columnspan=4, sticky="nsew", padx=0, pady=(10, 0))
        body.grid_columnconfigure(0, weight=3, uniform="body")
        body.grid_columnconfigure(1, weight=2, uniform="body")

        self._build_due_soon_panel(body)
        self._build_activity_panel(body)

    def _build_due_soon_panel(self, parent: ctk.CTkFrame) -> None:
        panel = Card(parent)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=0)
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "Due This Week").grid(
            row=0, column=0, sticky="ew", padx=18, pady=(16, 8)
        )

        tasks = self.task_service.get_due_this_week()
        if not tasks:
            empty = ctk.CTkLabel(
                panel,
                text="Nothing due this week. Nice work staying ahead.",
                text_color=Theme.TEXT_MUTED,
                font=(Theme.FONT_FAMILY, 12),
            )
            empty.grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))
            return

        for i, task in enumerate(tasks[:8], start=1):
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", padx=18, pady=4)
            row.grid_columnconfigure(0, weight=1)

            title = ctk.CTkLabel(
                row,
                text=task.title,
                font=(Theme.FONT_FAMILY, 13),
                text_color=Theme.TEXT_PRIMARY,
                anchor="w",
            )
            title.grid(row=0, column=0, sticky="w")

            due_text = task.due_date.strftime("%b %d") if task.due_date else "No date"
            due_label = ctk.CTkLabel(
                row,
                text=due_text,
                font=(Theme.FONT_FAMILY, 11),
                text_color=Theme.TEXT_MUTED,
            )
            due_label.grid(row=0, column=1, sticky="e", padx=(8, 8))

            Badge(row, task.priority, PRIORITY_COLORS.get(task.priority, Theme.ACCENT)).grid(
                row=0, column=2, sticky="e"
            )

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(tasks[:8]) + 1, column=0)

    def _build_activity_panel(self, parent: ctk.CTkFrame) -> None:
        panel = Card(parent)
        panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=0)
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "Recent Activity").grid(
            row=0, column=0, sticky="ew", padx=18, pady=(16, 8)
        )

        entries = self.activity_service.recent(limit=10)
        if not entries:
            empty = ctk.CTkLabel(
                panel,
                text="No activity recorded yet.",
                text_color=Theme.TEXT_MUTED,
                font=(Theme.FONT_FAMILY, 12),
            )
            empty.grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))
            return

        for i, entry in enumerate(entries, start=1):
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", padx=18, pady=5)
            row.grid_columnconfigure(0, weight=1)

            summary = ctk.CTkLabel(
                row,
                text=entry.summary,
                font=(Theme.FONT_FAMILY, 12),
                text_color=Theme.TEXT_PRIMARY,
                anchor="w",
                wraplength=260,
                justify="left",
            )
            summary.grid(row=0, column=0, sticky="w")

            timestamp = ctk.CTkLabel(
                row,
                text=entry.created_at.strftime("%b %d, %H:%M"),
                font=(Theme.FONT_FAMILY, 10),
                text_color=Theme.TEXT_MUTED,
                anchor="w",
            )
            timestamp.grid(row=1, column=0, sticky="w")

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(entries) + 1, column=0)
