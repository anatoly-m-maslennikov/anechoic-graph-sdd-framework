"""Query admission, validation, reporting and shutdown."""

from __future__ import annotations

from typing import Any

from . import query_store as runtime
from .sql_read import admit_sql_read


class QueryStoreAccess:
    def _admit(self, sql: str) -> None:
        admit_sql_read(self._connection, sql)

    def _verify_read_only(self, sql: str) -> None:
        """Use read-only planning to reject writable CTEs."""
        self._connection.execute("BEGIN TRANSACTION READ ONLY")
        try:
            self._connection.execute(f"EXPLAIN {sql}").fetchall()
        finally:
            self._connection.execute("COMMIT")

    @staticmethod
    def _page_size(value: int) -> int:
        if type(value) is not int or not 1 <= value <= 1000:
            raise ValueError("page_size must be an integer from 1 to 1000")
        return value

    @staticmethod
    def _offset(value: int) -> int:
        if type(value) is not int or value < 0:
            raise ValueError("offset must be a non-negative integer")
        return value

    @staticmethod
    def _preview(value: int | None) -> int | None:
        if value is None:
            return None
        if type(value) is not int or value < 0:
            raise ValueError("preview must be a non-negative integer")
        return value

    def schema(self) -> dict[str, dict[str, list[dict[str, Any]]]]:
        with self._lock:
            if not self._available:
                raise runtime.WorkbenchUnavailableError(
                    "query store unavailable; Workbench restart required"
                )
            result = runtime.public_schema(
                self._connection, self._header_schema
            )
            journals = self._connection.execute(
                "SELECT table_schema FROM information_schema.tables "
                "WHERE table_catalog = current_database() "
                "AND table_schema IN ('main', 'ops') "
                "AND table_name = 'work_journal' "
                "AND EXISTS (SELECT 1 FROM information_schema.tables "
                "WHERE table_catalog IN (current_database(), 'journal_store') "
                "AND table_schema = 'main' AND table_name = 'work_journal' "
                "AND table_type = 'BASE TABLE')"
            ).fetchall()
            for (schema,) in journals:
                rows = self._connection.execute(
                    f"DESCRIBE SELECT * FROM {schema}.work_journal"
                ).fetchall()
                key = (
                    "work_journal" if schema == "main" else "ops.work_journal"
                )
                result["tables"][key] = [
                    {"name": name, "type": kind} for name, kind, *_ in rows
                ]
            return result

    def close(
        self,
        *,
        retain_projection: bool = True,
        finalize_generation: bool = False,
    ) -> None:
        with self._lock:
            if (
                self._retain_legacy
                and retain_projection
                and self._available
                and self._projection is not None
            ):
                try:
                    self._connection.execute(
                        "CREATE TABLE internal.legacy_frontier AS SELECT "
                        "?::VARCHAR AS fingerprint",
                        [
                            runtime._legacy_projection_fingerprint(
                                self._projection
                            )
                        ],
                    )
                except Exception as error:
                    print(
                        f"Workbench projection could not be retained: {error}",
                        file=runtime.sys.stderr,
                    )
            self._retain_legacy = False
            try:
                if finalize_generation:
                    try:
                        if self._result_sessions is not None:
                            self._result_sessions.close()
                        if self._journal_source is not None:
                            self._snapshot_generation_journal()
                    finally:
                        self._connection.close()
                else:
                    if self._result_sessions is not None:
                        self._result_sessions.close()
                    self._connection.close()
            finally:
                if self._journal_source is not None:
                    self._journal_source.close()

    def _snapshot_generation_journal(self) -> None:
        """Replace the attached journal mirror with a closed generation snapshot."""
        connection = self._connection
        connection.execute("BEGIN TRANSACTION")
        try:
            connection.execute(
                "CREATE TEMP TABLE generation_journal_snapshot AS "
                "SELECT record_id, position, author, local_date, event "
                "FROM journal_store.main.work_journal"
            )
            connection.execute("DROP VIEW ops.work_journal")
            connection.execute("DROP VIEW main.work_journal")
            connection.execute(
                "CREATE TABLE main.work_journal (record_id VARCHAR PRIMARY KEY, "
                "position BIGINT NOT NULL, author VARCHAR NOT NULL, "
                "local_date VARCHAR NOT NULL, event JSON NOT NULL)"
            )
            connection.execute(
                "INSERT INTO main.work_journal SELECT * FROM generation_journal_snapshot"
            )
            connection.execute(
                "CREATE VIEW ops.work_journal AS SELECT * FROM main.work_journal"
            )
            connection.execute("DROP TABLE generation_journal_snapshot")
            connection.execute("COMMIT")
        except BaseException:
            connection.execute("ROLLBACK")
            raise


