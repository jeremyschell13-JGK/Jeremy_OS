"""
Automatic SQLite backup manager.

Backups are taken:
  - Before every migration is applied.
  - On a rolling schedule (once per app launch, at most once per N hours).
  - On demand, via BackupManager.create_backup().

Old backups are pruned to keep disk usage bounded.
"""

from __future__ import annotations

import logging
import shutil
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from app.config import Paths

logger = logging.getLogger("jeremy_os.backup")

MAX_BACKUPS_TO_KEEP = 30
MIN_HOURS_BETWEEN_ROUTINE_BACKUPS = 12


@dataclass(frozen=True)
class BackupRecord:
    """Metadata describing a single backup file on disk."""

    path: Path
    created_at: datetime
    size_bytes: int
    reason: str


class BackupManager:
    """Creates, lists, prunes, and restores SQLite database backups."""

    def __init__(self, db_path: Path | None = None, backups_dir: Path | None = None) -> None:
        self.db_path = db_path or Paths.DATABASE_FILE
        self.backups_dir = backups_dir or Paths.BACKUPS_DIR
        self.backups_dir.mkdir(parents=True, exist_ok=True)

    def create_backup(self, reason: str = "manual") -> Path | None:
        """Create a consistent backup of the live database using SQLite's
        online backup API (safe even while the app holds connections open).

        Returns the path to the created backup file, or None if the source
        database does not exist yet (first launch).
        """
        if not self.db_path.exists():
            logger.info("No database file yet; skipping backup (reason=%s).", reason)
            return None

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_reason = reason.replace(" ", "_")
        backup_path = self.backups_dir / f"jeremy_os_{safe_reason}_{timestamp}.db"

        source_conn = sqlite3.connect(str(self.db_path))
        dest_conn = sqlite3.connect(str(backup_path))
        try:
            with dest_conn:
                source_conn.backup(dest_conn)
            logger.info("Backup created: %s (reason=%s)", backup_path, reason)
        finally:
            source_conn.close()
            dest_conn.close()

        self._prune_old_backups()
        return backup_path

    def should_run_routine_backup(self) -> bool:
        """Return True if enough time has passed since the last routine backup."""
        latest = self._latest_backup_of_reason("routine")
        if latest is None:
            return True
        return datetime.now() - latest.created_at > timedelta(hours=MIN_HOURS_BETWEEN_ROUTINE_BACKUPS)

    def list_backups(self) -> list[BackupRecord]:
        """Return all backups sorted newest-first."""
        records: list[BackupRecord] = []
        for file_path in self.backups_dir.glob("jeremy_os_*.db"):
            stat = file_path.stat()
            reason = self._extract_reason(file_path.name)
            records.append(
                BackupRecord(
                    path=file_path,
                    created_at=datetime.fromtimestamp(stat.st_mtime),
                    size_bytes=stat.st_size,
                    reason=reason,
                )
            )
        return sorted(records, key=lambda r: r.created_at, reverse=True)

    def restore_backup(self, backup_path: Path) -> None:
        """Restore the database from a given backup file.

        The current live database is itself backed up first (reason=
        'pre_restore_safety') so a bad restore can always be undone.
        """
        if not backup_path.exists():
            raise FileNotFoundError(f"Backup file not found: {backup_path}")

        self.create_backup(reason="pre_restore_safety")
        shutil.copy2(backup_path, self.db_path)
        logger.warning("Database restored from backup: %s", backup_path)

    def _prune_old_backups(self) -> None:
        records = self.list_backups()
        if len(records) <= MAX_BACKUPS_TO_KEEP:
            return
        for record in records[MAX_BACKUPS_TO_KEEP:]:
            try:
                record.path.unlink()
                logger.info("Pruned old backup: %s", record.path)
            except OSError:
                logger.exception("Failed to prune backup: %s", record.path)

    def _latest_backup_of_reason(self, reason: str) -> BackupRecord | None:
        matching = [r for r in self.list_backups() if r.reason == reason]
        return matching[0] if matching else None

    @staticmethod
    def _extract_reason(filename: str) -> str:
        # jeremy_os_<reason>_<timestamp>.db
        stem = filename[len("jeremy_os_"):-len(".db")]
        parts = stem.rsplit("_", 2)  # reason, date, time
        return parts[0] if len(parts) == 3 else "unknown"
