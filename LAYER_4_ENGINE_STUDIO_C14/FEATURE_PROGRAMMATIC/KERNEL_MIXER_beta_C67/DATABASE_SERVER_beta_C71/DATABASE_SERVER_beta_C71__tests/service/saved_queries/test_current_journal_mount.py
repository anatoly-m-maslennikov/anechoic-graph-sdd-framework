"""Check that the Beta Journal bridge only exposes its bound Project Journal."""

import argparse
from contextlib import ExitStack, closing
from types import SimpleNamespace
from uuid import uuid7

import duckdb
import pytest

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_beta_C67.DATABASE_SERVER_beta_C71 import (
    database_server,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_beta_C67.DATABASE_SERVER_beta_C71.storage.journal.journal__shared import (
    _canonical_json_bytes,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.project_database__pub import (
    PROJECT_DATABASE,
)


@pytest.mark.parametrize("disk", [False, True])
def test_native_journal_mount_reads_only_the_durable_journal(tmp_path, disk):
    root = tmp_path.resolve()
    project = root / PROJECT_DATABASE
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

    args = SimpleNamespace(
        journal_storage="duckdb",
        project_root=root,
        journal_relative=None,
        database_path=str(root / "beta.duckdb") if disk else None,
        manifest_sha256="a" * 64,
        instance_id="beta-owner",
    )
    inbox = root / ".anechoic_runtime/iwe_console/journal-inbox"
    inbox.mkdir(parents=True)
    event = inbox / f"{uuid7()}.json"
    event.write_bytes(
        _canonical_json_bytes(
            {
                "author": "author",
                "local_date": "2026-12-02",
                "event": {"new": True},
            }
        )
    )
    with ExitStack() as resources:
        connection, sync, _ = database_server._open_sources(
            args, argparse.ArgumentParser(), resources
        )
        resources.enter_context(closing(connection))
        for table in ("ontology.applicable_model", "mrt.project_structure"):
            with pytest.raises(duckdb.CatalogException):
                connection.execute(f"SELECT * FROM journal_store.{table}")
        assert connection.execute(
            "SELECT record_id FROM journal_store.main.work_journal"
        ).fetchall() == [("old",)]
        sync()
        sync()
        assert not event.exists()
        for table in (
            "work_journal",
            "ops_work_journal",
            "journal_store.main.work_journal",
        ):
            assert connection.execute(
                f"SELECT record_id, position FROM {table} ORDER BY position"
            ).fetchall() == [("old", 1), (event.stem, 2)]

    with closing(duckdb.connect(str(project), read_only=True)) as reopened:
        assert reopened.execute(
            "SELECT record_id, position FROM main.work_journal ORDER BY position"
        ).fetchall() == [("old", 1), (event.stem, 2)]