def _initialize_connection(
    connection, database_path, journal_path, journal_disk, readers=None
):
    try:
        connection.execute("LOAD duckpgq")
        connection.execute("SET active_grammar_extensions = ['duckpgq']")
    except Exception as exc:
        connection.close()
        raise runtime.WorkbenchUnavailableError(
            "DuckPGQ runtime initialization failed"
        ) from exc
    try:
        journal_source = runtime.initialize_journal(
            connection, database_path, journal_path, journal_disk
        )
    except Exception as exc:
        connection.close()
        raise runtime.WorkbenchUnavailableError(
            f"Work Journal database initialization failed: {exc}"
        ) from exc
    try:
        runtime.attach_framework(connection)
    except Exception as exc:
        connection.close()
        if journal_source is not None:
            journal_source.close()
        raise runtime.WorkbenchUnavailableError(
            f"Framework database initialization failed: {exc}"
        ) from exc
    try:
        if readers is not None:
            for _ in range(2):
                reader = connection.cursor()
                readers.append(reader)
                reader.execute("SET active_grammar_extensions = ['duckpgq']")
        connection.execute("SET enable_external_access = false")
        connection.execute("SET autoinstall_known_extensions = false")
        connection.execute("SET autoload_known_extensions = false")
        connection.execute("SET lock_configuration = true")
    except Exception as exc:
        for reader in readers or ():
            reader.close()
        connection.close()
        if journal_source is not None:
            journal_source.close()
        raise runtime.WorkbenchUnavailableError(
            "DuckPGQ runtime initialization failed"
        ) from exc
    return journal_source


def _legacy_projection_fingerprint(
    projection: runtime.ProjectionSnapshot,
) -> str:
    graph = projection.graph
    return runtime.sha256(
        repr(
            (
                1,
                projection.header_schema.shape,
                projection.content_schema.shape,
                sorted(
                    (key, row["hash"]) for key, row in projection.atoms.items()
                ),
                sorted(
                    (key, row["hash"])
                    for key, row in projection.scopes.items()
                ),
                sorted(graph.references),
                sorted(
                    (name, sorted(edges))
                    for name, edges in graph.edges.items()
                ),
            )
        ).encode()
    ).hexdigest()


def _create_runtime_tables(self):
    connection = self._connection
    connection.execute("CREATE SCHEMA workbench_results")
    connection.execute("CREATE SCHEMA IF NOT EXISTS ops")
    legacy = dict(
        connection.execute(
            "SELECT table_name, table_type FROM information_schema.tables "
            "WHERE table_catalog = current_database() AND table_schema = 'main'"
        ).fetchall()
    )
    for alias, name, columns in (
        (
            "change_log",
            "change_log",
            "observed_at TIMESTAMPTZ NOT NULL, operation VARCHAR NOT NULL, "
            "old_path VARCHAR, new_path VARCHAR",
        ),
        (
            "live_runs",
            "live_runs",
            "run_id VARCHAR, session_id VARCHAR, tool VARCHAR, status VARCHAR",
        ),
        (
            "query_log_records",
            "query_log_records",
            'log_id VARCHAR PRIMARY KEY, "at" TIMESTAMPTZ, sql VARCHAR, '
            "outcome VARCHAR, error VARCHAR, row_count BIGINT, column_count BIGINT",
        ),
        (
            "runtime_diagnostics",
            "runtime_observations",
            "observed_at TIMESTAMPTZ, name VARCHAR, outcome VARCHAR, "
            "returned_outcome VARCHAR, error_category VARCHAR, project_prefix "
            "VARCHAR, project_instance_id VARCHAR",
        ),
    ):
        if legacy.get(alias) == "BASE TABLE":
            connection.execute(f"DROP TABLE main.{alias}")
        connection.execute(f"CREATE OR REPLACE TABLE ops.{name} ({columns})")
        connection.execute(
            f"CREATE OR REPLACE VIEW main.{alias} AS SELECT * FROM ops.{name}"
        )
    connection.execute(
        "CREATE OR REPLACE VIEW ops.query_log AS SELECT * FROM ops.query_log_records "
        'WHERE "at" > current_timestamp - INTERVAL 48 HOURS'
    )
    connection.execute(
        "CREATE OR REPLACE VIEW main.query_log AS SELECT * FROM ops.query_log"
    )
    runtime.create_audit_tables(connection)
