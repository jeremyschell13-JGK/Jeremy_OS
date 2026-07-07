"""Repository for the SettingEntry key/value store."""

from __future__ import annotations

from app.core.db.base import SessionLocal
from app.models.settings import SettingEntry


class SettingsRepository:
    """Simple typed get/set access over the settings table."""

    def get(self, key: str, default: str | None = None) -> str | None:
        """Return the stored value for a key, or `default` if unset."""
        session = SessionLocal()
        try:
            entry = session.get(SettingEntry, key)
            return entry.value if entry is not None else default
        finally:
            session.close()

    def set(self, key: str, value: str) -> None:
        """Upsert a setting value."""
        session = SessionLocal()
        try:
            entry = session.get(SettingEntry, key)
            if entry is None:
                entry = SettingEntry(key=key, value=value)
                session.add(entry)
            else:
                entry.value = value
            session.commit()
        finally:
            session.close()

    def get_bool(self, key: str, default: bool = False) -> bool:
        """Return a setting parsed as a boolean ('true'/'1' => True)."""
        raw = self.get(key, "true" if default else "false")
        return str(raw).strip().lower() in ("true", "1", "yes")

    def set_bool(self, key: str, value: bool) -> None:
        """Store a boolean setting as 'true'/'false'."""
        self.set(key, "true" if value else "false")
