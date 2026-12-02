"""Keep database opening separate from Project connection initialization."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from ..kernel_query.query_database.query_database__shared import query_store


class DatabaseFileAdapterTests(TestCase):
    def test_memory_connection_initializes_with_original_arguments(self):
        connection = Mock()
        with (
            patch("duckdb.connect", return_value=connection) as connect,
            patch.object(query_store, "_initialize_connection") as initialize,
        ):
            self.assertEqual(
                (connection, initialize.return_value),
                query_store._connect(None, None, None, False),
            )
        connect.assert_called_once_with(
            ":memory:",
            config={"temp_directory": "", "memory_limit": "256MB"},
        )
        initialize.assert_called_once_with(connection, None, None, False, None)

    def test_disk_connection_uses_same_spill_and_extension_settings(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            database = root / "project" / "project.duckdb"
            extension, journal = root / "extensions", root / "journal.duckdb"
            connection = Mock()
            with (
                patch("duckdb.connect", return_value=connection) as connect,
                patch.object(
                    query_store, "_initialize_connection"
                ) as initialize,
            ):
                self.assertEqual(
                    (connection, initialize.return_value),
                    query_store._connect(extension, database, journal, True),
                )
            spill = database.parent / "duckdb-temp"
            self.assertTrue(spill.is_dir())
            connect.assert_called_once_with(
                str(database),
                config={
                    "temp_directory": str(spill),
                    "memory_limit": "256MB",
                    "extension_directory": str(extension),
                },
            )
            initialize.assert_called_once_with(
                connection, database, journal, True, None
            )

    def test_raw_open_does_not_initialize_project_state(self):
        connection = Mock()
        with (
            patch("duckdb.connect", return_value=connection),
            patch.object(query_store, "_initialize_connection") as initialize,
        ):
            self.assertIs(
                connection,
                query_store.database_file_adapter.open_database(None, None),
            )
        initialize.assert_not_called()

    def test_missing_duckdb_keeps_existing_error(self):
        with (
            patch.dict(sys.modules, {"duckdb": None}),
            self.assertRaisesRegex(
                query_store.WorkbenchUnavailableError,
                "DuckDB runtime is unavailable",
            ),
        ):
            query_store._connect(None, None)
