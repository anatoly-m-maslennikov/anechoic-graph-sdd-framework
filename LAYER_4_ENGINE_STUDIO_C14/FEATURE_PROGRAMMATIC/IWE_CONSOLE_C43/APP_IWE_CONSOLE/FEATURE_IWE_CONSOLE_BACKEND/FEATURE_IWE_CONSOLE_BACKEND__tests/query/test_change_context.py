"""Verify review evidence and candidate tests against existing projections."""

from unittest import TestCase

import duckdb
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.\
    query_templates import run_arguments  # fmt: skip


class ChangeContextTests(TestCase):
    def test_reports_caller_tests_exact_pins_and_missing_paths(self):
        db = duckdb.connect()
        self.addCleanup(db.close)
        db.execute("""
            CREATE TABLE import_nodes(node_key VARCHAR, kind VARCHAR, package_key VARCHAR, relative_path VARCHAR);
            INSERT INTO import_nodes VALUES
                ('m', 'module', 'p', 'src/main.py'), ('p', 'package', NULL, 'src'),
                ('c', 'module', 'cp', 'client/main.py'), ('t', 'package', NULL, 'client/__tests');
            CREATE TABLE import_edges(source_key VARCHAR, target_key VARCHAR, derived BOOLEAN);
            INSERT INTO import_edges VALUES ('c', 'm', false);
            CREATE TABLE module_imports(source_key VARCHAR, target_key VARCHAR, line BIGINT, resolution_status VARCHAR);
            INSERT INTO module_imports VALUES ('c', 'm', 7, 'internal'), ('c', 'm', 9, 'unresolved');
            CREATE TABLE tested_by_edges(source_key VARCHAR, target_key VARCHAR);
            INSERT INTO tested_by_edges VALUES ('cp', 't');
            CREATE TABLE implementation_rmedo(owner_path VARCHAR, atom_id VARCHAR, version INTEGER);
            INSERT INTO implementation_rmedo VALUES ('src', 'AN-S-2', 3), ('src', 'AN-S-2', 2);
            CREATE TABLE atoms(reference VARCHAR, "header.state.status" VARCHAR, relative_path VARCHAR, filename VARCHAR);
            INSERT INTO atoms VALUES ('AN-S-2', 'active', 'spec', 'manifest.md'), ('AN-S-2@2', 'archived', 'archive', 'manifest.md');
            CREATE TABLE native_references(reference VARCHAR, exact_ref VARCHAR);
            INSERT INTO native_references VALUES ('AN-S-2', 'AN-S-2@3'), ('AN-S-2@2', 'AN-S-2@2');
        """)
        request = run_arguments(
            {
                "template": "get_change_context",
                "paths": ["src/main.py", "removed.py", "spec/manifest.md"],
            }
        )
        found = db.execute(request["sql"]).fetchall()
        self.assertEqual(
            [
                ("no_active_binding", "removed.py", None, None, None),
                ("no_test_edge", "removed.py", None, None, None),
                ("path_not_indexed", "removed.py", None, None, None),
                (
                    "changed_spec",
                    "spec/manifest.md",
                    "spec/manifest.md",
                    "AN-S-2@3",
                    None,
                ),
                ("no_active_binding", "spec/manifest.md", None, None, None),
                ("no_test_edge", "spec/manifest.md", None, None, None),
                ("direct_import", "src/main.py", "client/main.py", None, 7),
                (
                    "spec_pin",
                    "src/main.py",
                    "spec/manifest.md",
                    "AN-S-2@3",
                    None,
                ),
                (
                    "test_candidate",
                    "src/main.py",
                    "client/__tests",
                    None,
                    None,
                ),
            ],
            found,
        )

    def test_refuses_paths_outside_the_project(self):
        for path in ("/outside", "src/../../outside"):
            with (
                self.subTest(path=path),
                self.assertRaisesRegex(ValueError, "relative"),
            ):
                run_arguments(
                    {"template": "get_change_context", "paths": [path]}
                )
