"""The DuckDB and DuckPGQ owner for disk-backed, paged Workbench queries."""

from __future__ import annotations

from hashlib import sha256
import sys
import threading
from pathlib import Path
from typing import Any


from .errors import WorkbenchUnavailableError
from .graph_store import register_graph
from .header_columns import HeaderSchema, HeaderSchemaState
from .content_schema import compile_content_schema
from .projection_delta import ProjectionSnapshot, snapshot
from .public_rows import insert_rows
from .query_admission import is_one_tokenized_read_query
from .query_schema import public_schema
from .query_projection import ProjectionPublication
from .query_lifecycle import QueryLifecycle
from .query_observability import QueryObservability
from .query_results import QueryResults, _Result
from .query_connection import _connect as _connect
from .query_connection import _validate_settings
from .query_store_startup import QueryStoreStartup


def _legacy_projection_fingerprint(projection: ProjectionSnapshot) -> str:
    graph = projection.graph
    return sha256(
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


class QueryStore(
    QueryStoreStartup,
    ProjectionPublication,
    QueryResults,
    QueryLifecycle,
    QueryObservability,
):
    """Serialize refresh and public queries over one DuckDB connection."""

    def __init__(
        self,
        *,
        extension_directory: Path | None = None,
        database_path: Path | None = None,
        result_ttl_seconds: int = 3600,
        schema_mode: int = 2,
        native: bool = False,
        inline_result_limit_kib: int = 4,
        journal_path: Path | None = None,
        journal_disk: bool = False,
        retain_legacy: bool = False,
    ) -> None:
        _validate_settings(
            result_ttl_seconds,
            schema_mode,
            inline_result_limit_kib,
            journal_disk,
            journal_path,
        )
        self._extension_directory = extension_directory
        self._database_path = database_path
        self._native = native
        self._result_ttl_seconds = result_ttl_seconds
        self._schema_mode = schema_mode
        self.inline_result_limit_bytes = inline_result_limit_kib * 1024
        self._lock = threading.RLock()
        self._journal_path = journal_path
        self._journal_disk = journal_disk
        self._connection = _connect(
            extension_directory, database_path, journal_path, journal_disk
        )
        self._initialize_state()
        self._retain_legacy = (
            retain_legacy and not native and database_path is not None
        )
        self._legacy_frontier = self._take_legacy_frontier()
        self._clear_startup_projection()
        self._initialize_projection()

    def _initialize_state(self):
        self._available = True
        self._initialized = False
        self._live_runs: tuple[tuple[str, ...], ...] = ()
        self._diagnostic_rows: tuple[tuple[str | None, ...], ...] = ()
        self._results: dict[str, _Result] = {}
        self._projection: ProjectionSnapshot | None = None
        self._header_state = HeaderSchemaState()
        self._header_schema = HeaderSchema(())
        self._content_schema = compile_content_schema([])
        self._schema_changed = False

    def _initialize_projection(self):
        if self._native or self._legacy_frontier is not None:
            self._initialized = bool(
                self._connection.execute(
                    "SELECT 1 FROM information_schema.tables "
                    "WHERE table_catalog = current_database() AND "
                    "table_schema = 'main' AND table_name = 'atoms'"
                ).fetchone()
            )
        else:
            self.replace([], [])

    def _replace_projection(
        self,
        atom_rows,
        scope_rows,
        relation_types,
        header_schema,
        content_schema,
        reuse,
    ):
        projection, legacy_reuse, reuse = self._legacy_reuse(
            atom_rows,
            scope_rows,
            relation_types,
            header_schema,
            content_schema,
            reuse,
        )
        if self._initialized and not reuse:
            self.mark_graph_registration_changed()
            self._connection.execute("DROP PROPERTY GRAPH IF EXISTS anechoic")
            self._connection.execute("DROP SCHEMA internal CASCADE")
            self._connection.execute("DROP TABLE main.atoms")
            self._connection.execute("DROP TABLE main.scope_units")
        projection = self._project_rows(
            projection,
            reuse,
            atom_rows,
            scope_rows,
            relation_types,
            header_schema,
            content_schema,
        )
        if legacy_reuse:
            self.mark_graph_registration_changed()
            self._connection.execute("DROP PROPERTY GRAPH IF EXISTS anechoic")
            register_graph(self._connection, projection.graph)
        return projection, reuse

    def _project_rows(
        self,
        projection,
        reuse,
        atom_rows,
        scope_rows,
        relation_types,
        header_schema,
        content_schema,
    ):
        public_rows = (
            None
            if reuse
            else insert_rows(
                self._connection,
                atom_rows,
                scope_rows,
                header_schema=header_schema,
                content_schema=content_schema,
                relation_types=relation_types,
            )
        )
        projection = projection or snapshot(
            atom_rows,
            scope_rows,
            relation_types,
            header_schema,
            content_schema,
            public_rows=public_rows,
        )
        return projection

    def _legacy_reuse(
        self,
        atom_rows,
        scope_rows,
        relation_types,
        header_schema,
        content_schema,
        reuse,
    ):
        projection = None
        legacy_reuse = False
        if self._legacy_frontier is not None:
            projection = snapshot(
                atom_rows,
                scope_rows,
                relation_types,
                header_schema,
                content_schema,
            )
            legacy_reuse = (
                self._initialized
                and _legacy_projection_fingerprint(projection)
                == self._legacy_frontier
            )
            self._legacy_frontier = None
            reuse = legacy_reuse
        return projection, legacy_reuse, reuse

    def mark_graph_registration_changed(self) -> None:
        """Mark DuckPGQ registration as potentially changed."""
        self._graph_registration_changed = True

    def _admit(self, sql: str) -> None:
        if not isinstance(sql, str):
            raise ValueError("SQL must be a string")
        import duckdb

        try:
            statements = self._connection.extract_statements(sql)
        except Exception:
            if is_one_tokenized_read_query(sql):
                return
            raise ValueError(
                "public SQL must contain one native read query"
            ) from None
        if (
            len(statements) != 1
            or statements[0].type is not duckdb.StatementType.SELECT
        ):
            raise ValueError(
                "public SQL must contain exactly one native SELECT statement"
            )

    def _verify_read_only(self, sql: str) -> None:
        """Use a read-only transaction to reject writable CTEs."""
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
                raise WorkbenchUnavailableError(
                    "query store unavailable; Workbench restart required"
                )
            result = public_schema(self._connection, self._header_schema)
            rows = self._connection.execute(
                "SELECT column_name, data_type FROM "
                "information_schema.columns "
                "WHERE table_catalog = current_database() AND table_schema "
                "= 'main' "
                "AND table_name = 'work_journal' ORDER BY ordinal_position"
            ).fetchall()
            if rows:
                result["tables"]["work_journal"] = [
                    {"name": name, "type": kind} for name, kind in rows
                ]
            return result

    def close(self, *, retain_projection: bool = True) -> None:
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
                        [_legacy_projection_fingerprint(self._projection)],
                    )
                except Exception as error:
                    print(
                        f"Workbench projection could not be retained: {error}",
                        file=sys.stderr,
                    )
            self._retain_legacy = False
            self._connection.close()
