"""Run the generated C211 and C217 transaction steps against disposable DuckDB."""

import duckdb

from stage_one_ddl import STAGE_ONE_OWNERS, definitions


def _execute(database, statement):
    return database.execute(statement["sql"], statement["params"]).fetchall()


def _capture(database, attempt, statements):
    database.execute(
        "INSERT INTO anechoic_loader.stg_ops_load_attempts VALUES (?, 'started', NULL, NULL, false)",
        [attempt],
    )
    database.execute("BEGIN")
    for statement in statements:
        _execute(database, statement)
    database.execute("COMMIT")


def _published(database, path, atom_id):
    database.execute(
        """
        INSERT INTO atom_processor.mrt_atoms
            ("Header.Carrier.File.Path", "Header.Identity.ID", "Header.Revision.version", "Header.Revision.status")
        VALUES (?, ?, 1, 'active')
    """,
        [path, atom_id],
    )


def _accept(database, path, *, unchanged=False, status="active"):
    database.execute(
        "INSERT INTO c217_attempts (path, id, version, unchanged) VALUES (?, 'AN-S-101', 1, ?)",
        [path, unchanged],
    )
    database.execute(
        """
        INSERT INTO c217_rows VALUES (?, {
            'Header.Carrier.File.Path': ?, 'Header.Identity.ID': 'AN-S-101',
            'Header.Revision.version': 1, 'Header.Revision.status': ?
        })
    """,
        [path, path, status],
    )


def _reject(database, path):
    database.execute(
        "INSERT INTO c217_attempts (path, code, message) VALUES (?, 'invalid_atom', 'Invalid Atom')",
        [path],
    )


def _remove(database, path):
    database.execute(
        'DELETE FROM atom_processor.mrt_atoms WHERE "Header.Carrier.File.Path" = ?',
        [path],
    )


def _readback(database):
    rows = database.execute(
        'SELECT "Header.Carrier.File.Path" FROM atom_processor.mrt_atoms ORDER BY 1'
    ).fetchall()
    issues = database.execute(
        "SELECT path, code FROM atom_processor.ops_parse_atom_issues ORDER BY 1, 2"
    ).fetchall()
    return {
        "rows": [path for (path,) in rows],
        "issues": [list(issue) for issue in issues],
    }


def _prepare_database(
    database,
    receipt,
    coverage,
    fixed,
    hash_view,
    mode,
    installed,
    newer,
    before_transaction,
):
    for schema in STAGE_ONE_OWNERS:
        database.execute(f"CREATE SCHEMA {schema}")
    for _, _, _, sql in fixed:
        database.execute(sql)
    basis = "extended" if mode == "replace" else "canonical"
    database.execute(
        "INSERT INTO canon.mrt_model VALUES (?, '{}'::JSON)", [basis]
    )
    database.execute(
        "INSERT INTO canon.mrt_resolved_templates VALUES ('Decision', ?, '{}'::JSON)",
        [basis],
    )
    _capture(database, "first", coverage["capture"])
    if newer:
        _capture(database, "second", coverage["newer_capture"])
    previous_rows = None
    previous_columns = None
    if mode != "install":
        database.execute(receipt["canonical_ddl"])
        database.execute(hash_view[3])
        for index, path in enumerate(installed, 101):
            _published(database, path, f"AN-S-{index}")
        previous_rows = database.execute(
            "SELECT * FROM atom_processor.mrt_atoms ORDER BY ALL"
        ).fetchall()
        previous_columns = database.execute(
            "DESCRIBE atom_processor.mrt_atoms"
        ).fetchall()
    previous_issues = database.execute(
        "SELECT * FROM atom_processor.ops_parse_atom_issues ORDER BY ALL"
    ).fetchall()
    if before_transaction is not None:
        before_transaction(database)
    return previous_rows, previous_columns, previous_issues


def _assert_rollback(database, name, previous):
    previous_rows, previous_columns, previous_issues = previous
    assert (
        database.execute(
            "SELECT * FROM atom_processor.ops_parse_atom_issues ORDER BY ALL"
        ).fetchall()
        == previous_issues
    ), name
    if previous_rows is not None:
        assert (
            database.execute(
                "SELECT * FROM atom_processor.mrt_atoms ORDER BY ALL"
            ).fetchall()
            == previous_rows
        ), name
        assert (
            database.execute("DESCRIBE atom_processor.mrt_atoms").fetchall()
            == previous_columns
        ), name
    else:
        assert not database.execute(
            "SELECT 1 FROM duckdb_tables() WHERE schema_name = 'atom_processor' AND table_name = 'mrt_atoms'"
        ).fetchall(), name


def _check_transaction(
    database, coverage, name, mode, prepare, previous, expected, refusal
):
    statements = coverage[mode]
    marker = coverage["preparation_sql"]
    assert sum(step["sql"] == marker for step in statements) == 1, name
    database.execute("BEGIN")
    try:
        for step in statements:
            if step["sql"] == marker:
                prepare(database)
            else:
                _execute(database, step)
    except duckdb.Error as error:
        database.execute("ROLLBACK")
        if refusal is None or refusal not in str(error):
            raise
        _assert_rollback(database, name, previous)
        return {"refused": refusal}
    if refusal is not None:
        database.execute("ROLLBACK")
        raise AssertionError(
            f"{name}: omitted or invalid projection would commit"
        )
    database.execute("COMMIT")
    observed = _readback(database)
    assert observed == expected, (name, observed)
    if mode == "replace":
        assert database.execute(
            "SELECT 1 FROM duckdb_columns() WHERE schema_name = 'atom_processor' "
            "AND table_name = 'mrt_atoms' AND column_name = 'Content.Reviewer note'"
        ).fetchall() == [(1,)], name
    return observed


