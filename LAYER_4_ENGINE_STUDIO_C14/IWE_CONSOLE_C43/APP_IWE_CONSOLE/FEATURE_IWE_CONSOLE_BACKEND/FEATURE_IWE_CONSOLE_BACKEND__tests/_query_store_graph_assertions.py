"""Graph assertions for Query Store tests."""

import json


PUBLIC_ROWS = [
    [
        ".",
        "A.md",
        "A",
        {
            "CONTAINS": [
                {
                    "kind": "Atom",
                    "reference": "B",
                    "derived": False,
                }
            ]
        },
    ],
    [
        ".",
        "B.md",
        "B",
        {
            "CONTAINS": [
                {
                    "kind": "Atom",
                    "reference": "A",
                    "derived": True,
                },
                {
                    "kind": "Atom",
                    "reference": "C",
                    "derived": False,
                },
            ],
            "DRAFT_LINK": [
                {
                    "kind": "Atom",
                    "reference": "A@2-draft",
                    "derived": False,
                }
            ],
        },
    ],
]


class GraphAssertions:
    def _assert_graph_direct(self):
        direct = self.store.run(
            "FROM GRAPH_TABLE (anechoic "
            "MATCH (a:Reference)-[e:CONTAINS]->(b:Reference) "
            "COLUMNS (a.kind AS source_kind, a.ref AS source_ref, "
            "b.kind AS target_kind, b.ref AS target_ref, "
            "e.relation_type AS relation_type, e.derived AS derived)) "
            "ORDER BY source_ref, target_ref, derived"
        )["rows"]
        self.assertEqual(
            [
                ["Atom", "A", "Atom", "B", "CONTAINS", False],
                ["Atom", "B", "Atom", "A", "CONTAINS", True],
                ["Atom", "B", "Atom", "C", "CONTAINS", False],
                ["Atom", "C", "Atom", "A", "CONTAINS", False],
            ],
            direct,
        )

    def _assert_graph_public_rows(self):
        public_rows = self.store.run(
            'SELECT "relative_path", filename, reference, "header.relations" '
            "FROM atoms "
            "WHERE reference IN ('A', 'B') ORDER BY reference"
        )["rows"]
        self.assertEqual(
            PUBLIC_ROWS,
            [
                [path, filename, reference, json.loads(relations)]
                for path, filename, reference, relations in public_rows
            ],
        )
        self.assertEqual(
            {},
            json.loads(
                self.store.run(
                    (
                        'SELECT "header.relations" FROM atoms WHERE '
                        "reference = "
                        "'A@2-draft'"
                    )
                )["rows"][0][0]
            ),
        )
        self.assertEqual(
            {"OWNS": [{"kind": "Atom", "reference": "A", "derived": False}]},
            json.loads(
                self.store.run(
                    "SELECT relations FROM scope_units WHERE name = 'A'"
                )["rows"][0][0]
            ),
        )

    def _assert_graph_hash_stability(self, atoms, scopes):
        mapping_hashes = self.store.run(
            "SELECT * FROM GRAPH_TABLE (anechoic "
            "MATCH (a:Reference)-[e:CONTAINS]->(b:Reference) "
            "COLUMNS (a.hash AS source_hash, b.hash AS target_hash, e.hash "
            "AS edge_hash, "
            "a.ref AS source_ref, b.ref AS target_ref)) "
            "WHERE source_ref = 'A' AND target_ref = 'B'"
        )["rows"]
        self.assertEqual(
            [
                [
                    self.mapping_hash({"kind": "Atom", "ref": "A"}),
                    self.mapping_hash({"kind": "Atom", "ref": "B"}),
                    self.mapping_hash(self.edge("Atom", "A", "Atom", "B")),
                    "A",
                    "B",
                ]
            ],
            mapping_hashes,
        )
        self.store.replace(atoms, scopes)
        self.assertEqual(
            mapping_hashes,
            self.store.run(
                "SELECT * FROM GRAPH_TABLE (anechoic "
                "MATCH (a:Reference)-[e:CONTAINS]->(b:Reference) "
                "COLUMNS (a.hash AS source_hash, b.hash AS target_hash, "
                "e.hash AS edge_hash, "
                "a.ref AS source_ref, b.ref AS target_ref)) "
                "WHERE source_ref = 'A' AND target_ref = 'B'"
            )["rows"],
        )

    def _assert_graph_paths(self):
        inverse = self.store.run(
            "SELECT * FROM GRAPH_TABLE (anechoic "
            "MATCH (target:Reference)<-[e:CONTAINS]-(source:Reference) "
            "COLUMNS (target.ref AS target_ref, source.ref AS source_ref, "
            "e.derived AS derived)) "
            "WHERE target_ref = 'B'"
        )["rows"]
        self.assertEqual([["B", "A", False]], inverse)
        draft = self.store.run(
            "FROM GRAPH_TABLE (anechoic "
            "MATCH (a:Reference)-[e:DRAFT_LINK]->(b:Reference) "
            "COLUMNS (a.kind AS source_kind, a.ref AS source_ref, b.kind AS "
            "target_kind, b.ref AS target_ref))"
        )["rows"]
        self.assertEqual([["Atom", "B", "Atom", "A@2-draft"]], draft)
        owned = self.store.run(
            "FROM GRAPH_TABLE (anechoic "
            "MATCH (a:Reference)-[e:OWNS]->(b:Reference) "
            "COLUMNS (a.kind AS source_kind, a.ref AS source_ref, b.kind AS "
            "target_kind, b.ref AS target_ref))"
        )["rows"]
        self.assertEqual([["Scope Unit", "A", "Atom", "A"]], owned)
        reachable = self.store.run(
            "WITH RECURSIVE edges AS (FROM GRAPH_TABLE (anechoic "
            "MATCH (a:Reference)-[e:CONTAINS]->(b:Reference) "
            "COLUMNS (a.kind AS source_kind, a.ref AS source_ref, b.kind AS "
            "target_kind, b.ref AS target_ref))), "
            "reach(kind, ref) AS (SELECT 'Atom', 'A' UNION "
            "SELECT target_kind, target_ref FROM reach JOIN edges "
            "ON reach.kind = source_kind AND reach.ref = source_ref) "
            "SELECT kind, ref FROM reach ORDER BY ref"
        )["rows"]
        self.assertEqual(
            [["Atom", "A"], ["Atom", "B"], ["Atom", "C"]], reachable
        )

    def _assert_lossless_result(self, result):
        self.assertEqual("9007199254740992", result[0])
        self.assertEqual("1.20", result[1])
        self.assertEqual("2026-11-04", result[2])
        self.assertEqual("01:02:03", result[3])
        self.assertEqual("2026-11-04T01:02:03", result[4])
        self.assertEqual("base64:Ymlu", result[5])
        self.assertEqual(["9007199254740992", "9007199254740993"], result[6])
        self.assertEqual(["base64:eA=="], result[7])
        self.assertEqual(
            {"wide": "9007199254740992", "binary": "base64:eA=="}, result[8]
        )
