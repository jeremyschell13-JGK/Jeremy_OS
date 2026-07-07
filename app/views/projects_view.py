"""Projects module — grid of project cards with full CRUD and drill-down."""

from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from app.config import STATUS_COLORS, Theme
from app.models.project import PROJECT_CATEGORIES, PROJECT_STATUSES, Project
from app.services.project_service import ProjectService
from app.services.task_service import TaskService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader
from app.views.components.dialogs import ConfirmDialog, FormDialog


class ProjectsView(ctk.CTkFrame):
    """Grid view of all active projects with progress and quick actions."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.project_service = ProjectService()
        self.task_service = TaskService()

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_grid_container()
        self.refresh()

    def _build_header(self) -> None:
        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_row.grid_columnconfigure(0, weight=1)
        SectionHeader(header_row, "Projects", "+ New Project", self._open_create_dialog).grid(
            row=0, column=0, sticky="ew"
        )

    def _build_grid_container(self) -> None:
        self.grid_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.grid_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        for col in range(3):
            self.grid_container.grid_columnconfigure(col, weight=1, uniform="proj")

    def refresh(self) -> None:
        """Reload the project grid."""
        for child in self.grid_container.winfo_children():
            child.destroy()

        projects = self.project_service.get_all_projects()
        projects = [p for p in projects if not p.is_archived]
        projects.sort(key=lambda p: (p.status == "Completed", p.due_date is None, p.due_date or datetime.max.date()))

        if not projects:
            empty = ctk.CTkLabel(
                self.grid_container,
                text="No projects yet. Create one to start organizing your work.",
                text_color=Theme.TEXT_MUTED,
                font=(Theme.FONT_FAMILY, 13),
            )
            empty.grid(row=0, column=0, columnspan=3, sticky="w", pady=20)
            return

        for i, project in enumerate(projects):
            row, col = divmod(i, 3)
            self._build_project_card(project, row, col)

    def _build_project_card(self, project: Project, row: int, col: int) -> None:
        card = Card(self.grid_container)
        card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
        card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 4))
        top_row.grid_columnconfigure(0, weight=1)

        name_label = ctk.CTkLabel(
            top_row,
            text=project.name,
            font=(Theme.FONT_FAMILY, 15, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            anchor="w",
            wraplength=220,
            justify="left",
        )
        name_label.grid(row=0, column=0, sticky="w")

        Badge(top_row, project.status, STATUS_COLORS.get(project.status, Theme.TEXT_MUTED)).grid(
            row=0, column=1, sticky="e"
        )

        category_label = ctk.CTkLabel(
            card,
            text=f"{project.category} · {project.priority} priority",
            font=(Theme.FONT_FAMILY, 11),
            text_color=Theme.TEXT_MUTED,
            anchor="w",
        )
        category_label.grid(row=1, column=0, sticky="w", padx=16)

        task_count = len(self.task_service.get_by_project(project.id))
        if project.description:
            desc_label = ctk.CTkLabel(
                card,
                text=project.description,
                font=(Theme.FONT_FAMILY, 12),
                text_color=Theme.TEXT_SECONDARY,
                anchor="w",
                wraplength=240,
                justify="left",
            )
            desc_label.grid(row=2, column=0, sticky="w", padx=16, pady=(8, 4))

        progress = ctk.CTkProgressBar(card, progress_color=Theme.ACCENT, fg_color=Theme.BG_INPUT)
        progress.set(project.progress_percent / 100)
        progress.grid(row=3, column=0, sticky="ew", padx=16, pady=(10, 4))

        due_text = project.due_date.strftime("Due %b %d, %Y") if project.due_date else "No due date"
        info_label = ctk.CTkLabel(
            card,
            text=f"{project.progress_percent}%  ·  {task_count} task(s)  ·  {due_text}",
            font=(Theme.FONT_FAMILY, 10),
            text_color=Theme.TEXT_MUTED,
            anchor="w",
        )
        info_label.grid(row=4, column=0, sticky="w", padx=16, pady=(0, 10))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=5, column=0, sticky="ew", padx=16, pady=(0, 16))
        button_row.grid_columnconfigure((0, 1), weight=1)

        edit_btn = ctk.CTkButton(
            button_row,
            text="Edit",
            height=30,
            fg_color=Theme.BG_INPUT,
            hover_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY,
            command=lambda p=project: self._open_edit_dialog(p),
        )
        edit_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        delete_btn = ctk.CTkButton(
            button_row,
            text="Delete",
            height=30,
            fg_color=Theme.DANGER,
            hover_color="#c93f43",
            command=lambda p=project: self._confirm_delete(p),
        )
        delete_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))

    def _confirm_delete(self, project: Project) -> None:
        ConfirmDialog(
            self,
            title="Delete Project",
            message=f"Delete '{project.name}' and all its tasks? This cannot be undone.",
            on_confirm=lambda: self._delete_project(project.id),
        )

    def _delete_project(self, project_id: int) -> None:
        self.project_service.delete_project(project_id)
        self.refresh()

    def _open_create_dialog(self) -> None:
        dialog = FormDialog(self, title="New Project", height=520)
        name_entry = dialog.labeled_entry(0, "Project Name", placeholder="e.g. Garage Workshop Rewire")
        desc_box = dialog.labeled_textbox(1, "Description")
        category_menu = dialog.labeled_optionmenu(2, "Category", list(PROJECT_CATEGORIES), initial="General")
        priority_menu = dialog.labeled_optionmenu(3, "Priority", ["Low", "Medium", "High", "Critical"], initial="Medium")
        due_entry = dialog.labeled_entry(4, "Due Date (YYYY-MM-DD, optional)", placeholder="2026-09-01")

        def _save() -> None:
            due_date = self._parse_date(due_entry.get().strip())
            try:
                self.project_service.create_project(
                    name=name_entry.get(),
                    description=desc_box.get("1.0", "end").strip(),
                    category=category_menu.get(),
                    priority=priority_menu.get(),
                    due_date=due_date,
                )
            except ValueError:
                name_entry.configure(border_color=Theme.DANGER)
                return
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Create Project")

    def _open_edit_dialog(self, project: Project) -> None:
        dialog = FormDialog(self, title="Edit Project", height=620)
        name_entry = dialog.labeled_entry(0, "Project Name", initial=project.name)
        desc_box = dialog.labeled_textbox(1, "Description", initial=project.description or "")
        category_menu = dialog.labeled_optionmenu(2, "Category", list(PROJECT_CATEGORIES), initial=project.category)
        priority_menu = dialog.labeled_optionmenu(
            3, "Priority", ["Low", "Medium", "High", "Critical"], initial=project.priority
        )
        status_menu = dialog.labeled_optionmenu(4, "Status", list(PROJECT_STATUSES), initial=project.status)
        due_entry = dialog.labeled_entry(
            5, "Due Date (YYYY-MM-DD, optional)", initial=project.due_date.isoformat() if project.due_date else ""
        )
        progress_entry = dialog.labeled_entry(6, "Progress % (0-100)", initial=str(project.progress_percent))

        def _save() -> None:
            project.name = name_entry.get().strip() or project.name
            project.description = desc_box.get("1.0", "end").strip() or None
            project.category = category_menu.get()
            project.priority = priority_menu.get()
            project.status = status_menu.get()
            project.due_date = self._parse_date(due_entry.get().strip())
            try:
                project.progress_percent = max(0, min(100, int(progress_entry.get().strip() or 0)))
            except ValueError:
                project.progress_percent = project.progress_percent
            self.project_service.update_project(project)
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Save Changes")

    @staticmethod
    def _parse_date(raw: str):
        if not raw:
            return None
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            return None
