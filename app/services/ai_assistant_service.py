"""
Business logic for the AI Assistant module.

Wraps the Anthropic API. The API key and preferred model are stored in the
Settings key/value table (never hardcoded), so Jeremy supplies his own key
via the Settings screen. Network calls only happen when the person sends a
message; if no key is configured, callers get a clear ValueError to show
in the UI rather than a raw SDK exception.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.repositories.settings_repository import SettingsRepository
from app.services.activity_log_service import ActivityLogService
from app.services.finance_service import FinanceService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService

SETTINGS_KEY_API_KEY = "anthropic_api_key"
SETTINGS_KEY_MODEL = "anthropic_model"
DEFAULT_MODEL = "claude-sonnet-5"
AVAILABLE_MODELS = ["claude-sonnet-5", "claude-opus-4-8", "claude-haiku-4-5-20251001"]

SYSTEM_PROMPT_TEMPLATE = """You are the AI Assistant built into Jeremy OS, a personal desktop \
operating system for Jeremy, an Engineering Technician at EIS. You have visibility into a \
snapshot of his current data below. Use it to give specific, grounded answers when relevant, \
and otherwise just be a helpful, direct assistant. Keep responses concise and practical.

Current snapshot:
{context}
"""


@dataclass(frozen=True)
class ChatMessage:
    """A single turn in the assistant conversation."""

    role: str  # "user" or "assistant"
    content: str


class AIAssistantService:
    """Coordinates API key storage, context assembly, and chat completions."""

    def __init__(self, settings_repo: SettingsRepository | None = None) -> None:
        self._settings = settings_repo or SettingsRepository()
        self._activity = ActivityLogService()
        self._task_service = TaskService()
        self._project_service = ProjectService()
        self._finance_service = FinanceService()

    def get_api_key(self) -> str | None:
        """Return the stored Anthropic API key, or None if not configured."""
        return self._settings.get(SETTINGS_KEY_API_KEY)

    def set_api_key(self, api_key: str) -> None:
        """Store the Anthropic API key for future sessions."""
        self._settings.set(SETTINGS_KEY_API_KEY, api_key.strip())

    def get_model(self) -> str:
        """Return the configured model, or the default if unset."""
        return self._settings.get(SETTINGS_KEY_MODEL, DEFAULT_MODEL) or DEFAULT_MODEL

    def set_model(self, model: str) -> None:
        """Store the preferred model for future sessions."""
        self._settings.set(SETTINGS_KEY_MODEL, model)

    def is_configured(self) -> bool:
        """True if an API key has been saved."""
        return bool(self.get_api_key())

    def build_context_snapshot(self) -> str:
        """Assemble a short plain-text summary of current tasks/projects/finances."""
        open_tasks = self._task_service.get_open_tasks()
        overdue = self._task_service.get_overdue()
        active_projects = self._project_service.get_active_projects()
        net_worth = self._finance_service.get_net_worth()

        lines = [
            f"- {len(open_tasks)} open task(s), {len(overdue)} overdue.",
            f"- {len(active_projects)} active project(s).",
            f"- Net worth across accounts: ${net_worth:,.2f}.",
        ]
        if overdue:
            lines.append("Overdue tasks: " + "; ".join(t.title for t in overdue[:5]))
        if active_projects:
            lines.append("Active projects: " + "; ".join(p.name for p in active_projects[:5]))
        return "\n".join(lines)

    def send_message(self, conversation: list[ChatMessage]) -> str:
        """Send the full conversation to Claude and return the assistant's reply.

        Raises ValueError if no API key is configured, or RuntimeError if the
        API call itself fails (network error, invalid key, rate limit, etc.).
        """
        api_key = self.get_api_key()
        if not api_key:
            raise ValueError(
                "No Anthropic API key configured. Add one in Settings to use the AI Assistant."
            )

        try:
            import anthropic
        except ImportError as exc:
            raise RuntimeError(
                "The 'anthropic' package is not installed. Run: pip install anthropic"
            ) from exc

        client = anthropic.Anthropic(api_key=api_key)
        system_prompt = SYSTEM_PROMPT_TEMPLATE.format(context=self.build_context_snapshot())

        try:
            response = client.messages.create(
                model=self.get_model(),
                max_tokens=1024,
                system=system_prompt,
                messages=[{"role": m.role, "content": m.content} for m in conversation],
            )
        except Exception as exc:  # noqa: BLE001 - surface any SDK/network error clearly to the UI
            raise RuntimeError(f"AI Assistant request failed: {exc}") from exc

        reply_text = "".join(block.text for block in response.content if hasattr(block, "text"))
        self._activity.log(
            module="AI Assistant", action="chat", summary="Exchanged a message with the AI Assistant",
        )
        return reply_text
