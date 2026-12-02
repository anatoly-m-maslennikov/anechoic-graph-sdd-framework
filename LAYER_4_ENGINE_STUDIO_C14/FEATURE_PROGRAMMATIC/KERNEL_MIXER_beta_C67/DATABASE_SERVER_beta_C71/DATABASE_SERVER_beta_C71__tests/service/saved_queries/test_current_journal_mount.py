"""Check that the Beta Journal bridge only exposes its bound Project Journal."""

import json
from contextlib import closing
from uuid import uuid7

import duckdb
import pytest

from ..._database_fixture import _generation, _query, _server


@pytest.mark.parametrize("disk", [False, True])
def test_native_journal_mount_reads_only_the_durable_journal(tmp_path, disk):
    root = tmp_path.resolve()
    project = root / ".anechoic_runtime/db/project.duckdb"
    project.parent.mkdir(parents=True)
    with closing(duckdb.connect(str(project))) as old:
        old.execute(
            "CREATE SCHEMA ontology; CREATE SCHEMA mrt; "
            "CREATE TABLE ontology.applicable_model AS SELECT 'prior' AS instance_id; "
            "CREATE TABLE mrt.project_structure AS SELECT 'foreign' AS component_id"
        )
        old.execute(
            "CREATE TABLE main.work_journal (record_id VARCHAR PRIMARY KEY, "
            "position BIGINT NOT NULL, author VARCHAR NOT NULL, "
            "local_date VARCHAR NOT NULL, event JSON NOT NULL)"
        )
        old.execute(
            "INSERT INTO main.work_journal VALUES ('old', 1, 'author', '2026-12-02', '{}')"
        )

    inbox = root / ".anechoic_runtime/iwe_console/journal-inbox"
    inbox.mkdir(parents=True)
    event = inbox / f"{uuid7()}.json"
    event.write_text(
        json.dumps(
            {
                "author": "author",
                "local_date": "2026-12-02",
                "event": {"new": True},
            },
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    with _server(
        root / "beta.duckdb" if disk else None,
        "--project-root",
        str(root),
        "--journal-storage",
        "duckdb",
    ) as client:
        assert client.put("/generation", json=_generation()).status_code == 200
        for table in ("ontology.applicable_model", "mrt.project_structure"):
            response = _query(client, f"SELECT * FROM journal_store.{table}")
            assert response.status_code == 400, response.text
        for table in (
            "work_journal",
            "ops_work_journal",
            "journal_store.main.work_journal",
        ):
            response = _query(
                client,
                f"SELECT record_id, position FROM {table} ORDER BY position",
            )
            assert response.json()["result"]["rows"] == [
                ["old", 1],
                [event.stem, 2],
            ]
        assert not event.exists()

    with closing(duckdb.connect(str(project), read_only=True)) as reopened:
        assert reopened.execute(
            "SELECT record_id, position FROM main.work_journal ORDER BY position"
        ).fetchall() == [("old", 1), (event.stem, 2)]
