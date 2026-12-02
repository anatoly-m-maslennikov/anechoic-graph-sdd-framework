"""Store admitted metric evidence and expose SQL analysis views."""

import json

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_beta_C67.DATABASE_SERVER_beta_C71.analysis_sql.projection_sql__shared import (
    _LARGEST,
    _PROFILES,
    _RATIOS,
)


def snapshot_sizes(snapshot):
    if "spec_sizes" not in snapshot:
        raise ValueError("Native snapshot has no Spec size evidence")
    return snapshot["spec_sizes"]


def _validate(rows, kind):
    result, seen = [], set()
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) != (
            6 if kind == "code" else 5
        ):
            raise ValueError(f"Invalid {kind} metric row")
        if kind == "code":
            unique = _validate_code(row)
        else:
            identity, full_bytes, full_lines, body_bytes, body_lines = row
            if (
                not isinstance(identity, str)
                or not identity
                or any(
                    type(value) is not int or value < 0 for value in row[1:]
                )
                or body_bytes > full_bytes
                or body_lines > full_lines
            ):
                raise ValueError("Invalid spec metric")
            unique = identity
        if unique in seen:
            raise ValueError(f"Duplicate {kind} metric identity")
        seen.add(unique)
        result.append(tuple(row))
    return result


def _validate_code(row):
    scope, key, identity, population, size, lines = row
    if (
        scope not in ("Component", "Package")
        or not isinstance(key, str)
        or not key
        or not isinstance(identity, str)
        or not identity
        or population
        not in (
            "implementation",
            "test_code",
            "test_assets",
            "unclassified",
        )
    ):
        raise ValueError("Invalid code metric identity or population")
    if (
        type(size) is not int
        or size < 0
        or (lines is not None and (type(lines) is not int or lines < 0))
    ):
        raise ValueError("Invalid code size")
    unique = (scope, key, identity)
    return unique


def prepare(connection):
    connection.execute(
        (
            "CREATE TABLE IF NOT EXISTS biz_architecture_code_metrics "
            "(scope_kind "
            "VARCHAR, scope_id VARCHAR, relative_path VARCHAR, population "
            "VARCHAR, bytes BIGINT, physical_lines BIGINT, PRIMARY KEY "
            "(scope_kind, scope_id, relative_path))"
        )
    )
    connection.execute(
        (
            "CREATE TABLE IF NOT EXISTS biz_architecture_spec_metrics "
            "(atom_ref "
            "VARCHAR PRIMARY KEY, full_bytes BIGINT, full_lines BIGINT, "
            "body_bytes BIGINT, body_lines BIGINT)"
        )
    )
    connection.execute(
        (
            "CREATE TABLE IF NOT EXISTS "
            "mrt_real_graph_package_spec_bindings "
            "(package_key VARCHAR, atom_ref VARCHAR, "
            "PRIMARY KEY (package_key, "
            "atom_ref))"
        )
    )
    connection.execute(_RATIOS)
    connection.execute(_LARGEST)
    connection.execute(_PROFILES)


def drop(connection):
    for view in (
        "biz_architecture_ratios",
        "biz_package_review_profiles",
        "biz_package_largest_files",
    ):
        connection.execute(f"DROP VIEW IF EXISTS {view}")
    for table in (
        "biz_architecture_code_metrics",
        "biz_architecture_spec_metrics",
        "mrt_real_graph_package_spec_bindings",
    ):
        connection.execute(f"DROP TABLE IF EXISTS {table}")


def _insert_rows(connection, table, rows, types):
    if rows:
        columns = ", ".join(f"unnest(?::{kind}[])" for kind in types)
        connection.execute(
            f"INSERT INTO {table} SELECT {columns}",
            [list(column) for column in zip(*rows, strict=False)],
        )


def replace_code(connection, rows):
    """Replace code evidence within the caller's transaction."""
    rows = _validate(rows, "code")
    connection.execute("DELETE FROM biz_architecture_code_metrics")
    _insert_rows(
        connection,
        "biz_architecture_code_metrics",
        rows,
        ("VARCHAR", "VARCHAR", "VARCHAR", "VARCHAR", "BIGINT", "BIGINT"),
    )


def replace_spec(connection, rows):
    """Replace spec evidence within the caller's transaction."""
    rows = _validate(rows, "spec")
    connection.execute("DELETE FROM biz_architecture_spec_metrics")
    _insert_rows(
        connection,
        "biz_architecture_spec_metrics",
        rows,
        ("VARCHAR", "BIGINT", "BIGINT", "BIGINT", "BIGINT"),
    )


def apply_spec_delta(connection, old_exact_refs, rows):
    """Replace only the admitted Atom sizes named by a native delta."""
    rows = _validate(rows, "spec")
    refs = list(old_exact_refs)
    if any(not isinstance(ref, str) or not ref for ref in refs) or len(
        set(refs)
    ) != len(refs):
        raise ValueError("Invalid or duplicate old exact reference")
    if not refs and not rows:
        return
    conflict = connection.execute(
        """SELECT EXISTS (
            SELECT 1 FROM biz_architecture_spec_metrics
            WHERE atom_ref IN (SELECT unnest(?::VARCHAR[]))
              AND atom_ref NOT IN (SELECT unnest(?::VARCHAR[]))
        )""",
        [[row[0] for row in rows], refs],
    ).fetchone()[0]
    if conflict:
        raise ValueError("Spec delta conflicts with an existing Atom")
    if refs:
        connection.execute(
            (
                "DELETE FROM biz_architecture_spec_metrics WHERE atom_ref IN "
                "(SELECT unnest(?::VARCHAR[]))"
            ),
            [refs],
        )
    _insert_rows(
        connection,
        "biz_architecture_spec_metrics",
        rows,
        ("VARCHAR", "BIGINT", "BIGINT", "BIGINT", "BIGINT"),
    )


