"""Grant, Atom delta and native profile cases for C115 fixtures."""

import hashlib
import json
from uuid import uuid4

from c115_test_contract import (
    ATOM,
    REBUILD,
    REBUILD_BASIS,
    SAVE_TOKEN,
    STARTUP,
    WORKBENCH_TOKEN,
    event,
    scope,
)


def run_selected_workbench_grant_denials(self):
    self._check_rejected_workbench_grants()
    self.start(config=self.workbench_config())
    self.workbench("run", ["SELECT 1"], expected=503)
    self.workbench(
        "run", ["SELECT 1"], {"save": True}, token=SAVE_TOKEN, expected=503
    )
    self.workbench("schema", token=SAVE_TOKEN, expected=403)
    staged = self.stage(STARTUP, self.inputs["stream.jsonl"])
    self.seal(
        STARTUP, staged, {"capture": self.header, "catalog": self.catalog}
    )
    self.workbench("schema", expected=503)
    self.commit(STARTUP, staged)

    self._check_workbench_caller_and_envelope_denials()
    for operation in (
        "run_save",
        "view_run_save",
        "view_save",
        "workspace_list",
        "query_rebuild",
        "select",
        "transaction",
        "pin",
        "unpin",
        "drop",
        "unknown",
    ):
        for token in (WORKBENCH_TOKEN, SAVE_TOKEN):
            self.workbench(operation, token=token, expected=403)
    for args, kwargs in (
        (["workspace_list"], {}),
        (["workspace_list", {}, "extra"], {}),
        (["workspace_list", []], {}),
        (["workspace_list", {}], {"save": True}),
        (["workspace_unknown", {}], {}),
        (["view_run_save", {}], {}),
        (["view_unpin", {}], {}),
        (["query_log_get_extra", {}], {}),
        (["interface_call", {}], {}),
    ):
        self.workbench("interface_call", args, kwargs, expected=403)
    for value in (None, "true", 1, []):
        for token in (WORKBENCH_TOKEN, SAVE_TOKEN):
            self.workbench(
                "run",
                ["SELECT 1"],
                {"save": value},
                token=token,
                expected=403,
            )
            self.workbench(
                "interface_call",
                ["view_run", {"save": value}],
                token=token,
                expected=403,
            )
    self._check_workbench_token_route_denials()
    self.assertEqual(self.workbench("saved_list")["result"]["items"], [])


def run_current_delta_stale_commit_rollback_and_scope(self):
    self.start()
    pins = self.startup()
    self._assert_atom_scope_filtering()

    selected_scope = scope(event("create", new_path=self.added))
    basis = self.atom_basis(selected_scope)
    self.assertEqual(basis["capture"], self.delta)
    self.assertEqual(basis["atom_epoch"], 1)
    submission, delta = self._assert_bad_delta_rejected(
        pins, selected_scope, basis
    )
    generation = self.stage(ATOM, delta)
    self.seal(
        ATOM,
        generation,
        {**submission, "paths": [self.added, self.manifest]},
        expected=400,
    )
    self.seal(
        ATOM,
        generation,
        {**submission, "catalog_generation": "a" * 64},
        expected=409,
    )
    self.seal(ATOM, generation, submission)
    rival = self.stage(ATOM, delta)
    self.seal(ATOM, rival, submission)
    committed = self.commit(ATOM, generation)
    self.assertEqual(
        committed["catalog_generation"], pins["catalog_generation"]
    )
    self.assertEqual(committed["atom_epoch"], 2)
    self.assertEqual(
        self.commit(ATOM, rival, expected=409)["code"],
        "stale_projection_basis",
    )
    self.assertEqual(
        self.lookup(pins, "AN-S-2"),
        [[pins["catalog_generation"], self.added]],
    )
    replay = self.stage(ATOM, delta, generation)
    new_basis = self.atom_basis(selected_scope)
    self.seal(ATOM, replay, self.atom_submission(new_basis, selected_scope))
    self.assertEqual(
        self.commit(ATOM, replay, expected=409)["code"],
        "publication_state_conflict",
    )
    self.assertEqual(self.atom_basis(selected_scope), new_basis)
    self._assert_moved_atom_scope()