def check_projection(receipt, project):
    """Verify projection outcomes and native abort against the emitted SQL plan."""
    coverage = receipt["coverage"]
    fixed = sorted(definitions(project))
    (hash_view,) = definitions(project, projection=True)
    a, b, removed = "atoms/a.md", "atoms/b.md", "atoms/removed.md"
    results = {}

    def run(
        name,
        mode,
        prepare,
        *,
        installed=(),
        newer=False,
        expected=None,
        refusal=None,
        before_transaction=None,
    ):
        with duckdb.connect(
            ":memory:",
            config={
                "autoload_known_extensions": "false",
                "autoinstall_known_extensions": "false",
            },
        ) as database:
            previous = _prepare_database(
                database,
                receipt,
                coverage,
                fixed,
                hash_view,
                mode,
                installed,
                newer,
                before_transaction,
            )
            results[name] = _check_transaction(
                database,
                coverage,
                name,
                mode,
                prepare,
                previous,
                expected,
                refusal,
            )

    def one_row_one_issue(database):
        _accept(database, a)
        _reject(database, b)

    def retained_snapshot(database):
        staged = database.execute("""
            SELECT filepath, json_extract_string(content, '$.Summary')
            FROM c217_staged_atoms ORDER BY filepath
        """).fetchall()
        assert staged == [(a, "Original"), (b, "Other")], staged
        one_row_one_issue(database)

    def invalidate(database):
        _remove(database, a)
        _reject(database, a)

    def unchanged_with_removal(database):
        _accept(database, a, unchanged=True)
        _remove(database, removed)

    def mismatched_identity(database):
        _accept(database, a)
        _reject(database, b)
        database.execute(
            "UPDATE c217_attempts SET id = 'AN-S-999' WHERE path = ?", [a]
        )

    def foreign_outcome(database):
        one_row_one_issue(database)
        _reject(database, removed)

    def release_generation(database):
        database.execute(
            "UPDATE anechoic_loader.stg_ops_load_attempts SET retained = false WHERE attempt_id = 'first'"
        )

    def foreign_templates(database):
        database.execute(
            "INSERT INTO canon.mrt_resolved_templates VALUES ('Other', 'foreign', '{}'::JSON)"
        )

    one_outcome_each = {"rows": [a], "issues": [[b, "invalid_atom"]]}
    no_outcome = "Staged Atom has no projection outcome"
    run(
        "initial: missing all outcomes",
        "install",
        lambda _: None,
        refusal=no_outcome,
    )
    run(
        "initial: missing one outcome",
        "install",
        lambda db: _accept(db, a),
        refusal=no_outcome,
    )
    run(
        "initial: retained generation",
        "install",
        retained_snapshot,
        newer=True,
        expected=one_outcome_each,
    )
    run(
        "replace: extended Model on retained generation",
        "replace",
        retained_snapshot,
        newer=True,
        expected=one_outcome_each,
    )
    run(
        "replace: missing outcomes keep the old layout",
        "replace",
        lambda _: None,
        installed=(a,),
        newer=True,
        refusal=no_outcome,
    )
    run(
        "replace: mixed Template bases",
        "replace",
        retained_snapshot,
        installed=(a,),
        newer=True,
        before_transaction=foreign_templates,
        refusal="Atom projection Model basis is no longer published",
    )
    run(
        "replace: released generation with newer capture",
        "replace",
        one_row_one_issue,
        installed=(a,),
        newer=True,
        before_transaction=release_generation,
        refusal="Exact staged generation is unavailable",
    )
    run(
        "initial: admitted row has the wrong ID",
        "install",
        mismatched_identity,
        refusal="Admitted Atom did not publish",
    )
    run(
        "initial: result has no staged source",
        "install",
        foreign_outcome,
        refusal="Atom projection outcome has no staged source",
    )
    run(
        "reconcile: missing outcome rolls back writes",
        "reconcile",
        lambda db: _remove(db, a),
        installed=(a,),
        refusal=no_outcome,
    )
    run(
        "affected: unchanged and removed",
        "affected",
        unchanged_with_removal,
        installed=(a, removed),
        expected={"rows": [a], "issues": []},
    )
    run(
        "affected: false unchanged",
        "affected",
        lambda db: _accept(db, a, unchanged=True, status="draft"),
        installed=(a,),
        refusal="Unchanged Atom has no matching published row",
    )
    run(
        "affected: missing removal",
        "affected",
        lambda db: _accept(db, a, unchanged=True),
        installed=(a, removed),
        refusal="Removed Atom still has a published row",
    )
    run(
        "affected: stale rejected row",
        "affected",
        lambda db: _reject(db, a),
        installed=(a,),
        refusal="Rejected Atom still has a published row",
    )
    run(
        "affected: rejected row retired",
        "affected",
        invalidate,
        installed=(a,),
        expected={"rows": [], "issues": [[a, "invalid_atom"]]},
    )
    return results
