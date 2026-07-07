"""
Lightweight schema-versioning migration engine.

Design:
  - A `schema_version` table holds a single row tracking the current version.
  - Migrations are plain Python callables registered in MIGRATIONS, keyed by
    the integer version they upgrade TO.
  - On startup, MigrationRunner compares the current version against
    app.config.AppMeta.DB_SCHEMA_TARGET_VERSION and applies any pending
    migrations in order, wrapped in a transaction, with an automatic backup
    taken beforehand.
  - New tables for brand-new installs are created via Base.metadata.create_all()
    prior to migrations running (migrations then only need to handle
    ALTER-style changes to pre-existing tables).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Callable

from sqlalchemy import Column, Integer, Table, inspect, text
from sqlalchemy.engine import Connection

from app.core.db.backup import BackupManager
from app.core.db.base import Base, engine, init_engine_metadata

logger = logging.getLogger("jeremy_os.migrations")

MigrationFunc = Callable[[Connection], None]


@dataclass(frozen=True)
class Migration:
    """A single schema migration step."""

    version: int
    description: str
    upgrade: MigrationFunc


def _migration_0001_initial_indexes(conn: Connection) -> None:
    """Add supplementary indexes not expressed directly on the ORM models.

    Safe to run multiple times: uses IF NOT EXISTS.
    """
    statements = [
        "CREATE INDEX IF NOT EXISTS ix_tasks_due_date ON tasks (due_date)",
        "CREATE INDEX IF NOT EXISTS ix_tasks_status ON tasks (status)",
        "CREATE INDEX IF NOT EXISTS ix_projects_status ON projects (status)",
        "CREATE INDEX IF NOT EXISTS ix_activity_log_created_at ON activity_log (created_at)",
        "CREATE INDEX IF NOT EXISTS ix_calendar_events_start_at ON calendar_events (start_at)",
        "CREATE INDEX IF NOT EXISTS ix_finance_transactions_occurred_at ON finance_transactions (occurred_at)",
        "CREATE INDEX IF NOT EXISTS ix_notes_updated_at ON notes (updated_at)",
        "CREATE INDEX IF NOT EXISTS ix_documents_category ON documents (category)",
    ]
    for stmt in statements:
        conn.execute(text(stmt))


# Registry of migrations in ascending version order. Version 1 is the
# baseline for a fresh schema; add new Migration entries here as the schema
# evolves (never mutate a prior migration once it has shipped).
MIGRATIONS: list[Migration] = [
    Migration(
        version=1,
        description="Baseline indexes for core tables",
        upgrade=_migration_0001_initial_indexes,
    ),
]


SCHEMA_VERSION_TABLE = "schema_version"


class MigrationRunner:
    """Applies pending migrations against the live SQLite database."""

    def __init__(self) -> None:
        self.backup_manager = BackupManager()

    def run(self) -> None:
        """Ensure metadata tables exist, then apply any pending migrations."""
        init_engine_metadata()
        self._ensure_schema_version_table()
        self._create_all_tables()

        current = self._get_current_version()
        pending = [m for m in MIGRATIONS if m.version > current]

        if not pending:
            logger.info("Database schema up to date (version %d).", current)
            return

        logger.info("Applying %d pending migration(s) from version %d.", len(pending), current)
        self.backup_manager.create_backup(reason="pre_migration")

        with engine.begin() as conn:
            for migration in pending:
                logger.info("Applying migration %d: %s", migration.version, migration.description)
                migration.upgrade(conn)
                self._set_version(conn, migration.version)

        logger.info("Migrations complete. Schema now at version %d.", pending[-1].version)

    def _create_all_tables(self) -> None:
        Base.metadata.create_all(bind=engine)

    def _ensure_schema_version_table(self) -> None:
        inspector = inspect(engine)
        if SCHEMA_VERSION_TABLE in inspector.get_table_names():
            return
        metadata = Base.metadata
        Table(
            SCHEMA_VERSION_TABLE,
            metadata,
            Column("id", Integer, primary_key=True),
            Column("version", Integer, nullable=False),
            extend_existing=True,
        )
        metadata.create_all(bind=engine, tables=[metadata.tables[SCHEMA_VERSION_TABLE]])
        with engine.begin() as conn:
            conn.execute(text(f"INSERT INTO {SCHEMA_VERSION_TABLE} (id, version) VALUES (1, 0)"))

    def _get_current_version(self) -> int:
        with engine.connect() as conn:
            result = conn.execute(text(f"SELECT version FROM {SCHEMA_VERSION_TABLE} WHERE id = 1"))
            row = result.fetchone()
            return row[0] if row else 0

    def _set_version(self, conn: Connection, version: int) -> None:
        conn.execute(text(f"UPDATE {SCHEMA_VERSION_TABLE} SET version = :v WHERE id = 1"), {"v": version})


def run_migrations() -> None:
    """Convenience module-level entry point used by the app bootstrapper."""
    MigrationRunner().run()
