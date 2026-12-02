"""Check filename-only Archive allocation through the admitted storage entry."""

from contextlib import closing
from os import environ
from pathlib import Path

import duckdb

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.query_store import QueryStore


def test_archive_allocation_retains_aliases_on_reopen(tmp_path):
    database = tmp_path / "project.duckdb"
    with closing(duckdb.connect(str(database))) as old:
        old.execute(
            "CREATE TABLE main.archive_version_max (atom_id VARCHAR, max_version VARCHAR)"
        )
        old.execute(
            "INSERT INTO main.archive_version_max VALUES ('AN-T-7', '12'); "
            "CREATE TABLE main.archive_role_max (role_marker VARCHAR, max_id_number VARCHAR); "
            "INSERT INTO main.archive_role_max VALUES ('T', '7')"
        )

    extensions = Path(
        environ.get(
            "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
            Path.cwd() / ".anechoic_tmp/workbench/extensions",
        )
    )
    with closing(
        QueryStore(extension_directory=extensions, database_path=database)
    ) as reopened:
        for schema in ("main", "int"):
            assert reopened.run(f"SELECT * FROM {schema}.archive_version_max")[
                "rows"
            ] == [["AN-T-7", "12"]]
            assert reopened.run(f"SELECT * FROM {schema}.archive_role_max")[
                "rows"
            ] == [["T", "7"]]
            assert reopened.run(
                f"SELECT * FROM {schema}.atom_version_max WHERE atom_id = 'AN-T-7'"
            )["rows"] == [["AN-T-7", "12"]]