def apply_staged_spec_delta(connection, old_exact_refs, rows):
    """Update staged Atom sizes in the transaction that admits the delta."""
    if not connection.execute(
        "SELECT 1 FROM information_schema.tables WHERE table_schema = 'main' "
        "AND table_name = 'ops_analysis_spec_inputs'"
    ).fetchone():
        return
    staged = connection.execute(
        "SELECT payload FROM ops_analysis_spec_inputs"
    ).fetchall()
    if not staged:
        return
    if len(staged) != 1:
        raise ValueError("Invalid staged Spec inputs")
    if rows is None:
        connection.execute("DELETE FROM ops_analysis_spec_inputs")
        return
    existing = {
        row[0]: row for row in _validate(json.loads(staged[0][0]), "spec")
    }
    for ref in old_exact_refs:
        existing.pop(ref, None)
    for row in _validate(rows, "spec"):
        if row[0] in existing:
            raise ValueError("Spec delta conflicts with staged Atom")
        existing[row[0]] = row
    connection.execute("DELETE FROM ops_analysis_spec_inputs")
    connection.execute(
        "INSERT INTO ops_analysis_spec_inputs VALUES (?)",
        [json.dumps(list(existing.values()), allow_nan=False)],
    )


def replace_bindings(connection, rows):
    """Replace graph-owned exact package-to-Atom bindings."""
    result, seen = [], set()
    for row in rows:
        if (
            not isinstance(row, (list, tuple))
            or len(row) != 2
            or any(not isinstance(value, str) or not value for value in row)
        ):
            raise ValueError("Invalid package binding")
        pair = tuple(row)
        if pair in seen:
            raise ValueError("Duplicate package binding")
        seen.add(pair)
        result.append(pair)
    connection.execute("DELETE FROM mrt_real_graph_package_spec_bindings")
    _insert_rows(
        connection,
        "mrt_real_graph_package_spec_bindings",
        result,
        ("VARCHAR", "VARCHAR"),
    )


def graph_basis(connection):
    """Read the committed generation and the exact Graph publication."""
    rows = connection.execute(
        "SELECT id, revision FROM ops_generation CROSS JOIN ops_graph_revision"
    ).fetchall()
    if len(rows) != 1:
        raise ValueError("Committed Graph basis is unavailable")
    return tuple(rows[0])


def analysis_current(connection, basis):
    exists = connection.execute(
        "SELECT 1 FROM information_schema.tables WHERE table_schema = 'main' "
        "AND table_name = 'ops_analysis_revision'"
    ).fetchone()
    return bool(
        exists
        and connection.execute(
            "SELECT 1 FROM ops_analysis_revision WHERE generation = ? AND graph_revision = ?",
            list(basis),
        ).fetchone()
    )


def publish_analysis(connection, basis, code, specs, bindings, state=None):
    """Publish analysis only if its Graph and generation are still current."""
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_beta_C67.DATABASE_SERVER_beta_C71.analysis_sql.query.table_names import (
        sync_query_views,
    )

    connection.execute("BEGIN TRANSACTION")
    try:
        if graph_basis(connection) != tuple(basis):
            raise ValueError("Analysis Graph basis changed")
        prepare(connection)
        replace_code(connection, code)
        replace_spec(connection, specs)
        replace_bindings(connection, bindings)
        if state is not None:
            from .. import realization_support__shared as validation

            types = (
                str,
                str,
                str,
                str,
                int,
                (str, type(None)),
                str,
                bool,
                str,
                str,
                (str, type(None)),
            )
            if not isinstance(state, list) or any(
                not isinstance(row, list)
                or len(row) != len(types)
                or any(
                    type(value)
                    not in (
                        allowed if isinstance(allowed, tuple) else (allowed,)
                    )
                    for value, allowed in zip(row, types, strict=False)
                )
                for row in state
            ):
                raise ValueError("Invalid state finding rows")
            nodes = {
                row[0]: row
                for row in connection.execute(
                    "SELECT * FROM mrt_real_graph_import_nodes"
                ).fetchall()
            }

            def reject_constant(value):
                raise ValueError(f"Invalid JSON constant: {value}")

            validation._validate_state(
                {"state_effect_findings": state},
                nodes,
                lambda inputs, events, violations, status, nodes: (
                    validation.state_json(
                        inputs,
                        events,
                        violations,
                        status,
                        nodes,
                        reject_constant,
                    )
                ),
            )
            connection.execute(
                "CREATE TABLE IF NOT EXISTS mrt_diag_state_effects (source_key VARCHAR NOT NULL, relative_path VARCHAR NOT NULL, language VARCHAR NOT NULL, action VARCHAR NOT NULL, line BIGINT NOT NULL, input JSON, status VARCHAR NOT NULL, dead_end BOOLEAN NOT NULL, events JSON NOT NULL, violations JSON NOT NULL, detail VARCHAR)"
            )
            connection.execute("DELETE FROM mrt_diag_state_effects")
            if state:
                connection.executemany(
                    "INSERT INTO mrt_diag_state_effects VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    state,
                )
            connection.execute(
                "CREATE TABLE IF NOT EXISTS ops_analysis_revision (generation VARCHAR, graph_revision VARCHAR)"
            )
            connection.execute("DELETE FROM ops_analysis_revision")
            connection.execute(
                "INSERT INTO ops_analysis_revision VALUES (?, ?)", list(basis)
            )
        sync_query_views(connection)
        connection.execute("COMMIT")
    except BaseException:
        connection.execute("ROLLBACK")
        raise
