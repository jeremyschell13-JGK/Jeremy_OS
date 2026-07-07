"""Tasks module — full CRUD task list with filtering by domain/status."""

from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from app.config import PRIORITY_COLORS, STATUS_COLORS, Theme
from app.models.task import TASK_DOMAINS, TASK_PRIORITIES, Task
from app.services.task_service import TaskService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader
from app.views.components.dialogs import ConfirmDialog, FormDialog

FILTER_ALL = "All Domains"


class TasksView(ctk.CTkFrame):
    """Primary task management screen: list, create, edit, complete, delete."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.task_service = TaskService()
        self.current_filter = FILTER_ALL

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_filter_bar()
        self._build_list_container()
        self.refresh()

    def _build_header(self) -> None:
        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_row.grid_columnconfigure(0, weight=1)

        SectionHeader(header_row, "Tasks", "+ New Task", self._open_create_dialog).grid(
            row=0, column=0, sticky="ew"
        )

    def _build_filter_bar(self) -> None:
        filter_bar = ctk.CTkFrame(self, fg_color="transparent")
        filter_bar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        values = [FILTER_ALL, *TASK_DOMAINS]
        self.filter_var = ctk.StringVar(value=FILTER_ALL)
        filter_menu = ctk.CTkOptionMenu(
            filter_bar,
            values=values,
            variable=self.filter_var,
            command=self._on_filter_change,
            fg_color=Theme.BG_INPUT,
            button_color=Theme.ACCENT,
            button_hover_color=Theme.ACCENT_HOVER,
            text_color=Theme.TEXT_PRIMARY,
            width=180,
        )
        filter_menu.pack(side="left")

        self.search_entry = ctk.CTkEntry(
            filter_bar,
            placeholder_text="Search tasks...",
            fg_color=Theme.BG_INPUT,
            border_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY,
            width=240,
        )
        self.search_entry.pack(side="left", padx=(10, 0))
        self.search_entry.bind("<Return>", lambda _e: self.refresh())

    def _build_list_container(self) -> None:
        self.list_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list_container.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.list_container.grid_columnconfigure(0, weight=1)

    def _on_filter_change(self, value: str) -> None:
        self.current_filter = value
        self.refresh()

    def refresh(self) -> None:
        """Reload the task list according to the current filter/search."""
        for child in self.list_container.winfo_children():
            child.destroy()

        query = self.search_entry.get().strip() if hasattr(self, "search_entry") else ""
        if query:
            tasks = self.task_service.search(query)
        elif self.current_filter == FILTER_ALL:
            tasks = self.task_service.get_open_tasks()
        else:
            tasks = [t for t in self.task_service.get_by_domain(self.current_filter) if t.status != "Completed"]

        tasks.sort(key=lambda t: (t.due_date is None, t.due_date or datetime.max.date()))

        if not tasks:
            empty = ctk.CTkLabel(
                self.list_container,
                text="No tasks match this view. Create one to get started.",
                text_color=Theme.TEXT_MUTED,
                font=(Theme.FONT_FAMILY, 13),
            )
            empty.grid(row=0, column=0, sticky="w", pady=20)
            return

        for i, task in enumerate(tasks):
            self._build_task_row(task, i)

    def _build_task_row(self, task: Task, row: int) -> None:
        card = Card(self.list_container, corner_radius=Theme.CORNER_RADIUS_SM)
        card.grid(row=row, column=0, sticky="ew", pady=5)
        card.grid_columnconfigure(1, weight=1)

        checkbox_var = ctk.BooleanVar(value=(task.status == "Completed"))
        checkbox = ctk.CTkCheckBox(
            card,
            text="",
            variable=checkbox_var,
            width=24,
            fg_color=Theme.ACCENT,
            command=lambda t=task: self._toggle_complete(t),
        )
        checkbox.grid(row=0, column=0, rowspan=2, padx=(16, 8), pady=14)

        title = ctk.CTkLabel(
            card,
            text=task.title,
            font=(Theme.FONT_FAMILY, 14, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            anchor="w",
        )
        title.grid(row=0, column=1, sticky="w", pady=(12, 0))

        meta_bits = [task.domain]
        if task.due_date:
            meta_bits.append(f"Due {task.due_date.strftime('%b %d, %Y')}")
        if task.is_overdue:
            meta_bits.append("OVERDUE")
        meta_label = ctk.CTkLabel(
            card,
            text="  •  ".join(meta_bits),
            font=(Theme.FONT_FAMILY, 11),
            text_color=Theme.DANGER if task.is_overdue else Theme.TEXT_MUTED,
            anchor="w",
        )
        meta_label.grid(row=1, column=1, sticky="w", pady=(0, 12))

        badge_frame = ctk.CTkFrame(card, fg_color="transparent")
        badge_frame.grid(row=0, column=2, rowspan=2, padx=12, pady=10, sticky="e")

        Badge(badge_frame, task.priority, PRIORITY_COLORS.get(task.priority, Theme.ACCENT)).pack(
            side="left", padx=4
        )
        Badge(badge_frame, task.status, STATUS_COLORS.get(task.status, Theme.TEXT_MUTED)).pack(
            side="left", padx=4
        )

        edit_btn = ctk.CTkButton(
            card,
            text="Edit",
            width=56,
            height=28,
            fg_color=Theme.BG_INPUT,
            hover_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY,
            font=(Theme.FONT_FAMILY, 11),
            command=lambda t=task: self._open_edit_dialog(t),
        )
        edit_btn.grid(row=0, column=3, rowspan=2, padx=(0, 6), pady=10)

        delete_btn = ctk.CTkButton(
            card,
            text="Delete",
            width=64,
            height=28,
            fg_color=Theme.DANGER,
            hover_color="#c93f43",
            font=(Theme.FONT_FAMILY, 11),
            command=lambda t=task: self._confirm_delete(t),
        )
        delete_btn.grid(row=0, column=4, rowspan=2, padx=(0, 16), pady=10)

    def _toggle_complete(self, task: Task) -> None:
        self.task_service.toggle_complete(task.id)
        self.refresh()

    def _confirm_delete(self, task: Task) -> None:
        ConfirmDialog(
            self,
            title="Delete Task",
            message=f"Delete '{task.title}'? This cannot be undone.",
            on_confirm=lambda: self._delete_task(task.id),
        )

    def _delete_task(self, task_id: int) -> None:
        self.task_service.delete_task(task_id)
        self.refresh()

    def _open_create_dialog(self) -> None:
        dialog = FormDialog(self, title="New Task", height=560)
        title_entry = dialog.labeled_entry(0, "Title", placeholder="What needs to get done?")
        desc_box = dialog.labeled_textbox(1, "Description")
        domain_menu = dialog.labeled_optionmenu(2, "Domain", list(TASK_DOMAINS), initial="General")
        priority_menu = dialog.labeled_optionmenu(3, "Priority", list(TASK_PRIORITIES), initial="Medium")
        due_entry = dialog.labeled_entry(4, "Due Date (YYYY-MM-DD, optional)", placeholder="2026-08-01")

        def _save() -> None:
            due_date = self._parse_date(due_entry.get().strip())
            try:
                self.task_service.create_task(
                    title=title_entry.get(),
                    description=desc_box.get("1.0", "end").strip(),
                    domain=domain_menu.get(),
                    priority=priority_menu.get(),
                    due_date=due_date,
                )
            except ValueError:
                title_entry.configure(border_color=Theme.DANGER)
                return
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Create Task")

    def _open_edit_dialog(self, task: Task) -> None:
        dialog = FormDialog(self, title="Edit Task", height=620)
        title_entry = dialog.labeled_entry(0, "Title", initial=task.title)
        desc_box = dialog.labeled_textbox(1, "Description", initial=task.description or "")
        domain_menu = dialog.labeled_optionmenu(2, "Domain", list(TASK_DOMAINS), initial=task.domain)
        priority_menu = dialog.labeled_optionmenu(3, "Priority", list(TASK_PRIORITIES), initial=task.priority)
        due_entry = dialog.labeled_entry(
            4, "Due Date (YYYY-MM-DD, optional)", initial=task.due_date.isoformat() if task.due_date else ""
        )
        status_menu = dialog.labeled_optionmenu(
            5, "Status", ["Not Started", "In Progress", "Blocked", "Completed"], initial=task.status
        )

        def _save() -> None:
            task.title = title_entry.get().strip() or task.title
            task.description = desc_box.get("1.0", "end").strip() or None
            task.domain = domain_menu.get()
            task.priority = priority_menu.get()
            task.due_date = self._parse_date(due_entry.get().strip())
            task.status = status_menu.get()
            self.task_service.update_task(task)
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
