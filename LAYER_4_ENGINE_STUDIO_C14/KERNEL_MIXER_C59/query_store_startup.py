"""Initialize and clear the process-local query store state."""

from .audit_tables import create_tables as create_audit_tables
from .errors import WorkbenchUnavailableError


class QueryStoreStartup:
    def _take_legacy_frontier(self) -> str | None:
        if not self._retain_legacy or self._connection.execute(
            "SELECT count(*) FROM information_schema.tables WHERE "
            "table_catalog = current_database() "
            "AND ((table_schema = 'internal' AND table_name IN "
            "('legacy_frontier', 'reference')) "
            "OR (table_schema = 'main' AND table_name IN ('atoms', "
            "'scope_units')))"
        ).fetchone() != (4,):
            return None
        row = self._connection.execute(
            "SELECT fingerprint FROM internal.legacy_frontier"
        ).fetchone()
        self._connection.execute("DROP TABLE internal.legacy_frontier")
        return row[0] if row is not None else None

    def _clear_startup_projection(self) -> None:
        """Discard the projection and the prior process query cache."""
        try:
            if not self._native and self._legacy_frontier is None:
                self._connection.execute(
                    "DROP PROPERTY GRAPH IF EXISTS anechoic"
                )
                self._connection.execute(
                    "DROP SCHEMA IF EXISTS internal CASCADE"
                )
                self._connection.execute("DROP TABLE IF EXISTS main.atoms")
                self._connection.execute(
                    "DROP TABLE IF EXISTS main.scope_units"
                )
            self._connection.execute(
                "DROP SCHEMA IF EXISTS workbench_results CASCADE"
            )
            self._connection.execute(
                "DROP SCHEMA IF EXISTS lifecycle_private CASCADE"
            )
            self._connection.execute("DROP TABLE IF EXISTS main.change_log")
            self._connection.execute("DROP VIEW IF EXISTS main.query_log")
            for table in (
                "live_runs",
                "query_log_records",
                "runtime_diagnostics",
            ):
                self._connection.execute(f"DROP TABLE IF EXISTS main.{table}")
            self._create_startup_tables()
            create_audit_tables(self._connection)
        except Exception as exc:
            self._connection.close()
            raise WorkbenchUnavailableError(
                "query store initialization failed"
            ) from exc

    def _create_startup_tables(self):
        temporary = "" if self._database_path is not None else "TEMP "
        self._connection.execute("CREATE SCHEMA workbench_results")
        self._connection.execute(
            "CREATE TABLE main.change_log (observed_at TIMESTAMPTZ NOT NULL, "
            "operation VARCHAR NOT NULL, old_path VARCHAR, new_path VARCHAR)"
        )
        self._connection.execute(
            f"CREATE {temporary}TABLE live_runs (run_id VARCHAR, session_id "
            f"VARCHAR, tool VARCHAR, status VARCHAR)"
        )
        self._connection.execute(
            f"CREATE {temporary}TABLE query_log_records (log_id VARCHAR "
            f'PRIMARY KEY, "at" TIMESTAMPTZ, sql VARCHAR, '
            "outcome VARCHAR, error VARCHAR, row_count BIGINT, column_count "
            "BIGINT)"
        )
        self._connection.execute(
            f"CREATE {temporary}VIEW query_log AS SELECT * FROM "
            f"query_log_records "
            'WHERE "at" > current_timestamp - INTERVAL 48 HOURS'
        )
        self._connection.execute(
            f"CREATE {temporary}TABLE runtime_diagnostics (observed_at "
            f"TIMESTAMPTZ, name VARCHAR, outcome VARCHAR, "
            "returned_outcome VARCHAR, error_category VARCHAR, "
            "project_prefix VARCHAR, project_instance_id VARCHAR)"
        )
