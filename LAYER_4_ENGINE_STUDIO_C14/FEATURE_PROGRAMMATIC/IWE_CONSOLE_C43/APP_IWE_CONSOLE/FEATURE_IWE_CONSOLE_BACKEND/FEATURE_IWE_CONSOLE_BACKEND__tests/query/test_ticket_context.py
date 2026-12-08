"""Verify the Ticket working set against exact Spec Pins and test edges."""

from unittest import TestCase

import duckdb
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.\
    query_templates import run_arguments  # fmt: skip


class TicketContextTests(TestCase):
    def test_nested_ticket_reports_owner_exact_bindings_and_tests(self):
        db = duckdb.connect()
        self.addCleanup(db.close)
        db.execute("""
            CREATE SCHEMA mrt;
            CREATE TABLE atoms(reference VARCHAR, relative_path VARCHAR, filename VARCHAR,
                "header.state.status" VARCHAR, "header.state.version" INTEGER);
            INSERT INTO atoms VALUES ('AN-T-1', 'tickets', 'task.md', 'active', 2),
                ('AN-S-2', 'spec', 'manifest.md', 'active', 3),
                ('AN-S-3', 'spec', 'solution.md', 'active', 1),
                ('AN-S-4', 'spec', 'previous.md', 'archived', 1);
            CREATE TABLE native_references(reference VARCHAR, stable_ref VARCHAR, exact_ref VARCHAR);
            INSERT INTO native_references VALUES ('AN-T-1', 'AN-T-1', 'AN-T-1@2'),
                ('AN-S-2', 'AN-S-2', 'AN-S-2@3'), ('AN-S-3', 'AN-S-3', 'AN-S-3@1'),
                ('AN-S-4', NULL, 'AN-S-4@1');
            CREATE TABLE relations(source_kind VARCHAR, source_ref VARCHAR, target_kind VARCHAR,
                target_ref VARCHAR, relation_type VARCHAR, derived BOOLEAN);
            INSERT INTO relations VALUES ('Atom', 'AN-T-1', 'Atom', 'AN-T-2', 'IS_CONTAINED_BY', false),
                ('Atom', 'AN-T-2', 'Component', 'C3', 'IS_CONTAINED_BY', false),
                ('Atom', 'AN-S-3', 'Component', 'C3', 'IS_CONTAINED_BY', false),
                ('Atom', 'AN-S-4', 'Component', 'C3', 'IS_CONTAINED_BY', false);
            CREATE TABLE components(component_id VARCHAR, manifest_ref VARCHAR, manifest_path VARCHAR);
            INSERT INTO components VALUES ('C3', 'AN-S-2@3', 'spec/manifest.md');
            CREATE TABLE mrt.boundary_declarations(owner_kind VARCHAR, owner_id VARCHAR,
                spec_ref VARCHAR, relative_path VARCHAR, io JSON);
            INSERT INTO mrt.boundary_declarations VALUES ('Component', 'C3', 'AN-S-2@3',
                'source', '{"server":{"read":{"path":"source/main.py"}}}');
            CREATE TABLE implementation_rmedo(atom_id VARCHAR, version INTEGER, owner_path VARCHAR, entry_kind VARCHAR);
            INSERT INTO implementation_rmedo VALUES ('AN-S-2', 3, 'source/main.py', 'implements'),
                ('AN-S-2', 2, 'old.py', 'implements');
            CREATE TABLE import_nodes(node_key VARCHAR, package_key VARCHAR, relative_path VARCHAR);
            INSERT INTO import_nodes VALUES ('module:code', 'package:source', 'source/main.py'),
                ('package:test', NULL, 'source/__tests');
            CREATE TABLE tested_by_edges(source_key VARCHAR, target_key VARCHAR);
            INSERT INTO tested_by_edges VALUES ('package:source', 'package:test');
        """)
        request = run_arguments(
            {"template": "get_ticket_context", "reference": "AN-T-1"}
        )
        self.assertEqual(20, request["page_size"])
        self.assertEqual("inline", request["result_delivery"])
        found = db.execute(request["sql"]).fetchall()
        self.assertEqual(
            [
                ("ticket", None, "AN-T-1@2", "tickets/task.md", "active"),
                ("component", "C3", "AN-S-2@3", "spec/manifest.md", None),
                ("endpoint", "C3", "AN-S-2@3", "source/main.py", "read"),
                (
                    "implementation",
                    "C3",
                    "AN-S-2@3",
                    "source/main.py",
                    "implements",
                ),
                ("test", "C3", "AN-S-2@3", "source/__tests", None),
                ("spec", "C3", "AN-S-2@3", "spec/manifest.md", "bound"),
                ("spec", "C3", "AN-S-3@1", "spec/solution.md", "no_binding"),
            ],
            found,
        )

    def test_refuses_other_atom_families(self):
        with self.assertRaisesRegex(ValueError, "Ticket ID"):
            run_arguments(
                {"template": "get_ticket_context", "reference": "AN-S-2"}
            )
