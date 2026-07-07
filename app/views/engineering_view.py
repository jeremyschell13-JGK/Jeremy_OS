"""Engineering module — a focused workspace for EIS engineering work.

Rather than duplicating storage, this view is a curated lens over three
existing tables: Projects (category='Engineering'), Tasks
(domain='Engineering'), and Knowledge Base articles (category='Engineering').
"""

from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from app.config import PRIORITY_COLORS, STATUS_COLORS, Theme
from app.services.knowledge_service import KnowledgeService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader, StatCard
from app.views.components.dialogs import FormDialog

ENGINEERING_DOMAIN = "Engineering"
ENGINEERING_CATEGORY = "Engineering"


class EngineeringView(ctk.CTkScrollableFrame):
    """Engineering-specific rollup: active projects, open tasks, technical notes."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.task_service = TaskService()
        self.project_service = ProjectService()
        self.knowledge_service = KnowledgeService()
        self.grid_columnconfigure((0, 1, 2), weight=1, uniform="eng")
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the whole Engineering screen from current data."""
        for child in self.winfo_children():
            child.destroy()

        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, columnspan=3, sticky="ew", padx=4, pady=(4, 16))
        header_row.grid_columnconfigure(0, weight=1)
        SectionHeader(header_row, "Engineering", "+ New Engineering Task", self._open_create_task_dialog).grid(
            row=0, column=0, sticky="ew"
        )

        eng_tasks = self.task_service.get_by_domain(ENGINEERING_DOMAIN)
        eng_projects = self.project_service.get_all_projects()
        eng_projects = [p for p in eng_projects if p.category == ENGINEERING_CATEGORY and not p.is_archived]
        eng_articles = self.knowledge_service.get_by_category(ENGINEERING_CATEGORY)

        open_tasks = [t for t in eng_tasks if t.status != "Completed"]
        overdue = [t for t in open_tasks if t.is_overdue]

        StatCard(self, "Open Engineering Tasks", str(len(open_tasks)), "", Theme.ACCENT).grid(
            row=1, column=0, sticky="nsew", padx=6, pady=6
        )
        StatCard(
            self, "Overdue", str(len(overdue)), "Needs attention" if overdue else "On track",
            Theme.DANGER if overdue else Theme.SUCCESS,
        ).grid(row=1, column=1, sticky="nsew", padx=6, pady=6)
        StatCard(self, "Active Projects", str(len(eng_projects)), "", Theme.WARNING).grid(
            row=1, column=2, sticky="nsew", padx=6, pady=6
        )

        self._build_tasks_panel(open_tasks)
        self._build_projects_panel(eng_projects)
        self._build_notes_panel(eng_articles)

    def _build_tasks_panel(self, tasks) -> None:
        panel = Card(self)
        panel.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(10, 16))
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "Open Tasks").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        if not tasks:
            ctk.CTkLabel(
                panel, text="No open engineering tasks. Nice work staying ahead.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 12),
            ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))
            return

        tasks_sorted = sorted(tasks, key=lambda t: (t.due_date is None, t.due_date or datetime.max.date()))
        for i, task in enumerate(tasks_sorted, start=1):
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", padx=18, pady=4)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row, text=task.title, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_PRIMARY,
                anchor="w",
            ).grid(row=0, column=0, sticky="w")

            due_text = task.due_date.strftime("%b %d, %Y") if task.due_date else "No date"
            ctk.CTkLabel(
                row, text=due_text, font=(Theme.FONT_FAMILY, 11),
                text_color=Theme.DANGER if task.is_overdue else Theme.TEXT_MUTED,
            ).grid(row=0, column=1, sticky="e", padx=(8, 8))

            Badge(row, task.priority, PRIORITY_COLORS.get(task.priority, Theme.ACCENT)).grid(
                row=0, column=2, sticky="e"
            )

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(tasks_sorted) + 1, column=0)

    def _build_projects_panel(self, projects) -> None:
        panel = Card(self)
        panel.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(0, 16))
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "Engineering Projects").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        if not projects:
            ctk.CTkLabel(
                panel, text="No engineering projects yet. Create one from the Projects module with "
                "category 'Engineering'.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 12), wraplength=760, justify="left",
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
            ctk.CTkLabel(
                row, text=f"{project.progress_percent}%", font=(Theme.FONT_FAMILY, 11), text_color=Theme.TEXT_MUTED,
            ).grid(row=0, column=2, sticky="e")

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(projects) + 1, column=0)

    def _build_notes_panel(self, articles) -> None:
        panel = Card(self)
        panel.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(0, 16))
        panel.grid_columnconfigure(0, weight=1)

        SectionHeader(panel, "Technical Notes").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        if not articles:
            ctk.CTkLabel(
                panel, text="No engineering knowledge base articles yet. Add one from the Knowledge Base "
                "module with category 'Engineering'.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 12), wraplength=760, justify="left",
            ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))
            return

        for i, article in enumerate(articles[:8], start=1):
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", padx=18, pady=4)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row, text=article.title, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=Theme.TEXT_PRIMARY,
                anchor="w",
            ).grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                row, text=article.updated_at.strftime("%b %d, %Y"), font=(Theme.FONT_FAMILY, 11),
                text_color=Theme.TEXT_MUTED,
            ).grid(row=0, column=1, sticky="e")

        ctk.CTkLabel(panel, text="", height=6).grid(row=len(articles[:8]) + 1, column=0)

    def _open_create_task_dialog(self) -> None:
        dialog = FormDialog(self, title="New Engineering Task", height=460)
        title_entry = dialog.labeled_entry(0, "Title", placeholder="e.g. Rework tooling fixture")
        desc_box = dialog.labeled_textbox(1, "Description")
        priority_menu = dialog.labeled_optionmenu(
            2, "Priority", ["Low", "Medium", "High", "Critical"], initial="Medium"
        )
        due_entry = dialog.labeled_entry(3, "Due Date (YYYY-MM-DD, optional)")

        def _save() -> None:
            due_date = None
            raw_date = due_entry.get().strip()
            if raw_date:
                try:
                    due_date = datetime.strptime(raw_date, "%Y-%m-%d").date()
                except ValueError:
                    due_date = None
            try:
                self.task_service.create_task(
                    title=title_entry.get(), description=desc_box.get("1.0", "end").strip(),
                    domain=ENGINEERING_DOMAIN, priority=priority_menu.get(), due_date=due_date,
                )
            except ValueError:
                title_entry.configure(border_color=Theme.DANGER)
                return
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Create Task")