def run_native_profile_required_facts_and_query_log_remap(self):
    config = self._native_profile_config()
    self.start(config=config, profile="native")
    inline = {"result_delivery": "inline"}
    startup = {"capture": self.header, "catalog": self.catalog}

    def publish(
        route, submission, source=b"", facts=None, result=200, seal=200
    ):
        parts = 0
        if source or facts is not None:
            if facts is not None:
                coverage = dict(
                    watcher=None,
                    live_runs=False,
                    runtime_diagnostics=False,
                    audit_roles=[],
                )
                prefix = [
                    ["publication_facts", coverage | facts],
                    ["publication_facts_end", None],
                ]
                source = (
                    b"".join(
                        json.dumps(row).encode() + b"\n" for row in prefix
                    )
                    + source
                )
            generation = self.stage(route, source)
            parts = 2
        else:
            generation = str(uuid4())
        self.call(
            route + "/seal",
            {
                "generation": generation,
                "part_count": parts,
                "byte_count": len(source),
                "stream_sha256": hashlib.sha256(source).hexdigest(),
                "fact_prefix": facts is not None,
                "submission": submission,
            },
            expected=seal,
        )
        if seal != 200:
            self.call(
                route + "/discard",
                {"generation": generation},
                expected=409,
            )
            return
        return self.commit(route, generation, expected=result)

    source = self.inputs["stream.jsonl"]
    publish(STARTUP, startup, source, result=400)
    publish(
        STARTUP,
        startup,
        source,
        {"watcher": "snapshot", "declared_content": True},
        result=400,
    )
    publish(STARTUP, startup, source, {"watcher": "snapshot"})
    columns = self.workbench(
        "run",
        [
            "SELECT column_name FROM information_schema.columns WHERE table_schema='main' AND table_name='atoms' "
            "AND starts_with(column_name, 'content.') ORDER BY column_name"
        ],
        inline,
    )["result"]["rows"]
    self.assertEqual(columns, [["content.summary"]])
    self.assertEqual(
        self.workbench("run", ['SELECT "content.claim" FROM atoms'], inline)[
            "error"
        ]["code"],
        "query_error",
    )

    def run(sql):
        return self.workbench("run", [sql], inline)["result"]

    def check_query_log_remap():
        atom = run(
            "SELECT reference FROM atoms WHERE status_group = 'Current' ORDER BY reference"
        )
        independent = run("SELECT 99")
        basis = self.call(REBUILD_BASIS, {"target": "workbench_results"})
        rebuilt = publish(REBUILD, {"basis": basis["basis"]})["result_ids"]
        atom_id = rebuilt[atom["query_id"]]
        independent_id = rebuilt[independent["query_id"]]
        basis = self.call(REBUILD_BASIS, {"target": "ops.query_log_records"})
        rebuilt = publish(REBUILD, {"basis": basis["basis"]})["result_ids"]
        self.assertIn(atom_id, rebuilt)
        self.assertNotIn(independent_id, rebuilt)
        atom_id = rebuilt[atom_id]
        self.assertEqual(
            self.workbench("page", [atom_id, 0], inline)["result"]["rows"],
            atom["rows"],
        )

        return atom_id, independent_id

    atom_id, independent_id = check_query_log_remap()

    area = scope(event("create", new_path=self.added))
    basis = self.atom_basis(area)
    publish(
        ATOM, self.atom_submission(basis, area), self.inputs["delta.jsonl"]
    )
    self.assertEqual(
        self.workbench("page", [atom_id, 0], inline)["result"]["rows"],
        [["AN-S-1"], ["AN-S-2"]],
    )
    self.assertEqual(
        self.workbench("page", [independent_id, 0], inline)["result"]["rows"],
        [[99]],
    )

    def check_required_facts():
        for target, required in (
            ("ops.live_runs", {"live_runs": True}),
            ("ops.runtime_observations", {"runtime_diagnostics": True}),
            ("ops.change_log", {"watcher": "snapshot"}),
        ):
            basis = self.call(REBUILD_BASIS, {"target": target})
            publish(REBUILD, {"basis": basis["basis"]}, seal=400)
            publish(REBUILD, {"basis": basis["basis"]}, facts=required)

    check_required_facts()
