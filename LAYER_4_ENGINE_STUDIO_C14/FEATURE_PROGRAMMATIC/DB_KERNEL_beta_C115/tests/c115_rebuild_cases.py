"""Rebuild and result refresh cases for standalone C115 fixtures."""

import hashlib
import json
from uuid import uuid4

from test_process import request
from c115_test_contract import (
    ATOM,
    CATALOG,
    REBUILD,
    REBUILD_BASIS,
    REBUILD_CREDENTIALS,
    event,
    scope,
)


def run_rebuild_grants_scope_rollback_and_result_remap(self):
    """A retained query can fail after a new projection is staged."""
    config = self.workbench_config()
    config["grants"] += [
        {"component": caller, "token": token, "operations": [operation]}
        for caller, operation, token in REBUILD_CREDENTIALS.values()
    ]
    self.start(config=config)
    self.startup()

    def call(route, values, *, token=None, caller="C45", expected=200):
        status, reply = request(
            self.socket,
            route,
            {"instance_id": self.instance, **values},
            token
            or REBUILD_CREDENTIALS[
                route if route == REBUILD_BASIS else REBUILD
            ][2],
            caller=caller,
        )
        self.assertEqual(status, expected, (route, reply))
        return reply.get("result", reply.get("error"))

    def basis(target, **kw):
        return call(REBUILD_BASIS, {"target": target}, **kw)

    def seal(basis, stream, expected=200, *, generation=None, digest=None):
        generation = generation or str(uuid4())
        parts = [stream[n : n + 137] for n in range(0, len(stream), 137)]
        for ordinal, part in enumerate(parts):
            call(
                REBUILD + "/stage",
                {
                    "generation": generation,
                    "ordinal": ordinal,
                    "payload": list(part),
                },
            )
        reply = call(
            REBUILD + "/seal",
            {
                "generation": generation,
                "part_count": len(parts),
                "byte_count": len(stream),
                "stream_sha256": digest or hashlib.sha256(stream).hexdigest(),
                "submission": {"basis": basis["basis"]},
            },
            expected=expected,
        )
        return generation, reply

    self._check_rebuild_admission(basis, call)

    def check_rebuild_basis():
        disabled_all = basis("all")
        self.assertIsNotNone(disabled_all["capture"])
        self.assertIsNone(disabled_all["graph"])
        self.assertEqual(
            basis("ops.query_log_records")["basis"]["resolved_target"],
            "query_log",
        )

        atoms = basis("mrt.atoms")
        self.assertEqual(atoms["basis"]["resolved_target"], "atoms")
        good = self.inputs["stream.jsonl"]
        bad_id, _ = seal(atoms, good, expected=400, digest="0" * 64)
        call(REBUILD + "/discard", {"generation": bad_id}, expected=409)
        wrong_scope, _ = seal(
            basis("workbench_results"), b"null\n", expected=400
        )
        call(REBUILD + "/discard", {"generation": wrong_scope}, expected=409)
        seal(atoms, b"", expected=400)

        return atoms, good

    atoms, good = check_rebuild_basis()

    inline = {"result_delivery": "inline"}
    atom_id = self.workbench("run", ["SELECT count(*) FROM atoms"], inline)[
        "result"
    ]["query_id"]
    independent = self.workbench("run", ["SELECT 19"], inline)["result"][
        "query_id"
    ]

    def check_rebuild_remap():
        stale_generation, _ = seal(atoms, good)
        generation, _ = seal(atoms, good)
        committed = call(REBUILD + "/commit", {"generation": generation})
        self.assertEqual(committed["target"], "mrt.atoms")
        self.assertEqual(set(committed["result_ids"]), {atom_id})
        new_id = committed["result_ids"][atom_id]
        self.assertEqual(
            self.workbench("page", [new_id, 0], inline)["result"]["rows"],
            [[1]],
        )
        self.assertEqual(
            self.workbench("page", [independent, 0], inline)["result"]["rows"],
            [[19]],
        )
        self.assertEqual(
            call(
                REBUILD + "/commit",
                {"generation": stale_generation},
                expected=409,
            )["code"],
            "stale_projection_basis",
        )

        return new_id

    new_id = check_rebuild_remap()

    def check_named_rebuilds():
        result_basis = basis("workbench_results.query_" + atom_id)
        self.assertIsNone(result_basis["capture"])
        generation, _ = seal(result_basis, b"")
        named = call(REBUILD + "/commit", {"generation": generation})
        self.assertEqual(set(named["result_ids"]), {new_id})
        generation, _ = seal(basis("main.all"), good)
        all_results = call(REBUILD + "/commit", {"generation": generation})
        self.assertIn(independent, all_results["result_ids"])

    check_named_rebuilds()

    def check_failed_refresh():
        area = scope(event("create", new_path=self.added))
        delta_basis = self.atom_basis(area)
        delta_gen = self.stage(ATOM, self.inputs["delta.jsonl"])
        self.seal(ATOM, delta_gen, self.atom_submission(delta_basis, area))
        self.commit(ATOM, delta_gen)
        risky = self.workbench(
            "run",
            [
                "SELECT CASE WHEN count(*) = 2 THEN 2 ELSE error('late refresh') END FROM atoms"
            ],
            inline,
        )["result"]["query_id"]
        atom_before = basis("atoms")
        generation, _ = seal(atom_before, good)
        call(REBUILD + "/commit", {"generation": generation}, expected=400)
        self.assertEqual(basis("atoms"), atom_before)
        self.assertEqual(
            self.workbench("page", [risky, 0], inline)["result"]["rows"],
            [[2]],
        )
        self.assertEqual(
            self.workbench("run", ["SELECT count(*) FROM atoms"], inline)[
                "result"
            ]["rows"],
            [[2]],
        )

    check_failed_refresh()


