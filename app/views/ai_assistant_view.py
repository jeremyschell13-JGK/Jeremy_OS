"""AI Assistant module — a real chat interface backed by the Anthropic API."""

from __future__ import annotations

import threading

import customtkinter as ctk

from app.config import Theme
from app.services.ai_assistant_service import AIAssistantService, ChatMessage
from app.views.components.cards import Card, SectionHeader


class AIAssistantView(ctk.CTkFrame):
    """Chat UI: message history, input box, and a live connection to Claude."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=Theme.BG_PRIMARY, **kwargs)
        self.service = AIAssistantService()
        self.conversation: list[ChatMessage] = []

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_message_area()
        self._build_input_area()

        if not self.service.is_configured():
            self._append_system_notice(
                "No API key configured yet. Go to Settings to add your Anthropic API key, "
                "then come back here to start chatting."
            )
        else:
            self._append_system_notice(
                "Connected. I can see a live snapshot of your tasks, projects, and finances — ask away."
            )

    def _build_header(self) -> None:
        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_row.grid_columnconfigure(0, weight=1)
        SectionHeader(header_row, "AI Assistant").grid(row=0, column=0, sticky="ew")

    def _build_message_area(self) -> None:
        self.message_area = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.message_area.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 10))
        self.message_area.grid_columnconfigure(0, weight=1)
        self._message_row_count = 0

    def _build_input_area(self) -> None:
        input_row = ctk.CTkFrame(self, fg_color="transparent")
        input_row.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        input_row.grid_columnconfigure(0, weight=1)

        self.input_entry = ctk.CTkEntry(
            input_row, placeholder_text="Ask your assistant anything...", fg_color=Theme.BG_INPUT,
            border_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY, height=40,
        )
        self.input_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.input_entry.bind("<Return>", lambda _e: self._send())

        self.send_button = ctk.CTkButton(
            input_row, text="Send", width=90, height=40, fg_color=Theme.ACCENT, hover_color=Theme.ACCENT_HOVER,
            command=self._send,
        )
        self.send_button.grid(row=0, column=1)

    def _append_message(self, role: str, content: str) -> None:
        is_user = role == "user"
        bubble = Card(
            self.message_area,
            fg_color=Theme.ACCENT_SOFT if is_user else Theme.BG_CARD,
            corner_radius=Theme.CORNER_RADIUS_SM,
        )
        bubble.grid(row=self._message_row_count, column=0, sticky="e" if is_user else "w", padx=4, pady=4)

        label_text = "You" if is_user else "Assistant"
        ctk.CTkLabel(
            bubble, text=label_text, font=(Theme.FONT_FAMILY, 10, "bold"),
            text_color=Theme.TEXT_MUTED, anchor="w",
        ).pack(anchor="w", padx=14, pady=(10, 0))

        ctk.CTkLabel(
            bubble, text=content, font=(Theme.FONT_FAMILY, 13), text_color=Theme.TEXT_PRIMARY,
            anchor="w", wraplength=560, justify="left",
        ).pack(anchor="w", padx=14, pady=(2, 10))

        self._message_row_count += 1
        self.after(50, lambda: self.message_area._parent_canvas.yview_moveto(1.0))

    def _append_system_notice(self, text: str) -> None:
        notice = ctk.CTkLabel(
            self.message_area, text=text, font=(Theme.FONT_FAMILY, 12), text_color=Theme.TEXT_MUTED,
            anchor="w", wraplength=700, justify="left",
        )
        notice.grid(row=self._message_row_count, column=0, sticky="w", padx=4, pady=8)
        self._message_row_count += 1

    def _send(self) -> None:
        text = self.input_entry.get().strip()
        if not text:
            return

        self.input_entry.delete(0, "end")
        self._append_message("user", text)
        self.conversation.append(ChatMessage(role="user", content=text))

        self.send_button.configure(state="disabled", text="...")
        self.input_entry.configure(state="disabled")

        thread = threading.Thread(target=self._get_reply_in_background, daemon=True)
        thread.start()

    def _get_reply_in_background(self) -> None:
        try:
            reply = self.service.send_message(self.conversation)
            error_text = None
        except (ValueError, RuntimeError) as exc:
            reply = None
            error_text = str(exc)

        self.after(0, lambda: self._handle_reply(reply, error_text))

    def _handle_reply(self, reply: str | None, error_text: str | None) -> None:
        self.send_button.configure(state="normal", text="Send")
        self.input_entry.configure(state="normal")

        if error_text:
            self._append_system_notice(f"\u26A0 {error_text}")
            return

        if reply:
            self.conversation.append(ChatMessage(role="assistant", content=reply))
            self._append_message("assistant", reply)

    def refresh(self) -> None:
        """No server-side state to reload; present for interface consistency."""
        return
