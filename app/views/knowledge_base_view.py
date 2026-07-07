"""Knowledge Base module — a lightweight personal wiki."""

from __future__ import annotations

import customtkinter as ctk

from app.config import Theme
from app.models.knowledge_article import KB_CATEGORIES
from app.services.knowledge_service import KnowledgeService
from app.views.components.badge import Badge
from app.views.components.cards import Card, SectionHeader
from app.views.components.dialogs import ConfirmDialog, FormDialog

FILTER_ALL = "All Categories"


class KnowledgeBaseView(ctk.CTkFrame):
    """List of articles with category filtering, search, and edit dialogs."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.service = KnowledgeService()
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
        SectionHeader(header_row, "Knowledge Base", "+ New Article", self._open_create_dialog).grid(
            row=0, column=0, sticky="ew"
        )

    def _build_filter_bar(self) -> None:
        filter_bar = ctk.CTkFrame(self, fg_color="transparent")
        filter_bar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))

        values = [FILTER_ALL, *KB_CATEGORIES]
        self.filter_var = ctk.StringVar(value=FILTER_ALL)
        filter_menu = ctk.CTkOptionMenu(
            filter_bar, values=values, variable=self.filter_var, command=self._on_filter_change,
            fg_color=Theme.BG_INPUT, button_color=Theme.ACCENT, button_hover_color=Theme.ACCENT_HOVER,
            text_color=Theme.TEXT_PRIMARY, width=180,
        )
        filter_menu.pack(side="left")

        self.search_entry = ctk.CTkEntry(
            filter_bar, placeholder_text="Search articles...", fg_color=Theme.BG_INPUT,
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
        """Reload the article list according to the current filter/search."""
        for child in self.list_container.winfo_children():
            child.destroy()

        query = self.search_entry.get().strip() if hasattr(self, "search_entry") else ""
        if query:
            articles = self.service.search(query)
        elif self.current_filter == FILTER_ALL:
            articles = self.service.get_all_articles()
        else:
            articles = self.service.get_by_category(self.current_filter)

        if not articles:
            ctk.CTkLabel(
                self.list_container, text="No articles yet. Capture what you know.",
                text_color=Theme.TEXT_MUTED, font=(Theme.FONT_FAMILY, 13),
            ).grid(row=0, column=0, sticky="w", pady=20)
            return

        for i, article in enumerate(articles):
            self._build_article_row(article, i)

    def _build_article_row(self, article, row: int) -> None:
        card = Card(self.list_container, corner_radius=Theme.CORNER_RADIUS_SM)
        card.grid(row=row, column=0, sticky="ew", pady=5)
        card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 4))
        top_row.grid_columnconfigure(0, weight=1)

        title_text = ("\U0001F4CC " if article.is_pinned else "") + article.title
        ctk.CTkLabel(
            top_row, text=title_text, font=(Theme.FONT_FAMILY, 14, "bold"),
            text_color=Theme.TEXT_PRIMARY, anchor="w",
        ).grid(row=0, column=0, sticky="w")

        Badge(top_row, article.category, Theme.ACCENT).grid(row=0, column=1, sticky="e")

        preview = article.content_markdown.strip().replace("\n", " ")
        if len(preview) > 160:
            preview = preview[:160] + "..."
        if preview:
            ctk.CTkLabel(
                card, text=preview, font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_SECONDARY,
                anchor="w", wraplength=760, justify="left",
            ).grid(row=1, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 8))

        if article.tag_list:
            tag_row = ctk.CTkFrame(card, fg_color="transparent")
            tag_row.grid(row=2, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 8))
            for tag in article.tag_list[:6]:
                Badge(tag_row, tag, Theme.BG_INPUT).pack(side="left", padx=(0, 6))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=3, column=0, columnspan=2, sticky="ew", padx=16, pady=(0, 14))

        ctk.CTkButton(
            button_row, text="Pin" if not article.is_pinned else "Unpin", width=56, height=28,
            fg_color=Theme.BG_INPUT, hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY,
            font=(Theme.FONT_FAMILY, 11), command=lambda a=article: self._toggle_pin(a.id),
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            button_row, text="Edit", width=56, height=28, fg_color=Theme.BG_INPUT,
            hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, font=(Theme.FONT_FAMILY, 11),
            command=lambda a=article: self._open_edit_dialog(a),
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            button_row, text="Delete", width=64, height=28, fg_color=Theme.DANGER,
            hover_color="#c93f43", font=(Theme.FONT_FAMILY, 11),
            command=lambda a=article: self._confirm_delete(a),
        ).pack(side="left", padx=6)

    def _toggle_pin(self, article_id: int) -> None:
        self.service.toggle_pin(article_id)
        self.refresh()

    def _confirm_delete(self, article) -> None:
        ConfirmDialog(
            self, title="Delete Article", message=f"Delete '{article.title}'? This cannot be undone.",
            on_confirm=lambda: self._delete(article.id),
        )

    def _delete(self, article_id: int) -> None:
        self.service.delete_article(article_id)
        self.refresh()

    def _open_create_dialog(self) -> None:
        dialog = FormDialog(self, title="New Article", height=560)
        title_entry = dialog.labeled_entry(0, "Title", placeholder="e.g. Torque specs for the F-150")
        category_menu = dialog.labeled_optionmenu(1, "Category", list(KB_CATEGORIES), initial="General")
        tags_entry = dialog.labeled_entry(2, "Tags (comma-separated, optional)", placeholder="e.g. reference, vehicle")
        content_box = dialog.labeled_textbox(3, "Content", height=180)

        def _save() -> None:
            try:
                self.service.create_article(
                    title=title_entry.get(), category=category_menu.get(),
                    content_markdown=content_box.get("1.0", "end").strip(), tags=tags_entry.get(),
                )
            except ValueError:
                title_entry.configure(border_color=Theme.DANGER)
                return
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Create Article")

    def _open_edit_dialog(self, article) -> None:
        dialog = FormDialog(self, title="Edit Article", height=560)
        title_entry = dialog.labeled_entry(0, "Title", initial=article.title)
        category_menu = dialog.labeled_optionmenu(1, "Category", list(KB_CATEGORIES), initial=article.category)
        tags_entry = dialog.labeled_entry(2, "Tags (comma-separated)", initial=article.tags or "")
        content_box = dialog.labeled_textbox(3, "Content", initial=article.content_markdown, height=180)

        def _save() -> None:
            article.title = title_entry.get().strip() or article.title
            article.category = category_menu.get()
            article.tags = tags_entry.get().strip() or None
            article.content_markdown = content_box.get("1.0", "end").strip()
            self.service.update_article(article)
            dialog.destroy()
            self.refresh()

        dialog.add_actions(_save, save_label="Save Changes")