def run_graph_rebuild_keeps_atoms_structure_and_unrelated_results(self):
    """Restart drops staged bytes and retains the committed Graph checkpoint."""
    config = self._graph_rebuild_config()
    self.start(config=config)
    startup = self.startup()

    def call(path, value, expected=200):
        credential = REBUILD_BASIS if path == REBUILD_BASIS else REBUILD
        status, reply = request(
            self.socket,
            path,
            {"instance_id": self.instance, **value},
            REBUILD_CREDENTIALS[credential][2],
            caller="C45",
        )
        self.assertEqual(status, expected, (path, reply))
        return reply.get("result", reply.get("error"))

    def check_graph_basis():
        basis = call(REBUILD_BASIS, {"target": "mrt.realization_edges"})
        self.assertIsNone(basis["capture"])
        self.assertEqual(basis["basis"]["resolved_target"], "import_edges")
        self.assertEqual(basis["graph"]["operation"], "prepare")
        self.assertEqual(basis["graph"]["previous"], {})
        self.assertFalse(basis["graph"]["force_parse"])
        self.assertTrue(
            call(REBUILD_BASIS, {"target": "_anechoic_import_cache.sources"})[
                "graph"
            ]["force_parse"]
        )

        return basis

    basis = check_graph_basis()

    inline = {"result_delivery": "inline"}

    def interface(operation, **kwargs):
        return self.workbench("interface_call", [operation, kwargs])["result"]

    sql = "SELECT count(*) FROM import_nodes"

    def prepare_results():
        workspace = interface("workspace_open", session_id="graph-rebuild")
        view = {
            "workspace_id": "graph-rebuild",
            "view_id": workspace["active_view_id"],
        }
        interface("view_update", **view, sql=sql, expected_revision=0)
        graph_id = interface("view_run", **view)["query_id"]
        atom_id = self.workbench(
            "run", ["SELECT count(*) FROM atoms"], inline
        )["result"]["query_id"]
        return view, graph_id, atom_id

    view, graph_id, atom_id = prepare_results()
    frame = {
        "result": {
            "capture": {
                "mode": "full",
                "coverage": {"complete": ["."], "incomplete": []},
                "actions": {"replaced": [], "reused": [], "removed": []},
                "failures": [],
                "bindings": {},
                "sources": {},
                "hashes_complete": True,
            },
            "changed": {},
            "removed": [],
            "facts": [
                [["pkg", "package", None, "pkg", None, None]],
                [],
                [],
                [],
                [],
            ],
            "boundaries": [[], [], []],
            "call_sites": [],
            "trace": [[], {}],
            "measurements": {},
        },
    }
    encoded = json.dumps(frame).encode() + b"\n"

    def stage_graph():
        generation = str(uuid4())
        call(
            REBUILD + "/stage",
            {
                "generation": generation,
                "ordinal": 0,
                "payload": list(encoded),
            },
        )
        call(
            REBUILD + "/seal",
            {
                "generation": generation,
                "part_count": 1,
                "byte_count": len(encoded),
                "stream_sha256": hashlib.sha256(encoded).hexdigest(),
                "submission": {"basis": basis["basis"]},
            },
        )
        return generation

    generation = stage_graph()
    applied = call(REBUILD + "/commit", {"generation": generation})

    def check_graph_results():
        self.assertEqual(set(applied["result_ids"]), {graph_id})
        self.assertEqual(
            self.workbench("page", [atom_id, 0], inline)["result"]["rows"],
            [[1]],
        )
        self.assertIn(
            "result",
            self.workbench(
                "page", [applied["result_ids"][graph_id], 0], inline
            ),
        )
        fetched = interface("view_fetch", **view, **inline)
        self.assertEqual(fetched["query_id"], applied["result_ids"][graph_id])
        self.assertEqual(fetched["rows"], [[1]])
        self.assertEqual(
            self.call(CATALOG)["rows"][0][0], startup["catalog_generation"]
        )
        current = call(REBUILD_BASIS, {"target": "mrt.realization_edges"})
        self.assertEqual(
            current["basis"]["atom_epoch"], basis["basis"]["atom_epoch"]
        )
        self.assertEqual(
            current["basis"]["graph_epoch"],
            basis["basis"]["graph_epoch"] + 1,
        )

    check_graph_results()

    unsealed = str(uuid4())
    call(
        REBUILD + "/stage",
        {"generation": unsealed, "ordinal": 0, "payload": list(encoded)},
    )
    self.stop()
    self.start(config=config)
    self.startup()
    call(REBUILD + "/discard", {"generation": unsealed}, expected=409)
    self.assertEqual(
        self.workbench("run", [sql], inline)["result"]["rows"], [[1]]
    )
