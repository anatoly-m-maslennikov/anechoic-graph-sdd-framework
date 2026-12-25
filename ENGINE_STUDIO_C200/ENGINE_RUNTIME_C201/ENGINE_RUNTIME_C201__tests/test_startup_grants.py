"""Verify the fixed C201 startup grant roster before wiring the launcher."""

import json
from pathlib import Path
from stat import S_IMODE
from tempfile import TemporaryDirectory
from unittest import TestCase
from uuid import uuid4

from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic__shared import (
    Scope,
)
from ..startup_grants import issue_startup_grants


class StartupGrantTests(TestCase):
    def test_issued_roster_binds_each_operation_to_its_owner_and_project(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            scope = Scope("test-project", "studio", str(uuid4()))
            database = root / "project.duckdb"
            issued = issue_startup_grants(root, database, scope)
            document = json.loads(issued.file.read_text(encoding="utf-8"))
            self.assertEqual(S_IMODE(issued.file.stat().st_mode), 0o600)
            self.assertEqual(
                document["server_instance"], issued.server_instance
            )
            self.assertEqual(len(document["create_database"]), 1)
            self.assertEqual(
                document["create_database"][0]["original_component"], "C201"
            )
            self.assertEqual(
                document["create_database"][0]["path"], str(database)
            )
            opening = {
                row["authority_ref"]: row for row in document["open_database"]
            }
            self.assertEqual(len(opening), 4)
            queries = document["execute_query"]
            self.assertEqual(
                {
                    (
                        r["original_component"],
                        r["operation"],
                        r.get("internal_batch", False),
                    )
                    for r in queries
                },
                {
                    ("C211", "prepare_schema", True),
                    ("C211", "load_anechoic", True),
                    ("C211", "load_anechoic", False),
                    ("C213", "prepare_schema", True),
                    ("C213", "bootstrap_model", True),
                    ("C217", "prepare_schema", True),
                    ("C217", "publish_atoms_and_relations", True),
                    ("C217", "read_sql", False),
                },
            )
            for row in queries:
                opened = opening[row["open_authority_ref"]]
                self.assertEqual(opened["path"], str(database))
                for key in (
                    "caller",
                    "bearer",
                    "project",
                    "runtime",
                    "instance_id",
                    "original_component",
                    "mode",
                    "storage_id",
                ):
                    self.assertEqual(opened[key], row[key], key)
                self.assertEqual(row["instance_id"], scope.instance_id)
                self.assertEqual(row["bearer"], issued.adapter_bearer)
                self.assertNotIn("path", row)
            self.assertNotEqual(issued.runtime_token, issued.adapter_bearer)
            self.assertNotIn(issued.adapter_bearer, repr(issued))
            self.assertNotIn(issued.runtime_token, repr(issued))
