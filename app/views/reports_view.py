"""Reports module — a rollup view across Finance, Tasks, and Projects."""

from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from app.config import PRIORITY_COLORS, STATUS_COLORS, Theme
from app.services.finance_service import FinanceService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader, StatCard


class ReportsView(ctk.CTkScrollableFrame):
    """Cross-module summary: financial health, task velocity, project status."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.task_service = TaskService()
        self.project_service = ProjectService()
        self.finance_service = FinanceService()
        self.grid_columnconfigure((0, 1, 2), weight=1, uniform="rep")
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the whole Reports screen from current data."""
        for child in self.winfo_children():
            child.destroy()

        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, columnspan=3, sticky="ew", padx=4, pady=(4, 16))
        SectionHeader(header_row, "Reports").grid(row=0, column=0, sticky="ew")

        self._build_overview_row()
        self._build_task_breakdown()
        self._build_project_breakdown()
        self._build_finance_summary()

    def _build_overview_row(self) -> None:
        all_tasks = self.task_service.get_all_tasks()
        completed = [t for t in all_tasks if t.status == "Completed"]
        completion_rate = (len(completed) / len(all_tasks) * 100) if all_tasks else 0.0

        all_projects = self.project_service.get_all_projects()
        active_projects = [p for p in all_projects if p.status != "Completed" and not p.is_archived]

        net_worth = self.finance_service.get_net_worth()

        StatCard(
            self, "Task Completion Rate", f"{completion_rate:.0f}%",
            f"{len(completed)} of {len(all_tasks)} tasks", Theme.SUCCESS,
        ).grid(row=1, column=0, sticky="nsew", padx=6, pady=6)
        StatCard(
            self, "Active Projects", str(len(active_projects)), f"{len(all_projects)} total", Theme.WARNING,
        ).grid(row=1, column=1, sticky="nsew", padx=6, pady=6)
        StatCard(
            self, "Net Worth", f"${net_worth:,.2f}", "Across all accounts", Theme.ACCENT,
        ).grid(row=1, column=2, sticky="nsew", padx=6, pady=6)

    def _build_task_breakdown(self) -> None:
        panel = Card(self)
        panel.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(10, 16))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)

        SectionHeader(panel, "Tasks by Domain").grid(row=0, column=0, columnspan=2, sticky="ew", padx=18, pady=(16, 8))

        all_tasks = self.task_service.get_all_tasks()
        by_domain: dict[str, list] = {}
        for task in all_tasks:
            by_domain.setdefault(task.domain, []).append(task)

        if not by_domain:
            ctk.CTkLabel(
                panel, text="No tasks yet.", text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 12),
            ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))
            return

        for i, (domain, tasks) in enumerate(sorted(by_domain.items(), key=lambda kv: -len(kv[1])), start=1):
            completed = len([t for t in tasks if t.status == "Completed"])
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.grid(row=i, column=0, columnspan=2, sticky="ew", padx=18, pady=4)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row, text=domain, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_PRIMARY,
                width=140, anchor="w",
            ).grid(row=0, column=0, sticky="w")

            progress = ctk.CTkProgressBar(row, progress_color=Theme.ACCENT, fg_color=Theme.BG_INPUT)
            progress.set(completed / len(tasks) if tasks else 0)
            progress.grid(row=0, column=1, sticky="ew", padx=10)

            ctk.CTkLabel(
                row, text=f"{completed}/{len(tasks)}", font=(Theme.FONT_FAMILY, 11), text_color=Theme.TEXT_MUTED,
                width=60,
            ).grid(row=0, column=2, sticky="e")

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(by_domain) + 1, column=0)

    def _build_project_breakdown(self) -> None:
        panel = Card(self)
        panel.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(0, 16))
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "Project Status").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        projects = [p for p in self.project_service.get_all_projects() if not p.is_archived]
        if not projects:
            ctk.CTkLabel(
                panel, text="No projects yet.", text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 12),
            ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))
            return

        for i, project in enumerate(projects, start=1):
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", padx=18, pady=4)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row, text=project.name, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_PRIMARY,
                anchor="w",
            ).grid(row=0, column=0, sticky="w")

            Badge(row, project.status, STATUS_COLORS.get(project.status, Theme.TEXT_MUTED)).grid(
                row=0, column=1, sticky="e", padx=(8, 8)
            )
            Badge(row, project.priority, PRIORITY_COLORS.get(project.priority, Theme.ACCENT)).grid(
                row=0, column=2, sticky="e", padx=(0, 8)
            )
            ctk.CTkLabel(
                row, text=f"{project.progress_percent}%", font=(Theme.FONT_FAMILY, 11), text_color=Theme.TEXT_MUTED,
                width=40,
            ).grid(row=0, column=3, sticky="e")

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(projects) + 1, column=0)

    def _build_finance_summary(self) -> None:
        panel = Card(self)
        panel.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(0, 16))
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "Finance — Last 3 Months").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        now = datetime.now()
        months = []
        year, month = now.year, now.month
        for _ in range(3):
            months.append((year, month))
            month -= 1
            if month == 0:
                month = 12
                year -= 1
        months.reverse()

        for i, (yr, mo) in enumerate(months, start=1):
            summary = self.finance_service.get_month_summary(yr, mo)
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", padx=18, pady=4)
            row.grid_columnconfigure(0, weight=1)

            label = datetime(yr, mo, 1).strftime("%B %Y")
            ctk.CTkLabel(
                row, text=label, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_PRIMARY,
                width=140, anchor="w",
            ).grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                row, text=f"Income: ${summary['income']:,.2f}", font=(Theme.FONT_FAMILY, 11),
                text_color=Theme.SUCCESS,
            ).grid(row=0, column=1, sticky="e", padx=(0, 16))
            ctk.CTkLabel(
                row, text=f"Expenses: ${summary['expenses']:,.2f}", font=(Theme.FONT_FAMILY, 11),
                text_color=Theme.DANGER,
            ).grid(row=0, column=2, sticky="e", padx=(0, 16))
            net_color = Theme.SUCCESS if summary["net"] >= 0 else Theme.DANGER
            ctk.CTkLabel(
                row, text=f"Net: ${summary['net']:,.2f}", font=(Theme.FONT_FAMILY, 11, "bold"), text_color=net_color,
            ).grid(row=0, column=3, sticky="e")

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(months) + 1, column=0)
