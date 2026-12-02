"""Exercise code unit admission, graph traversal, and persistence."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import duckdb

from ..._database_fixture import (
    BINDING,
    _generation,
    _query,
    _server,
)
from ...native.atoms.test_native_atoms import _native_generation


def _graph():
    return {
        "nodes": [
            ["p", "package", "python", "pkg", "ok", None, None],
            ["m", "module", "python", "pkg/m.py", "ok", "p", None],
        ],
        "occurrences": [],
        "edges": [],
        "test_edges": [],
        "read_issues": [],
        "code_units": [
            ["a", "m", "function", "a", 1, 0],
            ["b", "m", "method", "C.b", 2, 4],
            ["c", "m", "class", "C", 2, 0],
        ],
        "code_unit_calls": [["a", "b", 3, 2]],
        "call_sites": [
            [
                "call:1",
                "a",
                "b",
                "pkg/m.py",
                3,
                2,
                "C.b",
                "in_process",
                "resolved",
                None,
                None,
                None,
                None,
                None,
            ],
            [
                "call:2",
                "a",
                None,
                "pkg/m.py",
                4,
                2,
                "callback",
                "in_process",
                "unresolved",
                None,
                None,
                None,
                None,
                None,
            ],
        ],
    }


class CodeUnitsTest(unittest.TestCase):
    def test_staged_analysis_is_paged_and_reconstructed_from_committed_graph(
        self,
    ):
        with TemporaryDirectory(dir="/tmp") as directory:
            path = Path(directory).resolve() / "projection.duckdb"
            payload = _native_generation()
            payload["snapshot"]["spec_sizes"] = []
            payload["receipt"]["snapshot_sha256"] = sha256(
                json.dumps(
                    payload["snapshot"],
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()
            ).hexdigest()
            graph = _graph()
            inputs = {
                "state": {
                    "languages": {
                        f"path-{i}.py": "python" for i in range(6000)
                    },
                    "problems": {},
                    "actions": [],
                    "graph_mode": True,
                },
                "component_paths": {"pkg": "C00"},
                "sizes": {},
                "test_assets": {},
                "bindings": [],
            }
            graph.update(analysis_pending=True, analysis_inputs=inputs)
            payload["graph"] = graph
            payload["receipt"]["graph_sha256"] = sha256(
                json.dumps(
                    graph,
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()
            ).hexdigest()
            with _server(path) as client:
                admitted = client.put("/generation", json=payload)
                self.assertEqual(200, admitted.status_code, admitted.text)
                result = client.get(
                    "/generation/analysis", params=BINDING
                ).json()["result"]
                staged = result["inputs"]["graph"]
                self.assertEqual(inputs["state"], staged["state"])
                self.assertEqual(
                    sorted(graph["nodes"]), sorted(staged["nodes"])
                )
                self.assertEqual(graph["test_edges"], staged["test_edges"])
            with duckdb.connect(str(path), read_only=True) as db:
                count, largest = db.execute(
                    "SELECT count(*), max(length(payload)) FROM ops_graph_analysis_input_parts"
                ).fetchone()
                self.assertGreater(count, 1)
                self.assertLessEqual(largest, 65536)

    def test_graph_is_queryable_before_analysis_and_stale_work_is_rejected(
        self,
    ):
        with _server() as client:
            payload = _native_generation()
            graph = _graph()
            graph["analysis_pending"] = True

            def admit(value):
                payload["graph"] = value
                payload["receipt"]["graph_sha256"] = sha256(
                    json.dumps(
                        value, sort_keys=True, separators=(",", ":")
                    ).encode()
                ).hexdigest()
                return client.put("/generation", json=payload)

            self.assertEqual(200, admit(graph).status_code)
            self.assertEqual(
                400,
                _query(
                    client, "SELECT * FROM state_effect_findings"
                ).status_code,
            )
            basis = client.get("/generation/analysis", params=BINDING).json()[
                "result"
            ]["basis"]
            self.assertEqual(
                [["call:1"], ["call:2"]],
                _query(
                    client, "SELECT occurrence_key FROM call_sites ORDER BY 1"
                ).json()["result"]["rows"],
            )
            replacement = deepcopy(graph)
            replacement["call_sites"] = replacement["call_sites"][:1]
            self.assertEqual(200, admit(replacement).status_code)
            delayed = {
                **BINDING,
                "basis": basis,
                "code": [],
                "specs": [],
                "bindings": [],
                "state": [],
            }
            self.assertEqual(
                409,
                client.put("/generation/analysis", json=delayed).status_code,
            )
            self.assertEqual(
                [["call:1"]],
                _query(
                    client, "SELECT occurrence_key FROM call_sites ORDER BY 1"
                ).json()["result"]["rows"],
            )
            with TemporaryDirectory(prefix="anechoic-analysis-") as directory:
                artifact_path = (
                    Path(directory).resolve() / "generation-batches.jsonl"
                )
                content = (
                    json.dumps(
                        {
                            "snapshot": {"spec_sizes": []},
                            "graph": {
                                "analysis_code": [],
                                "analysis_bindings": [],
                                "state_effect_findings": [],
                            },
                            "carrier_hashes": {},
                        }
                    ).encode()
                    + b"\n"
                )
                artifact_path.write_bytes(content)
                batch = {
                    **BINDING,
                    "basis": basis,
                    "batch_artifact": {
                        "path": str(artifact_path),
                        "bytes": len(content),
                        "sha256": sha256(content).hexdigest(),
                    },
                }
                stale = client.put("/generation/analysis", json=batch)
                self.assertEqual(409, stale.status_code, stale.text)
                batch["basis"] = client.get(
                    "/generation/analysis", params=BINDING
                ).json()["result"]["basis"]
                published = client.put("/generation/analysis", json=batch)
                self.assertEqual(200, published.status_code, published.text)
            delayed["basis"] = client.get(
                "/generation/analysis", params=BINDING
            ).json()["result"]["basis"]
            published = client.put("/generation/analysis", json=delayed)
            self.assertEqual(200, published.status_code, published.text)
            self.assertEqual(
                200,
                _query(
                    client, "SELECT * FROM state_effect_findings"
                ).status_code,
            )
            self.assertEqual(
                [["call:1"]],
                _query(
                    client, "SELECT occurrence_key FROM call_sites ORDER BY 1"
                ).json()["result"]["rows"],
            )

    def test_admission_replacement_and_reopen(self):
        with TemporaryDirectory(dir="/tmp") as directory:
            path = Path(directory).resolve() / "projection.duckdb"
            payload = _generation()
            graph = _graph()

            def admit(client, value):
                payload["graph"] = value
                payload["receipt"]["graph_sha256"] = sha256(
                    json.dumps(
                        value,
                        ensure_ascii=False,
                        sort_keys=True,
                        separators=(",", ":"),
                    ).encode()
                ).hexdigest()
                return client.put("/generation", json=payload)

            with _server(path) as client:
                response = admit(client, graph)
                self.assertEqual(200, response.status_code, response.text)
                schema = client.get("/schema", params=BINDING)
                self.assertEqual(200, schema.status_code, schema.text)
                self.assertIn("code_units", schema.json()["result"]["tables"])
                self.assertIn(
                    "code_unit_calls", schema.json()["result"]["tables"]
                )
                self.assert_graph(client)
                response = _query(
                    client, "SELECT * FROM call_sites ORDER BY occurrence_key"
                )
                self.assertEqual(200, response.status_code, response.text)
                self.assertEqual(
                    graph["call_sites"],
                    response.json()["result"]["rows"],
                )
                for bad in self.invalid_graphs(graph):
                    self.assertEqual(400, admit(client, bad).status_code)
                self.assert_graph(client)
            with _server(path) as client:
                self.assert_graph(client)
                replacement = deepcopy(graph)
                replacement["code_units"] = []
                replacement["code_unit_calls"] = []
                self.assertEqual(200, admit(client, replacement).status_code)
                self.assertEqual(
                    [[0]],
                    _query(client, "SELECT count(*) FROM code_units").json()[
                        "result"
                    ]["rows"],
                )
                del replacement["call_sites"]
                self.assertEqual(200, admit(client, replacement).status_code)
                self.assertEqual(
                    400, _query(client, "SELECT * FROM call_sites").status_code
                )
                self.assertEqual(200, admit(client, None).status_code)
                self.assertEqual(
                    400, _query(client, "SELECT * FROM code_units").status_code
                )

    def invalid_graphs(self, graph):
        yield graph | {"call_sites": [graph["call_sites"][0]] * 2}
        invalid = deepcopy(graph["call_sites"])
        invalid[0][7] = "unknown"
        yield graph | {"call_sites": invalid}
        for key in ("code_units", "code_unit_calls"):
            yield {name: rows for name, rows in graph.items() if name != key}
        for row in (
            ["a", "m", "function", "a", 1, 0],
            ["d", "p", "function", "d", 1, 0],
            ["d", "m", "function", "d", 0, 0],
            ["d", "m", "function", "d", 1, -1],
        ):
            yield graph | {"code_units": [*graph["code_units"], row]}
        for row in (
            ["a", "c", 1, 0],
            ["a", "missing", 1, 0],
            ["a", "b", 0, 0],
            ["a", "b", 1, -1],
            ["a", "b", 3, 2],
        ):
            yield graph | {"code_unit_calls": [*graph["code_unit_calls"], row]}

    def assert_graph(self, client):
        for pattern, columns, expected in (
            (
                "(m:ImportNode)-[e:ModuleIncludes]->(u:CodeUnit)",
                "m.node_key AS m, u.node_key AS u",
                [["m", "a"], ["m", "b"], ["m", "c"]],
            ),
            (
                "(a:CodeUnit)-[e:Calls]->(b:CodeUnit)",
                "a.node_key AS a, b.node_key AS b",
                [["a", "b"]],
            ),
        ):
            response = _query(
                client,
                (
                    "FROM GRAPH_TABLE (anechoic MATCH "
                    f"{pattern}"
                    " COLUMNS ("
                    f"{columns}"
                    ")) ORDER BY 1, 2"
                ),
            )
            self.assertEqual(200, response.status_code, response.text)
            self.assertEqual(expected, response.json()["result"]["rows"])
