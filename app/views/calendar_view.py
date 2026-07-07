"""Calendar module — a real month-view grid backed by SQLite."""

from __future__ import annotations

from datetime import datetime

import customtkinter as ctk

from app.config import Theme
from app.models.calendar_event import EVENT_TYPES
from app.services.calendar_service import CalendarService
from app.views.components.cards import Card, SectionHeader
from app.views.components.dialogs import ConfirmDialog, FormDialog

EVENT_TYPE_COLORS = {
    "General": Theme.ACCENT,
    "Work": Theme.INFO,
    "Personal": Theme.SUCCESS,
    "Vehicle": Theme.WARNING,
    "Property": "#9b6bd6",
    "Finance": Theme.DANGER,
    "Deadline": "#ff3860",
}

WEEKDAY_LABELS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


class CalendarView(ctk.CTkFrame):
    """Month-grid calendar with click-to-add and an upcoming events list."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.service = CalendarService()

        now = datetime.now()
        self.current_year = now.year
        self.current_month = now.month

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=0, minsize=280)

        self._build_header()
        self._build_month_nav()
        self.grid_body = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_body.grid(row=2, column=0, sticky="nsew", padx=(20, 10), pady=(0, 20))

        self.sidebar_panel = Card(self)
        self.sidebar_panel.grid(row=1, column=1, rowspan=2, sticky="nsew", padx=(10, 20), pady=(0, 20))
        self.sidebar_panel.grid_columnconfigure(0, weight=1)

        self.refresh()

    def _build_header(self) -> None:
        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(20, 10))
        header_row.grid_columnconfigure(0, weight=1)
        SectionHeader(header_row, "Calendar", "+ New Event", self._open_create_dialog).grid(
            row=0, column=0, sticky="ew"
        )

    def _build_month_nav(self) -> None:
        nav_row = ctk.CTkFrame(self, fg_color="transparent")
        nav_row.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        ctk.CTkButton(
            nav_row, text="\u2039", width=36, height=32, fg_color=Theme.BG_INPUT, hover_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY, command=self._prev_month,
        ).pack(side="left")

        self.month_label = ctk.CTkLabel(
            nav_row, text="", font=(Theme.FONT_FAMILY, 16, "bold"), text_color=Theme.TEXT_PRIMARY,
        )
        self.month_label.pack(side="left", padx=14)

        ctk.CTkButton(
            nav_row, text="\u203a", width=36, height=32, fg_color=Theme.BG_INPUT, hover_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY, command=self._next_month,
        ).pack(side="left")

        ctk.CTkButton(
            nav_row, text="Today", width=70, height=32, fg_color=Theme.ACCENT, hover_color=Theme.ACCENT_HOVER,
            command=self._go_to_today,
        ).pack(side="left", padx=(14, 0))

    def _prev_month(self) -> None:
        self.current_month -= 1
        if self.current_month == 0:
            self.current_month = 12
            self.current_year -= 1
        self.refresh()

    def _next_month(self) -> None:
        self.current_month += 1
        if self.current_month == 13:
            self.current_month = 1
            self.current_year += 1
        self.refresh()

    def _go_to_today(self) -> None:
        now = datetime.now()
        self.current_year, self.current_month = now.year, now.month
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the month grid and the upcoming-events sidebar."""
        self.month_label.configure(text=self.service.month_name(self.current_year, self.current_month))

        for child in self.grid_body.winfo_children():
            child.destroy()
        for child in self.sidebar_panel.winfo_children():
            child.destroy()

        self._build_grid()
        self._build_sidebar()

    def _build_grid(self) -> None:
        weeks = self.service.month_grid(self.current_year, self.current_month)
        events_by_day = self.service.get_events_for_month(self.current_year, self.current_month)
        today = datetime.now()
        is_current_month = today.year == self.current_year and today.month == self.current_month

        for col, label in enumerate(WEEKDAY_LABELS):
            self.grid_body.grid_columnconfigure(col, weight=1, uniform="cal")
            ctk.CTkLabel(
                self.grid_body, text=label, font=(Theme.FONT_FAMILY, 11, "bold"), text_color=Theme.TEXT_MUTED,
            ).grid(row=0, column=col, sticky="ew", pady=(0, 6))

        for row_index, week in enumerate(weeks, start=1):
            self.grid_body.grid_rowconfigure(row_index, weight=1, uniform="cal_row")
            for col_index, day in enumerate(week):
                cell = ctk.CTkFrame(
                    self.grid_body, fg_color=Theme.BG_CARD, corner_radius=Theme.CORNER_RADIUS_SM,
                    border_width=1, border_color=Theme.BORDER,
                )
                cell.grid(row=row_index, column=col_index, sticky="nsew", padx=3, pady=3)
                if day == 0:
                    continue

                is_today = is_current_month and day == today.day
                day_label = ctk.CTkLabel(
                    cell, text=str(day), font=(Theme.FONT_FAMILY, 12, "bold" if is_today else "normal"),
                    text_color=Theme.ACCENT if is_today else Theme.TEXT_PRIMARY,
                )
                day_label.pack(anchor="nw", padx=6, pady=4)

                for event in events_by_day.get(day, [])[:3]:
                    color = EVENT_TYPE_COLORS.get(event.event_type, Theme.ACCENT)
                    dot_row = ctk.CTkLabel(
                        cell, text=f"\u2022 {event.title}", font=(Theme.FONT_FAMILY, 10),
                        text_color=color, anchor="w", wraplength=110, justify="left",
                    )
                    dot_row.pack(anchor="w", padx=6, fill="x")
                    dot_row.bind("<Button-1>", lambda _e, ev=event: self._open_edit_dialog(ev))

                cell.bind("<Double-Button-1>", lambda _e, d=day: self._open_create_dialog(default_day=d))

    def _build_sidebar(self) -> None:
        SectionHeader(self.sidebar_panel, "Upcoming").grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))

        events = self.service.get_upcoming_events(limit=10)
        if not events:
            ctk.CTkLabel(
                self.sidebar_panel, text="No upcoming events.", text_color=Theme.TEXT_MUTED,
                font=(Theme.FONT_FAMILY, 12),
            ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 18))
            return

        for i, event in enumerate(events, start=1):
            row = ctk.CTkFrame(self.sidebar_panel, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", padx=18, pady=5)
            row.grid_columnconfigure(0, weight=1)

            color = EVENT_TYPE_COLORS.get(event.event_type, Theme.ACCENT)
            title_label = ctk.CTkLabel(
                row, text=event.title, font=(Theme.FONT_FAMILY, 12, "bold"), text_color=color,
                anchor="w", wraplength=180, justify="left", cursor="hand2",
            )
            title_label.grid(row=0, column=0, sticky="w")
            title_label.bind("<Button-1>", lambda _e, ev=event: self._open_edit_dialog(ev))

            when_text = event.start_at.strftime("%b %d, %Y") if event.all_day else event.start_at.strftime(
                "%b %d, %Y %I:%M %p"
            )
            ctk.CTkLabel(
                row, text=when_text, font=(Theme.FONT_FAMILY, 10), text_color=Theme.TEXT_MUTED, anchor="w",
            ).grid(row=1, column=0, sticky="w")

        ctk.CTkLabel(self.sidebar_panel, text="", height=6).grid(row=len(events) + 1, column=0)

    def _confirm_delete(self, event) -> None:
        ConfirmDialog(
            self, title="Delete Event", message=f"Delete '{event.title}'? This cannot be undone.",
            on_confirm=lambda: self._delete_event(event.id),
        )

    def _delete_event(self, event_id: int) -> None:
        self.service.delete_event(event_id)
        self.refresh()

    def _open_create_dialog(self, default_day: int | None = None) -> None:
        dialog = FormDialog(self, title="New Event", height=560)
        title_entry = dialog.labeled_entry(0, "Title", placeholder="e.g. Oil change appointment")
        type_menu = dialog.labeled_optionmenu(1, "Type", list(EVENT_TYPES), initial="General")

        day = default_day or datetime.now().day
        date_default = f"{self.current_year:04d}-{self.current_month:02d}-{day:02d}"
        date_entry = dialog.labeled_entry(2, "Date (YYYY-MM-DD)", initial=date_default)
        time_entry = dialog.labeled_entry(3, "Time (HH:MM, 24hr, optional)", placeholder="14:30")
        location_entry = dialog.labeled_entry(4, "Location (optional)")
        desc_box = dialog.labeled_textbox(5, "Description (optional)", height=80)

        def _save() -> None:
            try:
                date_part = datetime.strptime(date_entry.get().strip(), "%Y-%m-%d")
                time_str = time_entry.get().strip()
                if time_str:
                    time_part = datetime.strptime(time_str, "%H:%M")
                    start_at = date_part.replace(hour=time_part.hour, minute=time_part.minute)
                    all_day = False
                else:
                    start_at = date_part
                    all_day = True
            except ValueError:
                date_entry.configure(border_color=Theme.DANGER)
                return

            self.service.create_event(
                title=title_entry.get(), start_at=start_at, event_type=type_menu.get(),
                description=desc_box.get("1.0", "end").strip(), location=location_entry.get(), all_day=all_day,
            )
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Create Event")

    def _open_edit_dialog(self, event) -> None:
        dialog = FormDialog(self, title="Edit Event", height=620)
        title_entry = dialog.labeled_entry(0, "Title", initial=event.title)
        type_menu = dialog.labeled_optionmenu(1, "Type", list(EVENT_TYPES), initial=event.event_type)
        date_entry = dialog.labeled_entry(2, "Date (YYYY-MM-DD)", initial=event.start_at.strftime("%Y-%m-%d"))
        time_entry = dialog.labeled_entry(
            3, "Time (HH:MM, 24hr, blank = all day)",
            initial="" if event.all_day else event.start_at.strftime("%H:%M"),
        )
        location_entry = dialog.labeled_entry(4, "Location", initial=event.location or "")
        desc_box = dialog.labeled_textbox(5, "Description", initial=event.description or "", height=80)

        def _save() -> None:
            try:
                date_part = datetime.strptime(date_entry.get().strip(), "%Y-%m-%d")
                time_str = time_entry.get().strip()
                if time_str:
                    time_part = datetime.strptime(time_str, "%H:%M")
                    event.start_at = date_part.replace(hour=time_part.hour, minute=time_part.minute)
                    event.all_day = False
                else:
                    event.start_at = date_part
                    event.all_day = True
            except ValueError:
                date_entry.configure(border_color=Theme.DANGER)
                return

            event.title = title_entry.get().strip() or event.title
            event.event_type = type_menu.get()
            event.location = location_entry.get().strip() or None
            event.description = desc_box.get("1.0", "end").strip() or None
            self.service.update_event(event)
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Save Changes")

        delete_btn = ctk.CTkButton(
            dialog.form, text="Delete Event", fg_color=Theme.DANGER, hover_color="#c93f43",
            command=lambda: (dialog.destroy(), self._confirm_delete(event)),
        )
        delete_btn.grid(row=12, column=0, sticky="ew", pady=(16, 0))
