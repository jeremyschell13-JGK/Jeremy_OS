"""Notes module — a quick-capture, Pinterest-style grid of freeform notes."""

from __future__ import annotations

import customtkinter as ctk

from app.config import Theme
from app.services.note_service import NoteService
from app.views.components.cards import Card, SectionHeader
from app.views.components.dialogs import ConfirmDialog, FormDialog

NOTE_COLORS = {
    "Default": Theme.BG_CARD,
    "Blue": "#1c2b45",
    "Green": "#1c3a2a",
    "Amber": "#3a301c",
    "Red": "#3a1c22",
}


class NotesView(ctk.CTkScrollableFrame):
    """Grid of quick-capture notes with pin/edit/delete."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.service = NoteService()
        for col in range(3):
            self.grid_columnconfigure(col, weight=1, uniform="notes")
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the notes grid from current data."""
        for child in self.winfo_children():
            child.destroy()

        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, columnspan=3, sticky="ew", padx=4, pady=(4, 16))
        header_row.grid_columnconfigure(0, weight=1)
        SectionHeader(header_row, "Notes", "+ New Note", self._open_create_dialog).grid(
            row=0, column=0, sticky="ew"
        )

        notes = self.service.get_all_notes()
        if not notes:
            ctk.CTkLabel(
                self, text="No notes yet. Capture your first thought.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 13),
            ).grid(row=1, column=0, columnspan=3, sticky="w", pady=20)
            return

        for i, note in enumerate(notes):
            row, col = divmod(i, 3)
            self._build_note_card(note, row + 1, col)

    def _build_note_card(self, note, row: int, col: int) -> None:
        fg_color = NOTE_COLORS.get(note.color_tag or "Default", Theme.BG_CARD)
        card = Card(self, fg_color=fg_color)
        card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
        card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 4))
        top_row.grid_columnconfigure(0, weight=1)

        title_text = ("\U0001F4CC " if note.is_pinned else "") + note.title
        ctk.CTkLabel(
            top_row, text=title_text, font=(Theme.FONT_FAMILY, 14, "bold"),
            text_color=Theme.TEXT_PRIMARY, anchor="w", wraplength=220, justify="left",
        ).grid(row=0, column=0, sticky="w")

        if note.content:
            ctk.CTkLabel(
                card, text=note.content, font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_SECONDARY,
                anchor="w", wraplength=240, justify="left",
            ).grid(row=1, column=0, sticky="w", padx=14, pady=(0, 10))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 14))

        ctk.CTkButton(
            button_row, text="Pin" if not note.is_pinned else "Unpin", width=56, height=26,
            fg_color=Theme.BG_INPUT, hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY,
            font=(Theme.FONT_FAMILY, 11), command=lambda n=note: self._toggle_pin(n.id),
        ).pack(side="left", padx=(0, 4))

        ctk.CTkButton(
            button_row, text="Edit", width=56, height=26, fg_color=Theme.BG_INPUT,
            hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, font=(Theme.FONT_FAMILY, 11),
            command=lambda n=note: self._open_edit_dialog(n),
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            button_row, text="Delete", width=64, height=26, fg_color=Theme.DANGER,
            hover_color="#c93f43", font=(Theme.FONT_FAMILY, 11),
            command=lambda n=note: self._confirm_delete(n),
        ).pack(side="left", padx=4)

    def _toggle_pin(self, note_id: int) -> None:
        self.service.toggle_pin(note_id)
        self.refresh()

    def _confirm_delete(self, note) -> None:
        ConfirmDialog(
            self, title="Delete Note", message=f"Delete '{note.title}'? This cannot be undone.",
            on_confirm=lambda: self._delete_note(note.id),
        )

    def _delete_note(self, note_id: int) -> None:
        self.service.delete_note(note_id)
        self.refresh()

    def _open_create_dialog(self) -> None:
        dialog = FormDialog(self, title="New Note", height=460)
        title_entry = dialog.labeled_entry(0, "Title", placeholder="Untitled Note")
        content_box = dialog.labeled_textbox(1, "Content", height=140)
        color_menu = dialog.labeled_optionmenu(2, "Color", list(NOTE_COLORS.keys()), initial="Default")

        def _save() -> None:
            self.service.create_note(
                title=title_entry.get() or "Untitled Note",
                content=content_box.get("1.0", "end").strip(),
                color_tag=color_menu.get(),
            )
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Create Note")

    def _open_edit_dialog(self, note) -> None:
        dialog = FormDialog(self, title="Edit Note", height=460)
        title_entry = dialog.labeled_entry(0, "Title", initial=note.title)
        content_box = dialog.labeled_textbox(1, "Content", initial=note.content, height=140)
        color_menu = dialog.labeled_optionmenu(
            2, "Color", list(NOTE_COLORS.keys()), initial=note.color_tag or "Default"
        )

        def _save() -> None:
            note.title = title_entry.get().strip() or note.title
            note.content = content_box.get("1.0", "end").strip()
            note.color_tag = color_menu.get()
            self.service.update_note(note)
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Save Changes")
