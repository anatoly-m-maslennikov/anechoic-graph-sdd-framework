import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import duckdb

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.project_database__pub import (
    LEGACY_DATABASE,
    PROJECT_DATABASE,
    console_state_path,
    migrate_project_database,
)


class ProjectDatabaseTests(unittest.TestCase):
    def test_state_selection_and_database_copy_after_an_offline_rename(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        runtime = root / ".anechoic_runtime"
        old, new = runtime / "workbench", runtime / "iwe_console"
        self.assertEqual(new, console_state_path(root))
        self.assertFalse(runtime.exists())
        old.mkdir(parents=True)
        self.assertEqual(old, console_state_path(root))
        with duckdb.connect(str(old / "projection.duckdb")) as connection:
            connection.execute(
                "CREATE TABLE work_journal AS SELECT 'saved' AS event"
            )
        old.rename(new)
        self.assertEqual(new, console_state_path(root))
        with duckdb.connect(str(migrate_project_database(root))) as connection:
            self.assertEqual(
                [("saved",)],
                connection.execute(
                    "SELECT event FROM work_journal",
                ).fetchall(),
            )
        self.assertFalse(old.exists())

    def test_state_selection_rejects_conflicting_directories(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        runtime = root / ".anechoic_runtime"
        for name in ("workbench", "iwe_console"):
            (runtime / name).mkdir(parents=True)
        with self.assertRaisesRegex(
            ValueError, "Both IWE Console and Workbench"
        ):
            console_state_path(root)

    def test_state_selection_rejects_symlinks_and_files(self):
        for relative in (
            ".anechoic_runtime",
            ".anechoic_runtime/workbench",
            ".anechoic_runtime/iwe_console",
        ):
            with (
                self.subTest(relative=relative),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory).resolve()
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(root / "missing", target_is_directory=True)
                with self.assertRaisesRegex(
                    ValueError, "runtime directories directly"
                ):
                    console_state_path(root)
                path.unlink()
                path.touch()
                with self.assertRaisesRegex(
                    ValueError, "runtime directories directly"
                ):
                    console_state_path(root)

    def test_migration_preserves_rows_and_never_overwrites_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            legacy = root / ".anechoic_runtime/workbench/projection.duckdb"
            legacy.parent.mkdir(parents=True)
            with duckdb.connect(str(legacy)) as connection:
                connection.execute("CREATE TABLE work_journal (event VARCHAR)")
                connection.execute("INSERT INTO work_journal VALUES ('saved')")
                connection.execute(
                    "CREATE TABLE durable_projection (value INTEGER)"
                )
                connection.execute(
                    "INSERT INTO durable_projection VALUES (42)"
                )
            target = migrate_project_database(root)
            self.assertEqual(
                root / ".anechoic_runtime/db/project.duckdb", target
            )
            with duckdb.connect(str(target)) as connection:
                self.assertEqual(
                    [("saved",)],
                    connection.execute(
                        "SELECT * FROM work_journal"
                    ).fetchall(),
                )
                self.assertEqual(
                    [(42,)],
                    connection.execute(
                        "SELECT * FROM durable_projection"
                    ).fetchall(),
                )
                connection.execute("INSERT INTO work_journal VALUES ('new')")
            self.assertEqual(target, migrate_project_database(root))
            with duckdb.connect(str(target)) as connection:
                self.assertEqual(
                    2,
                    connection.execute(
                        "SELECT count(*) FROM work_journal"
                    ).fetchone()[0],
                )
            self.assertTrue(legacy.is_file())

    def test_missing_database_does_not_create_one(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            self.assertFalse(migrate_project_database(root).exists())

    def test_migration_refuses_spill_escape_before_effects(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        root = (directory / "project").resolve()
        external = directory / "external"
        external.mkdir()
        target = root / ".anechoic_runtime/db/project.duckdb"
        target.parent.mkdir(parents=True)
        (target.parent / "duckdb-temp").symlink_to(
            external, target_is_directory=True
        )
        legacy = root / ".anechoic_runtime/workbench/projection.duckdb"
        legacy.parent.mkdir()
        legacy.write_bytes(b"original")
        with self.assertRaisesRegex(ValueError, "Project runtime directory"):
            migrate_project_database(root)
        self.assertFalse(target.exists())
        self.assertEqual(b"original", legacy.read_bytes())
        self.assertEqual([], list(external.iterdir()))

    def test_database_and_wal_aliases_refused_before_migration(self):
        for relative in (PROJECT_DATABASE, LEGACY_DATABASE):
            for sidecar, link in (
                ("", Path.hardlink_to),
                (".wal", Path.hardlink_to),
                (".wal", Path.symlink_to),
            ):
                with (
                    self.subTest(
                        database=relative, sidecar=sidecar, link=link.__name__
                    ),
                    tempfile.TemporaryDirectory() as directory,
                    patch("duckdb.connect") as connect,
                ):
                    outer = Path(directory).resolve()
                    root = outer / "project"
                    foreign = outer / "other-project.db"
                    foreign.write_bytes(b"original")
                    target = root / PROJECT_DATABASE
                    database = root / relative
                    entry = database.with_name(database.name + sidecar)
                    entry.parent.mkdir(parents=True)
                    if sidecar and database != target:
                        database.write_bytes(b"local")
                    link(entry, foreign)

                    with self.assertRaisesRegex(
                        ValueError, "Project runtime directory"
                    ):
                        migrate_project_database(root)

                    connect.assert_not_called()
                    self.assertEqual(b"original", foreign.read_bytes())
                    self.assertFalse((target.parent / "duckdb-temp").exists())
                    self.assertFalse(
                        any(target.parent.glob(".project-migration-*"))
                    )
                    if entry != target:
                        self.assertFalse(target.exists())
