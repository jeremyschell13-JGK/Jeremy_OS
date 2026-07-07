"""Document Vault module — real file upload, browse, open, and delete."""

from __future__ import annotations

import subprocess
import sys
from tkinter import filedialog

import customtkinter as ctk

from app.config import Theme
from app.models.document import DOCUMENT_CATEGORIES
from app.services.document_service import DocumentService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader
from app.views.components.dialogs import ConfirmDialog, FormDialog

FILTER_ALL = "All Categories"


class DocumentVaultView(ctk.CTkFrame):
    """Upload files into the vault, browse them, open or delete them."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.service = DocumentService()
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
        SectionHeader(header_row, "Document Vault", "+ Upload File", self._open_upload_dialog).grid(
            row=0, column=0, sticky="ew"
        )

    def _build_filter_bar(self) -> None:
        filter_bar = ctk.CTkFrame(self, fg_color="transparent")
        filter_bar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        values = [FILTER_ALL, *DOCUMENT_CATEGORIES]
        self.filter_var = ctk.StringVar(value=FILTER_ALL)
        filter_menu = ctk.CTkOptionMenu(
            filter_bar, values=values, variable=self.filter_var, command=self._on_filter_change,
            fg_color=Theme.BG_INPUT, button_color=Theme.ACCENT, button_hover_color=Theme.ACCENT_HOVER,
            text_color=Theme.TEXT_PRIMARY, width=180,
        )
        filter_menu.pack(side="left")

        self.search_entry = ctk.CTkEntry(
            filter_bar, placeholder_text="Search documents...", fg_color=Theme.BG_INPUT,
            border_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, width=240,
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
        """Reload the document list according to the current filter/search."""
        for child in self.list_container.winfo_children():
            child.destroy()

        query = self.search_entry.get().strip() if hasattr(self, "search_entry") else ""
        if query:
            documents = self.service.search(query)
        elif self.current_filter == FILTER_ALL:
            documents = self.service.get_all_documents()
        else:
            documents = self.service.get_by_category(self.current_filter)

        if not documents:
            ctk.CTkLabel(
                self.list_container, text="No documents yet. Upload your first file.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 13),
            ).grid(row=0, column=0, sticky="w", pady=20)
            return

        for i, document in enumerate(documents):
            self._build_document_row(document, i)

    def _build_document_row(self, document, row: int) -> None:
        card = Card(self.list_container, corner_radius=Theme.CORNER_RADIUS_SM)
        card.grid(row=row, column=0, sticky="ew", pady=5)
        card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 4))
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row, text=document.original_filename, font=(Theme.FONT_FAMILY, 14, "bold"),
            text_color=Theme.TEXT_PRIMARY, anchor="w",
        ).grid(row=0, column=0, sticky="w")

        Badge(top_row, document.category, Theme.ACCENT).grid(row=0, column=1, sticky="e")

        if document.description:
            ctk.CTkLabel(
                card, text=document.description, font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_SECONDARY,
                anchor="w", wraplength=760, justify="left",
            ).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 6))

        meta_bits = [
            self.service.format_size(document.file_size_bytes),
            document.created_at.strftime("%b %d, %Y"),
        ]
        if document.mime_type:
            meta_bits.append(document.mime_type)
        ctk.CTkLabel(
            card, text="  ·  ".join(meta_bits), font=(Theme.FONT_FAMILY, 10), text_color=Theme.TEXT_MUTED, anchor="w",
        ).grid(row=2, column=0, sticky="w", padx=16, pady=(0, 10))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 14))

        ctk.CTkButton(
            button_row, text="Open", width=70, height=28, fg_color=Theme.ACCENT, hover_color=Theme.ACCENT_HOVER,
            font=(Theme.FONT_FAMILY, 11), command=lambda d=document: self._open_file(d),
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            button_row, text="Show in Folder", width=110, height=28, fg_color=Theme.BG_INPUT,
            hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, font=(Theme.FONT_FAMILY, 11),
            command=lambda d=document: self._reveal_in_folder(d),
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            button_row, text="Edit Info", width=80, height=28, fg_color=Theme.BG_INPUT,
            hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, font=(Theme.FONT_FAMILY, 11),
            command=lambda d=document: self._open_edit_dialog(d),
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            button_row, text="Delete", width=64, height=28, fg_color=Theme.DANGER,
            hover_color="#c93f43", font=(Theme.FONT_FAMILY, 11),
            command=lambda d=document: self._confirm_delete(d),
        ).pack(side="left", padx=6)

    def _open_file(self, document) -> None:
        path = self.service.get_file_path(document)
        if not path.exists():
            return
        if sys.platform == "win32":
            subprocess.Popen(["cmd", "/c", "start", "", str(path)], shell=False)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])

    def _reveal_in_folder(self, document) -> None:
        path = self.service.get_file_path(document)
        if sys.platform == "win32":
            subprocess.Popen(["explorer", "/select,", str(path)])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path.parent)])

    def _confirm_delete(self, document) -> None:
        ConfirmDialog(
            self, title="Delete Document",
            message=f"Delete '{document.original_filename}' from the vault? This cannot be undone.",
            on_confirm=lambda: self._delete_document(document.id),
        )

    def _delete_document(self, document_id: int) -> None:
        self.service.delete_document(document_id)
        self.refresh()

    def _open_upload_dialog(self) -> None:
        source_path = filedialog.askopenfilename(title="Select a file to add to the vault")
        if not source_path:
            return

        dialog = FormDialog(self, title="File Details", height=380)
        category_menu = dialog.labeled_optionmenu(0, "Category", list(DOCUMENT_CATEGORIES), initial="Other")
        description_box = dialog.labeled_textbox(1, "Description (optional)", height=90)

        def _save() -> None:
            self.service.import_file(
                source_path=source_path, category=category_menu.get(),
                description=description_box.get("1.0", "end").strip(),
            )
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Add to Vault")

    def _open_edit_dialog(self, document) -> None:
        dialog = FormDialog(self, title="Edit Document Info", height=380)
        category_menu = dialog.labeled_optionmenu(0, "Category", list(DOCUMENT_CATEGORIES), initial=document.category)
        description_box = dialog.labeled_textbox(1, "Description", initial=document.description or "", height=90)

        def _save() -> None:
            document.category = category_menu.get()
            document.description = description_box.get("1.0", "end").strip() or None
            self.service.update_document(document)
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Save Changes")
