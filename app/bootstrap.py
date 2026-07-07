"""
Application bootstrap sequence.

Responsible for, in order:
  1. Configuring logging.
  2. Ensuring all data directories exist.
  3. Running a routine backup if one is due.
  4. Running the migration engine (creates tables on first run, applies
     any pending schema migrations on subsequent runs).
  5. Logging a startup entry to the activity log.
"""

from __future__ import annotations

import logging

from app.config import AppMeta, Paths
from app.core.db.backup import BackupManager
from app.core.db.migrations import run_migrations
from app.services.activity_log_service import ActivityLogService
from app.utils.logging_setup import configure_logging

logger = logging.getLogger("jeremy_os.bootstrap")


def bootstrap() -> None:
    """Run the full startup sequence before any UI is constructed."""
    configure_logging()
    logger.info("Starting %s v%s", AppMeta.NAME, AppMeta.VERSION)

    Paths.ensure_all()

    backup_manager = BackupManager()
    if backup_manager.should_run_routine_backup():
        backup_manager.create_backup(reason="routine")

    run_migrations()

    ActivityLogService().log(
        module="System",
        action="startup",
        summary=f"{AppMeta.NAME} started",
    )
    logger.info("Bootstrap complete.")
