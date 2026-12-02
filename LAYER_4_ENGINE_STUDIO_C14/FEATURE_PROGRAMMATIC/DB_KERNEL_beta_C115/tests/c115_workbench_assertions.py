"""Workbench and startup assertions for standalone C115 fixtures."""

import hashlib
import json
import os
import time
from pathlib import Path

from test_process import raw_request, request
from c115_test_contract import (
    ATOM,
    BASIS,
    CATALOG,
    CREDENTIALS,
    LOOKUP,
    SAVE_TOKEN,
    STARTUP,
    WORKBENCH,
    WORKBENCH_TOKEN,
    event,
    scope,
)


class WorkbenchAssertionSupport:
    def _check_workbench_caller_and_envelope_denials(self):
        for caller in (None, "C111", "C21", "C46", "C045", "C44"):
            self.workbench("schema", caller=caller, expected=403)
        for caller, _, token in CREDENTIALS.values():
            self.workbench("schema", token=token, caller=caller, expected=403)
        for token in (None, "fixture-only-token", "7" * 32, SAVE_TOKEN):
            self.workbench("schema", token=token, expected=403)
        self.workbench("schema", instance_id="foreign", expected=403)
        self.workbench("schema", selection={}, expected=403)
        self.workbench("schema", kwargs=[], expected=403)
        self.workbench("schema", args={}, expected=403)
        status, raw = raw_request(
            self.socket, WORKBENCH, "{", WORKBENCH_TOKEN, caller="C45"
        )
        self.assertEqual(
            (status, json.loads(raw)["error"]["code"]),
            (403, "database_grant_denied"),
        )

    def _check_workbench_token_route_denials(self):
        for token in (WORKBENCH_TOKEN, SAVE_TOKEN):
            for route in (
                "/database/read",
                "/database/write",
                "/database/graph-publication",
                "/database/rebuild-publication",
                STARTUP + "/stage",
                ATOM + "/stage",
                BASIS,
                CATALOG,
                LOOKUP,
            ):
                status, reply = request(
                    self.socket,
                    route,
                    {"instance_id": self.instance},
                    token,
                    caller="C45",
                )
                self.assertEqual(
                    (status, reply["error"]["code"]),
                    (403, "database_grant_denied"),
                    route,
                )

    def _check_rejected_workbench_grants(self):
        for operation in (
            "interface_call",
            "view_*",
            "workspace_",
            "query_log_*",
            "*",
            "query_rebuild",
            "select",
            "transaction",
            "graph_publication",
            "pin",
            "unpin",
            "drop",
        ):
            with self.subTest(operation=operation):
                config = self.workbench_config()
                config["grants"][-2]["operations"].append(operation)
                self.start(config=config, rejected=True)
        for component in ("C111", "C21", "C46", "C045"):
            config = self.workbench_config()
            config["grants"][-2]["component"] = component
            self.start(config=config, rejected=True)
        for operations in (
            ["run", "run_save"],
            ["run", "startup_publication"],
            ["page"],
        ):
            config = self.workbench_config()
            config["grants"].append(
                {
                    "component": "C45",
                    "token": "7" * 32,
                    "operations": operations,
                }
            )
            self.start(config=config, rejected=True)

    def _check_query_log(self, interface):
        for _ in range(100):
            logs = interface("query_log_list")["items"]
            if len(logs) >= 5:
                break
            time.sleep(0.01)
        self.assertGreaterEqual(len(logs), 5)
        self.assertEqual(
            interface("query_log_get", log_id=logs[0]["log_id"]), logs[0]
        )

    def _check_view_management(self, interface, refs):
        created = interface("view_create", workspace_id="session")
        duplicate = interface("view_duplicate", **refs)
        for record in (created, duplicate):
            other = {**refs, "view_id": record["view_id"]}
            self.assertEqual(
                interface("view_rename", **other, name="New")["name"],
                "New",
            )
            self.assertEqual(interface("view_get", **other)["name"], "New")
            self.assertEqual(
                interface("view_focus", **other)["active_view_id"],
                other["view_id"],
            )
            interface("view_remove", **other)
        self.assertEqual(
            len(interface("view_list", workspace_id="session")["views"]), 1
        )

    def _frozen_workbench_receipts(self):
        raw = Path(os.environ["C115_CURRENT_WIRE"]).read_bytes()
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            os.environ["C115_CURRENT_WIRE_SHA256"],
        )
        captured = {receipt["label"]: receipt for receipt in json.loads(raw)}
        return captured

    def _publish_frozen_workbench_delta(self):
        selected_scope = scope(event("create", new_path=self.added))
        basis = self.atom_basis(selected_scope)
        generation = self.stage(ATOM, self.inputs["delta.jsonl"])
        self.seal(
            ATOM, generation, self.atom_submission(basis, selected_scope)
        )
        self.commit(ATOM, generation)

    def _assert_started_catalog(self, pins):
        self.workbench("schema", expected=403)
        expected_generation = hashlib.sha256(
            self.header["model_pin"][2].encode()
            + self.catalog["structure"].encode()
        ).hexdigest()
        self.assertEqual(pins["catalog_generation"], expected_generation)
        self.assertEqual(pins["atom_epoch"], 1)
        [(generation, model, structure, membership)] = self.call(CATALOG)[
            "rows"
        ]
        self.assertEqual(generation, expected_generation)
        self.assertEqual(json.loads(model), json.loads(self.catalog["model"]))
        self.assertEqual(structure, self.catalog["structure"])
        self.assertEqual(
            [row["component_id"] for row in json.loads(membership)], ["C00"]
        )
        self.assertEqual(
            self.lookup(pins, "AN-S-1"), [[generation, self.manifest]]
        )
        self.assertEqual(
            self.lookup(pins, "AN-S-1", 1), [[generation, self.manifest]]
        )
        self.assertEqual(self.lookup(pins, "AN-S-1", 2), [])
        self.assertEqual(
            self.lookup({**pins, "catalog_generation": "f" * 64}, "AN-S-1"), []
        )
        self.call(CATALOG, credential=BASIS, expected=403)
        self.call(BASIS, {"scope": scope()}, credential=CATALOG, expected=403)
