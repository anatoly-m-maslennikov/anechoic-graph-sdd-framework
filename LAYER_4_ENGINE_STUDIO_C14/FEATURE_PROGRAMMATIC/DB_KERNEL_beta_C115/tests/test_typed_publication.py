"""C115 opt-in publication admission and replay of real Current carrier wire."""

import hashlib
import json
import os
import subprocess
import tempfile
import time
import unittest
from copy import deepcopy
from pathlib import Path
from uuid import uuid4

from test_process import raw_request, request

STARTUP = "/database/startup-publication"
ATOM = "/database/atom-publication"
BASIS = "/database/atom-basis"
CATALOG = "/database/lifecycle-catalog"
LOOKUP = "/database/lifecycle-atom-path"
REBUILD_BASIS = "/database/rebuild-basis"
REBUILD = "/database/rebuild-publication"
REBUILD_CREDENTIALS = {
    REBUILD_BASIS: ("C45", "rebuild_basis", "8" * 32),
    REBUILD: ("C45", "rebuild_publication", "9" * 32),
}

CREDENTIALS = {
    STARTUP: ("C45", "startup_publication", "1" * 32),
    ATOM: ("C45", "atom_publication", "2" * 32),
    BASIS: ("C45", "atom_basis", "3" * 32),
    CATALOG: ("C111", "select", "4" * 32),
}

WORKBENCH = "/database"
WORKBENCH_TOKEN = "5" * 32
SAVE_TOKEN = "6" * 32
WORKBENCH_OPERATIONS = [
    "run",
    "page",
    "check",
    "schema",
    "load",
    "saved_list",
    "query_log_list",
    "query_log_get",
    "workspace_open",
    "workspace_list",
    "workspace_get",
    "view_create",
    "view_duplicate",
    "view_list",
    "view_get",
    "view_update",
    "view_run",
    "view_check",
    "view_fetch",
    "view_focus",
    "view_rename",
    "view_remove",
]
SAVE_OPERATIONS = ["run_save", "view_run_save", "save_view", "view_save"]


def event(operation, old_path=None, new_path=None):
    return {"operation": operation, "old_path": old_path, "new_path": new_path}


def scope(*events, directories=(), full=False, archive=False):
    return {
        "events": list(events),
        "directories": list(directories),
        "full": full,
        "archive": archive,
    }


@unittest.skipUnless(
    os.environ.get("C115_TYPED_SPECIMEN"), "no typed publication specimen"
)
class TypedPublication(unittest.TestCase):
    def setUp(self):
        specimen = Path(os.environ["C115_TYPED_SPECIMEN"])
        ledger = (specimen / "sha256.txt").read_bytes()
        self.assertEqual(
            hashlib.sha256(ledger).hexdigest(), os.environ["C115_TYPED_SHA256"]
        )
        self.inputs = {}
        for entry in ledger.decode().splitlines():
            digest, name = entry.split("  ")
            content = (specimen / name).read_bytes()
            self.assertEqual(hashlib.sha256(content).hexdigest(), digest, name)
            self.inputs[name] = content
        self.header = json.loads(self.inputs["bound-submission.json"])
        self.catalog = json.loads(self.inputs["catalog.json"])
        self.delta = json.loads(self.inputs["delta-request.json"])
        self.instance = self.header["instance_id"]
        self.control = self.header["selection"]["control_relative"]
        self.manifest = self.delta["binding"]["manifest_path"]
        self.added = self.delta["paths"][0]
        self.domains = json.loads(self.inputs["stream.jsonl"].splitlines()[0])[
            1
        ]

        root = Path(
            self.enterContext(
                tempfile.TemporaryDirectory(prefix="c115-", dir="/private/tmp")
            )
        )
        self.socket = root / "s"
        self.db = root / "db"
        self.grant = root / "grant"
        self.stderr = root / "server.stderr"
        self.grant.touch(mode=0o600)
        self.addCleanup(self.stop)
        self.config = {
            "instance_id": self.instance,
            "grants": [
                {
                    "component": caller,
                    "token": token,
                    "operations": [operation],
                }
                for caller, operation, token in CREDENTIALS.values()
            ],
            "publication": {
                "kernel": "C115",
                "socket": str(self.socket),
                "selection": self.header["selection"],
                "model_pin": self.header["model_pin"],
                "structure_sha256": hashlib.sha256(
                    self.catalog["structure"].encode()
                ).hexdigest(),
                "status_domains": self.domains,
            },
        }

    def start(
        self,
        *,
        config=None,
        fixture=False,
        profile="reduced",
        awaiting=True,
        rejected=False,
    ):
        self.grant.write_text(
            "fixture-only-token"
            if fixture
            else json.dumps(config if config is not None else self.config)
        )
        self.assertFalse(self.socket.exists())
        with self.stderr.open("w") as stderr:
            self.process = subprocess.Popen(
                [
                    os.environ["DB_KERNEL_BETA_BINARY"],
                    *(
                        ["--fixture-grant"]
                        if fixture
                        else ["--fixture-publication"]
                        if profile == "reduced"
                        else ["--fixture-declared-content"]
                        if profile == "declared"
                        else []
                    ),
                    str(self.db),
                    str(self.socket),
                    self.instance,
                    str(self.grant),
                    os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                    *(["--await-startup"] if awaiting else []),
                ],
                stderr=stderr,
            )
        if rejected:
            self.assertNotEqual(self.process.wait(timeout=5), 0)
            self.assertFalse(self.socket.exists())
            return
        for _ in range(150):
            if self.socket.exists() or self.process.poll() is not None:
                break
            time.sleep(0.02)
        self.assertTrue(self.socket.exists(), self.stderr.read_text())

    def stop(self):
        process = getattr(self, "process", None)
        if process is not None and process.poll() is None:
            process.terminate()
            process.wait(timeout=5)
        self.socket.unlink(missing_ok=True)

    def call(self, route, body=None, *, credential=None, expected=200):
        base = next(
            (r for r in (STARTUP, ATOM) if route.startswith(r + "/")), route
        )
        base = REBUILD if route.startswith(REBUILD + "/") else base
        caller, _, token = (CREDENTIALS | REBUILD_CREDENTIALS)[
            credential or (CATALOG if base == LOOKUP else base)
        ]
        status, reply = request(
            self.socket,
            route,
            {"instance_id": self.instance, **(body or {})},
            token,
            caller=caller,
        )
        self.assertEqual(status, expected, (route, reply))
        return reply.get("result", reply.get("error"))

    def stage(self, route, stream, generation=None):
        """Split at a non-frame boundary to exercise ordered, byte-exact assembly."""
        generation = generation or str(uuid4())
        chunks = (stream[:113], stream[113:])
        for ordinal, chunk in enumerate(chunks):
            self.assertEqual(
                self.call(
                    route + "/stage",
                    {
                        "generation": generation,
                        "ordinal": ordinal,
                        "payload": list(chunk),
                    },
                ),
                {"status": "staged", "generation": generation},
            )
        return generation

    def seal(self, route, generation, submission, expected=200):
        result = self.call(
            route + "/seal",
            {
                "generation": generation,
                "part_count": 2,
                "submission": submission,
            },
            expected=expected,
        )
        if expected == 200:
            self.assertEqual(
                result, {"status": "sealed", "generation": generation}
            )
        return result

    def commit(self, route, generation, expected=200):
        return self.call(
            route + "/commit", {"generation": generation}, expected=expected
        )

    def startup(self, stream="stream.jsonl", **catalog):
        generation = self.stage(STARTUP, self.inputs[stream])
        self.seal(
            STARTUP,
            generation,
            {"capture": self.header, "catalog": {**self.catalog, **catalog}},
        )
        return self.commit(STARTUP, generation)

    def atom_basis(self, value, expected=200):
        return self.call(BASIS, {"scope": value}, expected=expected)

    def atom_submission(self, basis, value):
        return {
            "catalog_generation": basis["catalog_generation"],
            "atom_epoch": basis["atom_epoch"],
            "scope": value,
            "operation": basis["capture"]["operation"],
            "paths": basis["capture"].get("paths", []),
        }

    def lookup(self, pins, atom_id, version=None, **kw):
        return self.call(
            LOOKUP,
            {
                "catalog_generation": pins["catalog_generation"],
                "atom_id": atom_id,
                "version": version,
                **kw,
            },
        )["rows"]

    def workbench_config(self):
        config = deepcopy(self.config)
        config["grants"] += [
            {
                "component": "C45",
                "token": token,
                "operations": operations.copy(),
            }
            for token, operations in (
                (WORKBENCH_TOKEN, WORKBENCH_OPERATIONS),
                (SAVE_TOKEN, SAVE_OPERATIONS),
            )
        ]
        return config

    def workbench(
        self,
        operation,
        args=(),
        kwargs=None,
        *,
        token=WORKBENCH_TOKEN,
        caller="C45",
        expected=200,
        **fields,
    ):
        payload = {
            "instance_id": self.instance,
            "operation": operation,
            "args": args,
            "kwargs": {} if kwargs is None else kwargs,
            **fields,
        }
        status, reply = request(
            self.socket, WORKBENCH, payload, token, caller=caller
        )
        self.assertEqual(status, expected, (operation, reply))
        if expected in (403, 503):
            self.assertEqual(
                reply["error"]["code"],
                {
                    403: "database_grant_denied",
                    503: "workbench_unavailable",
                }[expected],
            )
        return reply

    def test_selected_workbench_grant_denials(self):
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

    def test_selected_workbench_receipts_and_effects(self):
        self.start(config=self.workbench_config())
        pins = self.startup()
        sql = (
            'SELECT reference, "content.summary" FROM atoms ORDER BY reference'
        )
        inline = {"result_delivery": "inline"}

        def op(operation, args=(), kwargs=None, **options):
            return self.workbench(operation, args, kwargs, **options)["result"]

        def interface(operation, *, token=WORKBENCH_TOKEN, **args):
            return op("interface_call", [operation, args], token=token)

        initial = op("run", [sql], inline)
        self.assertEqual(initial["rows"], [["AN-S-1", "Example"]])
        self.assertIn("atoms", op("schema")["tables"])
        self.assertEqual(
            self.call(CATALOG)["rows"][0][0], pins["catalog_generation"]
        )

        def check_atom_retry():
            selected_scope = scope(event("create", new_path=self.added))
            basis = self.atom_basis(selected_scope)
            submission = self.atom_submission(basis, selected_scope)
            delta = self.inputs["delta.jsonl"]
            generation = self.stage(ATOM, delta + b"{}\n")
            self.seal(ATOM, generation, submission)
            self.commit(ATOM, generation, expected=400)
            self.assertEqual(self.atom_basis(selected_scope), basis)
            self.assertEqual(
                op("page", [initial["query_id"], 0], inline), initial
            )
            generation = self.stage(ATOM, delta)
            self.seal(ATOM, generation, submission)
            self.assertEqual(self.commit(ATOM, generation)["atom_epoch"], 2)
            self.assertEqual(
                op("page", [initial["query_id"], 0], inline), initial
            )

        check_atom_retry()

        def check_preview_export():
            preview = op(
                "run",
                [sql],
                {**inline, "preview": 1, "cursor_position": 7, "save": False},
            )
            self.assertEqual(preview["rows"], initial["rows"])
            self.assertEqual(preview["row_count"], 1)
            export = op(
                "page", [initial["query_id"], 0], {"result_format": "csv"}
            )
            export_file = self.socket.parent / export["result_file"]["path"]
            self.assertEqual(
                export_file.read_bytes(),
                b'"reference","content.summary"\r\n"AN-S-1","Example"\r\n',
            )
            self.assertEqual(export_file.stat().st_mode & 0o777, 0o600)

        check_preview_export()

        def check_saves():
            self.workbench(
                "run", [sql], {**inline, "save": True}, expected=403
            )
            self.workbench(
                "run", [sql], inline, token=SAVE_TOKEN, expected=403
            )
            self.workbench("save_view", [sql], expected=403)
            self.assertEqual(op("saved_list")["items"], [])
            saved_run = op(
                "run",
                [sql],
                {**inline, "save": True, "name": "Run"},
                token=SAVE_TOKEN,
            )
            direct_save = op(
                "save_view", [sql], {"name": "Direct"}, token=SAVE_TOKEN
            )
            self.assertEqual(
                saved_run["rows"], [["AN-S-1", "Example"], ["AN-S-2", "Link"]]
            )
            self.assertEqual(saved_run["kind"], "query")
            self.assertEqual(direct_save["kind"], "view")
            grid = {"sort": [{"column": 0, "direction": "desc"}]}
            page = op(
                "page", [saved_run["query_id"], 0], {**inline, "grid": grid}
            )
            self.assertEqual(page["rows"], list(reversed(saved_run["rows"])))
            invalid = self.workbench("check", ["SELECT 1; SELECT 2"])
            self.assertEqual(invalid["error"]["code"], "query_error")

            return saved_run, direct_save

        saved_run, direct_save = check_saves()

        def open_and_probe_view():
            workspace = interface("workspace_open", session_id="session")
            self.assertEqual(
                workspace["project_root"], self.header["selection"]["root"]
            )
            refs = {
                "workspace_id": "session",
                "view_id": workspace["active_view_id"],
            }
            self.assertEqual(
                interface("workspace_list")["items"],
                [{"workspace_id": "session"}],
            )
            self.assertEqual(
                interface("workspace_get", workspace_id="session"), workspace
            )
            self.assertEqual(
                interface("view_update", **refs, sql=sql, expected_revision=0)[
                    "revision"
                ],
                1,
            )
            self.assertTrue(interface("view_check", **refs)["valid"])
            view_run = interface("view_run", **refs, save=False)
            query_id = view_run["query_id"]
            self.workbench(
                "interface_call",
                ["view_run", {**refs, "save": True}],
                expected=403,
            )
            self.workbench(
                "interface_call",
                ["view_run", refs],
                token=SAVE_TOKEN,
                expected=403,
            )
            self.workbench("interface_call", ["view_save", refs], expected=403)
            malformed = self.workbench(
                "interface_call", ["view_run", {**refs, "preview": "1"}]
            )
            self.assertEqual(malformed["error"]["code"], "value_error")
            self.assertEqual(
                interface("view_fetch", **refs, **inline)["query_id"], query_id
            )
            self.assertEqual(len(op("saved_list")["items"]), 2)
            return refs, query_id

        refs, query_id = open_and_probe_view()

        def save_and_replay_view():
            view_run_save = interface(
                "view_run", **refs, save=True, token=SAVE_TOKEN
            )
            workspace_save = interface("view_save", **refs, token=SAVE_TOKEN)
            self.assertEqual(view_run_save["kind"], "query")
            self.assertEqual(workspace_save["kind"], "view")
            self.assertEqual(
                interface("view_fetch", **refs, **inline)["rows"],
                saved_run["rows"],
            )
            self.assertEqual(
                self.workbench("page", [query_id, 0], inline)["error"]["code"],
                "value_error",
            )
            self.assertEqual(len(op("saved_list")["items"]), 4)
            for saved in (
                saved_run,
                direct_save,
                view_run_save,
                workspace_save,
            ):
                self.assertEqual(
                    op("load", [saved["saved_query_id"]])["sql"], sql
                )

        save_and_replay_view()

        self._check_view_management(interface, refs)

        self._check_query_log(interface)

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

    @unittest.skipUnless(
        os.environ.get("C115_CURRENT_WIRE"), "no frozen Workbench receipts"
    )
    def test_selected_frozen_run_page_check(self):
        self.start(config=self.workbench_config())
        self.startup()
        self._publish_frozen_workbench_delta()

        captured = self._frozen_workbench_receipts()
        selected_id = None
        current_id = captured["run"]["response_json"]["result"]["query_id"]
        for name in ("run", "page", "check"):
            with self.subTest(receipt=name):
                receipt = captured[name]
                self.assertEqual(receipt["route"], WORKBENCH)
                payload = receipt["request_json"]
                args = payload["args"].copy()
                if name == "page":
                    self.assertEqual(args[0], current_id)
                    args[0] = selected_id
                current = deepcopy(receipt["response_json"])
                selected = self.workbench(
                    payload["operation"],
                    args,
                    payload["kwargs"],
                    expected=receipt["status"],
                )
                if name == "run":
                    selected_id = selected["result"]["query_id"]
                    self.assertRegex(selected_id, r"^[a-f0-9]{32}$")
                if name in ("run", "page"):
                    self.assertEqual(
                        selected["result"]["query_id"], selected_id
                    )
                    current["result"]["query_id"] = selected_id
                self.assertEqual(selected, current)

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

    def test_runtime_binding_and_route_separation(self):
        for mutation in (
            lambda config: config.pop("publication"),
            lambda config: config["publication"].update(kernel="Current"),
            lambda config: config["publication"].update(
                socket="/private/tmp/foreign"
            ),
            lambda config: config["publication"]["selection"].update(
                structure_snapshot=None
            ),
            lambda config: config["publication"]["selection"].update(
                root="/foreign"
            ),
            lambda config: config["publication"]["selection"].update(
                control_root="/foreign"
            ),
            lambda config: config["grants"][0]["operations"].append(
                "transaction"
            ),
            lambda config: config["grants"][0].update(component="C111"),
            lambda config: config["grants"][0].update(component="C46"),
            lambda config: config["grants"][1].update(
                token=config["grants"][0]["token"]
            ),
            lambda config: config["grants"][-1]["operations"].append(
                "run_save"
            ),
        ):
            config = deepcopy(self.config)
            mutation(config)
            self.start(config=config, rejected=True)
        self.start(awaiting=False, rejected=True)
        self.start()
        self.call(CATALOG, expected=503)
        self.atom_basis(scope(), expected=503)
        generation = self.stage(STARTUP, self.inputs["stream.jsonl"])
        self.call(
            STARTUP + "/commit", {"generation": generation}, expected=409
        )
        self.call(ATOM + "/discard", {"generation": generation}, expected=403)
        self.call(
            STARTUP + "/discard",
            {"generation": generation},
            credential=ATOM,
            expected=403,
        )
        self.call(
            STARTUP + "/discard",
            {"generation": generation, "instance_id": "foreign"},
            expected=403,
        )
        for caller in ("C21", "C46", "C111", "C0111", None):
            status, _ = request(
                self.socket,
                STARTUP + "/discard",
                {
                    "generation": generation,
                    "instance_id": self.instance,
                },
                CREDENTIALS[STARTUP][2],
                caller=caller,
            )
            self.assertEqual(status, 403)
        for route in (
            "/database/write",
            "/database/read",
            "/database",
            "/database/rebuild-publication",
            "/database/graph-publication",
            STARTUP,
            ATOM,
        ):
            for caller, _, token in CREDENTIALS.values():
                status, _ = request(
                    self.socket,
                    route,
                    {"instance_id": self.instance},
                    token,
                    caller=caller,
                )
                self.assertEqual(status, 403, (route, caller))
        self.assertEqual(
            self.call(STARTUP + "/discard", {"generation": generation})[
                "status"
            ],
            "discarded",
        )
        self.commit(STARTUP, generation, expected=409)

    def test_cold_activation_rolls_back_and_retries(self):
        self.start()
        stream = self.inputs["stream.jsonl"]
        generation = self.stage(STARTUP, stream)
        for key, value in (
            ("selection", None),
            ("instance_id", "foreign"),
            ("model_pin", [self.header["model_pin"][0], "0" * 64, "0" * 64]),
        ):
            receipt = self.seal(
                STARTUP,
                generation,
                {
                    "catalog": self.catalog,
                    "capture": {**self.header, key: value},
                },
                expected=403,
            )
            self.assertEqual(receipt["code"], "database_grant_denied")
        for key, value in (
            ("manifest_ref", "AN-S-1@9"),
            ("manifest_sha256", "f" * 64),
            ("structure_snapshot", "/foreign/structure.json"),
        ):
            capture = {
                **self.header,
                "selection": {**self.header["selection"], key: value},
            }
            self.seal(
                STARTUP,
                generation,
                {"catalog": self.catalog, "capture": capture},
                expected=403,
            )
        self.seal(
            STARTUP,
            generation,
            {
                "capture": self.header,
                "catalog": {
                    **self.catalog,
                    "structure": self.catalog["structure"] + " ",
                },
            },
        )
        self.assertIn(
            "Runtime pin",
            self.commit(STARTUP, generation, expected=400)["message"],
        )
        self.call(CATALOG, expected=503)

        generation = self.stage(STARTUP, stream + b"{}\n")
        self.seal(
            STARTUP,
            generation,
            {"capture": self.header, "catalog": self.catalog},
        )
        self.commit(STARTUP, generation, expected=400)
        self.call(CATALOG, expected=503)
        self.stop()
        self.start(fixture=True, awaiting=False)
        status, response = request(
            self.socket,
            "/database/read",
            {
                "instance_id": self.instance,
                "sql": "SELECT table_name FROM information_schema.tables WHERE table_name IN "
                "('applicable_model', 'project_structure', 'int_lifecycle_generation', "
                "'atoms', 'source_generations', 'c115_model_pin')",
            },
        )
        self.assertEqual((status, response), (200, {"result": {"rows": []}}))
        self.stop()

        self.start()
        pins = self.startup()
        self._assert_started_catalog(pins)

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

    def test_full_reconciliation_and_selected_checkpoint_restart(self):
        self.start()
        startup = self.startup()
        full_scope = scope(full=True)
        full = self.atom_basis(full_scope)
        generation = self.stage(ATOM, self.inputs["stream.jsonl"])
        self.seal(ATOM, generation, self.atom_submission(full, full_scope))
        self.assertEqual(self.commit(ATOM, generation)["atom_epoch"], 2)
        self.stop()
        self.start()
        self.call(CATALOG, expected=503)
        restarted = self.startup()
        self.assertEqual(
            restarted["catalog_generation"], startup["catalog_generation"]
        )
        self.assertEqual(restarted["atom_epoch"], 3)

    def test_current_delta_stale_commit_rollback_and_scope(self):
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
        self.seal(
            ATOM, replay, self.atom_submission(new_basis, selected_scope)
        )
        self.assertEqual(
            self.commit(ATOM, replay, expected=409)["code"],
            "publication_state_conflict",
        )
        self.assertEqual(self.atom_basis(selected_scope), new_basis)
        self._assert_moved_atom_scope()

    def _assert_bad_delta_rejected(self, pins, selected_scope, basis):
        submission = self.atom_submission(basis, selected_scope)
        delta = self.inputs["delta.jsonl"]
        bad = delta.replace(
            b'"context": {"container": {"component": "C00"}}',
            b'"context": {"template": "epic", "container": {"component": "C00"}}',
            1,
        )
        self.assertNotEqual(bad, delta)
        generation = self.stage(ATOM, bad)
        self.seal(ATOM, generation, submission)
        failure = self.commit(ATOM, generation, expected=400)
        self.assertEqual(failure["scope"], [self.added])
        self.assertEqual(failure["generation"], generation)
        self.assertIn("direct Component containment", failure["message"])
        self.assertEqual(self.atom_basis(selected_scope), basis)
        self.assertEqual(self.lookup(pins, "AN-S-2"), [])
        return submission, delta

    def _assert_moved_atom_scope(self):
        old_directory, _ = self.added.rsplit("/", 1)
        new_directory = f"{self.control}/moved"
        moved = self.atom_basis(
            scope(
                event("move", old_directory, new_directory),
                directories=[new_directory],
            )
        )
        self.assertEqual(
            moved["capture"]["paths"], sorted([old_directory, new_directory])
        )
        self.assertEqual(moved["capture"]["prior"]["paths"], [self.added])
        self.assertEqual(
            self.atom_basis(scope(full=True))["capture"]["operation"],
            "capture",
        )

    def _assert_atom_scope_filtering(self):
        self.assertIsNone(
            self.atom_basis(scope(event("create", new_path="pkg/example.py")))[
                "capture"
            ]
        )
        generated = f"{self.control}/000_ANECHOIC_framework/AN-S-123.md"
        self.assertIsNone(
            self.atom_basis(scope(event("create", new_path=generated)))[
                "capture"
            ]
        )
        self.atom_basis(
            scope(event("create", new_path=f"{self.control}/../foreign")),
            expected=400,
        )
        self.atom_basis(
            scope(
                event("create", new_path=self.added),
                directories=[self.control],
            ),
            expected=400,
        )
        root_goal = "AN-S-9-SPEC-PROJECT_GOAL--goal.md"
        self.assertEqual(
            self.atom_basis(scope(event("create", new_path=root_goal)))[
                "capture"
            ]["paths"],
            [root_goal],
        )

    def test_archive_uses_committed_pending_scope(self):
        self.start()
        pins = self.startup("foreground.jsonl")
        archive_scope = scope(archive=True)
        archive = self.atom_basis(archive_scope)
        self.assertEqual(
            archive["capture"]["paths"], [f"{self.control}/09_archived"]
        )
        self.assertEqual(self.lookup(pins, "AN-S-3", 1), [])
        self.atom_basis(scope(full=True), expected=409)
        self.atom_basis(
            scope(event("update", new_path=self.added), archive=True),
            expected=400,
        )
        generation = self.stage(ATOM, self.inputs["archive.jsonl"])
        self.seal(
            ATOM, generation, self.atom_submission(archive, archive_scope)
        )
        self.assertEqual(self.commit(ATOM, generation)["atom_epoch"], 2)
        self.assertIsNone(self.atom_basis(archive_scope)["capture"])
        [(generation, path)] = self.lookup(pins, "AN-S-3", 1)
        self.assertEqual(generation, pins["catalog_generation"])
        self.assertTrue(path.startswith(f"{self.control}/09_archived/"))

    def test_rebuild_grants_scope_rollback_and_result_remap(self):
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
                    "stream_sha256": digest
                    or hashlib.sha256(stream).hexdigest(),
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
            call(
                REBUILD + "/discard", {"generation": wrong_scope}, expected=409
            )
            seal(atoms, b"", expected=400)

            return atoms, good

        atoms, good = check_rebuild_basis()

        inline = {"result_delivery": "inline"}
        atom_id = self.workbench(
            "run", ["SELECT count(*) FROM atoms"], inline
        )["result"]["query_id"]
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
                self.workbench("page", [independent, 0], inline)["result"][
                    "rows"
                ],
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

    def _check_rebuild_admission(self, basis, call):
        self.assertEqual(
            basis("realization_graph", expected=400)["message"],
            "Realization Graph is disabled",
        )
        self.assertIn(
            "Unknown Workbench rebuild target",
            basis("unknown", expected=400)["message"],
        )
        for route, payload, token in (
            (
                REBUILD_BASIS,
                {"target": "all"},
                REBUILD_CREDENTIALS[REBUILD][2],
            ),
            (
                REBUILD + "/commit",
                {"generation": str(uuid4())},
                REBUILD_CREDENTIALS[REBUILD_BASIS][2],
            ),
            (REBUILD_BASIS, {"target": "all"}, WORKBENCH_TOKEN),
        ):
            self.assertEqual(
                call(route, payload, token=token, expected=403)["code"],
                "database_grant_denied",
            )
        call(
            REBUILD_BASIS,
            {"target": "all", "instance_id": "foreign"},
            expected=403,
        )
        call(REBUILD_BASIS, {"target": "all"}, caller="C111", expected=403)
        call(
            REBUILD + "/stage",
            {
                "generation": str(uuid4()),
                "instance_id": "foreign",
                "ordinal": 0,
                "payload": [10],
            },
            expected=403,
        )

    def test_graph_rebuild_keeps_atoms_structure_and_unrelated_results(self):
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
                call(
                    REBUILD_BASIS, {"target": "_anechoic_import_cache.sources"}
                )["graph"]["force_parse"]
            )

            return basis

        basis = check_graph_basis()

        inline = {"result_delivery": "inline"}

        def interface(operation, **kwargs):
            return self.workbench("interface_call", [operation, kwargs])[
                "result"
            ]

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
            self.assertEqual(
                fetched["query_id"], applied["result_ids"][graph_id]
            )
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

    def _graph_rebuild_config(self):
        config = self.workbench_config()
        config["publication"]["realization_options"] = {}
        config["grants"] += [
            {"component": caller, "token": token, "operations": [operation]}
            for caller, operation, token in REBUILD_CREDENTIALS.values()
        ]
        return config

    @unittest.skipUnless(
        os.environ.get("C115_ACCEPTANCE_ORACLE")
        and os.environ.get("C115_DECLARED_CONTENT_CONTROL"),
        "no pinned Current facts",
    )
    def test_current_header_audit_and_observation(self):
        current = json.loads(
            Path(os.environ["C115_ACCEPTANCE_ORACLE"]).read_bytes()
        )
        self.assertEqual(
            current["source_commit"],
            "34ff806b0b7b3192f61b24f72f7474e5d22b3c19",
        )
        self.assertEqual(current["schema_mode"]["effective"], 2)
        self._check_observation_digests(current)
        config = self.workbench_config()
        grants = {
            **REBUILD_CREDENTIALS,
            "/database/atom-audit-basis": (
                "C45",
                "atom_audit_basis",
                "A" * 32,
            ),
            "/database/atom-audit-publication": (
                "C45",
                "atom_audit_publication",
                "B" * 32,
            ),
        }
        config["grants"] += [
            {"component": c, "token": t, "operations": [operation]}
            for c, operation, t in grants.values()
        ]
        self.start(config=config, profile="declared")

        def call(path, values, status=200, credential=None):
            base = (
                path
                if path in grants or path in CREDENTIALS
                else path.rsplit("/", 1)[0]
            )
            token = credential or (grants | CREDENTIALS)[base][2]
            code, payload = request(
                self.socket,
                path,
                {"instance_id": self.instance, **values},
                token,
                caller="C45",
            )
            self.assertEqual(code, status, (path, payload))
            return payload.get("result", payload.get("error"))

        def publish(
            base,
            submission,
            source=b"",
            facts=None,
            *,
            stage_status=200,
            commit_status=200,
        ):
            return self._publish_observation(
                call,
                base,
                submission,
                source,
                facts,
                stage_status=stage_status,
                commit_status=commit_status,
            )

        def facts(
            *,
            watcher=None,
            live=False,
            runtime=False,
            audit=(),
            rows=(),
            content=None,
        ):
            return {
                "watcher": watcher,
                "live_runs": live,
                "runtime_diagnostics": runtime,
                "audit_roles": list(audit),
                "declared_content": content is not None,
            }, [*(content or []), *rows]

        declarations = json.loads(
            Path(os.environ["C115_DECLARED_CONTENT_CONTROL"]).read_bytes()
        )["native"]

        def content(case, only=None):
            return self._declared_observation_content(declarations, case, only)

        inline = {"result_delivery": "inline"}

        def run(sql):
            reply = self.workbench("run", [sql], inline)
            self.assertIn("result", reply, (sql, reply))
            return reply["result"]

        def check_atoms(case):
            reported = run(
                "SELECT column_name,data_type FROM information_schema.columns WHERE table_schema='main' "
                "AND table_name='atoms' AND column_name LIKE 'header.%' AND column_name<>'header.relations' ORDER BY ordinal_position"
            )
            self.assertEqual(reported["rows"], current[case]["schema"])
            selected = run(
                "SELECT to_json(a)::VARCHAR FROM main.atoms a ORDER BY reference"
            )
            self.assertEqual(
                [json.loads(row[0]) for row in selected["rows"]],
                current[case]["rows"],
            )

        startup = {"capture": self.header, "catalog": self.catalog}
        publish(
            STARTUP, startup, self.inputs["stream.jsonl"], commit_status=400
        )
        publish(
            STARTUP,
            startup,
            self.inputs["stream.jsonl"],
            facts(watcher="snapshot", content=content("startup")),
        )
        check_atoms("startup")
        old_atom = run(
            'SELECT count(*) FROM atoms WHERE "content.summary" IS NOT NULL'
        )["query_id"]
        independent = run("SELECT 99")["query_id"]

        audit_base = "/database/atom-audit-basis"
        audit_pub = "/database/atom-audit-publication"
        call(
            audit_base,
            {"mode": "full"},
            status=403,
            credential=WORKBENCH_TOKEN,
        )
        full = call(audit_base, {"mode": "full", "limit": 1})
        self.assertEqual(len(full["rows"]), 1)
        audit_roles = self._observation_audit_roles(current)
        receipt = publish(
            audit_pub, {"basis": full["basis"]}, facts=facts(audit=audit_roles)
        )
        self.assertFalse(receipt["pending"])
        older_seed = call(audit_base, {"mode": "full"})

        area = scope(event("create", new_path=self.added))
        atom = self.atom_basis(area)
        watch = next(
            row for row in current["watcher"] if row["operation"] == "create"
        )
        publish(
            ATOM,
            self.atom_submission(atom, area),
            self.inputs["delta.jsonl"],
            facts(
                watcher="delta",
                rows=[["change_log", watch]],
                content=content("full", only=self.added),
            ),
        )
        check_atoms("delta")
        self.assertEqual(
            self.workbench("page", [old_atom, 0], inline)["result"]["rows"],
            [[2]],
        )
        self.assertEqual(
            self.workbench("page", [independent, 0], inline)["result"]["rows"],
            [[99]],
        )
        self.assertEqual(
            run("SELECT operation,new_path FROM ops.change_log")["rows"],
            [["create", self.added]],
        )

        lagged = publish(
            audit_pub,
            {"basis": older_seed["basis"]},
            facts=facts(audit=audit_roles),
        )
        self.assertTrue(lagged["pending"])
        pending = call(audit_base, {"mode": "delta"})
        self.assertEqual(pending["basis"]["coverage"], [self.added])
        self.assertEqual(len(pending["rows"]), 1)
        full = call(audit_base, {"mode": "full"})
        issue_rows = [
            [role, row]
            for role in audit_roles
            for row in current["audit"][role]
        ]
        publish(
            audit_pub,
            {"basis": full["basis"]},
            facts=facts(audit=audit_roles, rows=issue_rows),
        )
        publish(
            audit_pub,
            {"basis": pending["basis"]},
            facts=facts(audit=audit_roles),
            stage_status=409,
        )

        def read_audit(role):
            return sorted(run(f"SELECT * FROM main.{role}")["rows"], key=repr)

        for role in audit_roles:
            self.assertEqual(
                read_audit(role), sorted(current["audit"][role], key=repr)
            )
        self.assertEqual(
            run("SELECT count(*) FROM mrt.issues_atoms")["rows"], [[0]]
        )

        self._check_observation_rebuilds(
            current, call, run, publish, facts, inline
        )

        self.assertEqual(
            self.workbench("page", [independent, 0], inline)["result"]["rows"],
            [[99]],
        )

        full_source = (
            Path(os.environ["C115_ACCEPTANCE_ORACLE"])
            .with_name("current-full-refresh.jsonl")
            .read_bytes()
        )
        self.assertEqual(
            hashlib.sha256(full_source).hexdigest(),
            current["full_refresh_sha256"],
        )
        candidate = call(REBUILD_BASIS, {"target": "all"})
        snapshot_rows = (
            [["change_log", row] for row in current["watcher"]]
            + [["live_runs", row] for row in current["live_runs"]]
            + [
                ["runtime_diagnostics", row]
                for row in current["runtime_diagnostics"]
            ]
            + issue_rows
        )
        replaced = publish(
            REBUILD,
            {"basis": candidate["basis"]},
            full_source,
            facts(
                watcher="snapshot",
                live=True,
                runtime=True,
                audit=audit_roles,
                rows=snapshot_rows,
                content=content("full"),
            ),
        )
        independent = replaced["result_ids"][independent]
        check_atoms("delta")
        for role in audit_roles:
            self.assertEqual(
                read_audit(role), sorted(current["audit"][role], key=repr)
            )
        self.assertEqual(
            run("SELECT operation FROM ops.change_log ORDER BY observed_at")[
                "rows"
            ],
            [[row["operation"]] for row in current["watcher"]],
        )
        self.assertEqual(
            run("SELECT * FROM ops.live_runs")["rows"], current["live_runs"]
        )
        self.assertEqual(
            run("SELECT * FROM ops.runtime_observations")["rows"],
            current["runtime_diagnostics"],
        )

        audit_target = "atom_parse_issues"
        basis = call(REBUILD_BASIS, {"target": audit_target})
        publish(
            REBUILD,
            {"basis": basis["basis"]},
            facts=facts(audit=[audit_target]),
        )
        self.assertEqual(read_audit(audit_target), [])
        self.assertEqual(
            read_audit("atom_schema_issues"),
            sorted(current["audit"]["atom_schema_issues"], key=repr),
        )

        before = call(REBUILD_BASIS, {"target": "all"})
        changed_header = run(
            'SELECT "header.context.container.component" FROM atoms ORDER BY reference'
        )
        watch_id = run(
            "SELECT operation FROM ops.change_log ORDER BY observed_at"
        )
        publish(
            REBUILD,
            {"basis": before["basis"]},
            self.inputs["stream.jsonl"],
            facts(
                watcher="snapshot",
                live=True,
                runtime=True,
                content=content("startup"),
            ),
            commit_status=400,
        )
        self.assertEqual(call(REBUILD_BASIS, {"target": "all"}), before)
        check_atoms("delta")
        self._check_retained_observations((changed_header, watch_id), inline)
        self.assertEqual(
            self.workbench("page", [independent, 0], inline)["result"]["rows"],
            [[99]],
        )

    def _check_retained_observations(self, observations, inline):
        for retained in observations:
            self.assertEqual(
                self.workbench("page", [retained["query_id"], 0], inline)[
                    "result"
                ]["rows"],
                retained["rows"],
            )

    def _check_observation_digests(self, current):
        for name, digest in current["capture_sha256"].items():
            self.assertEqual(
                hashlib.sha256(self.inputs[name]).hexdigest(), digest
            )

    @staticmethod
    def _observation_audit_roles(current):
        return sorted(
            role
            for role in current["audit"]
            if role != "atom_duplicate_revision_issues"
        )

    def _declared_observation_content(self, declarations, case, only=None):
        rows = declarations[case]
        if only is not None:
            rows = [row for row in rows if f"{row[0]}/{row[1]}" == only]
        return [
            ["declared_content_schema", declarations["schema"]],
            *[["declared_content_row", row] for row in rows],
        ]

    def _check_observation_rebuilds(
        self, current, call, run, publish, facts, inline
    ):
        for target, role, coverage, sql in (
            (
                "ops.change_log",
                "change_log",
                {"watcher": "snapshot"},
                "SELECT operation FROM ops.change_log ORDER BY observed_at",
            ),
            (
                "ops.live_runs",
                "live_runs",
                {"live": True},
                "SELECT * FROM ops.live_runs",
            ),
            (
                "ops.runtime_observations",
                "runtime_diagnostics",
                {"runtime": True},
                "SELECT * FROM ops.runtime_observations",
            ),
        ):
            basis = call(REBUILD_BASIS, {"target": target})
            data = [
                [role, row]
                for row in current["watcher" if role == "change_log" else role]
            ]
            old = run(sql)
            fresh = publish(
                REBUILD,
                {"basis": basis["basis"]},
                facts=facts(**coverage, rows=data),
            )
            value = run(sql)["rows"]
            expected = (
                [[row["operation"]] for row in current["watcher"]]
                if role == "change_log"
                else current[role]
            )
            self.assertEqual(value, expected)
            self.assertEqual(
                self.workbench(
                    "page",
                    [fresh["result_ids"][old["query_id"]], 0],
                    inline,
                )["result"]["rows"],
                value,
            )
            covered_empty = call(REBUILD_BASIS, {"target": target})
            publish(
                REBUILD,
                {"basis": covered_empty["basis"]},
                facts=facts(**coverage),
            )
            self.assertEqual(run(sql)["rows"], [])

    def _publish_observation(
        self,
        call,
        base,
        submission,
        source=b"",
        facts=None,
        *,
        stage_status=200,
        commit_status=200,
    ):
        prefix = b""
        if facts is not None:
            coverage, rows = facts
            frames = [
                ["publication_facts", coverage],
                *rows,
                ["publication_facts_end", None],
            ]
            prefix = b"".join(
                json.dumps(frame).encode() + b"\n" for frame in frames
            )
        payload = prefix + source
        generation = str(uuid4())
        parts = [payload[i : i + 613] for i in range(0, len(payload), 613)]
        for ordinal, part in enumerate(parts):
            call(
                base + "/stage",
                {
                    "generation": generation,
                    "ordinal": ordinal,
                    "payload": list(part),
                },
            )
        sealed = call(
            base + "/seal",
            {
                "generation": generation,
                "part_count": len(parts),
                "byte_count": len(payload),
                "stream_sha256": hashlib.sha256(payload).hexdigest(),
                "fact_prefix": facts is not None,
                "submission": submission,
            },
            stage_status,
        )
        if stage_status != 200:
            return sealed
        return call(
            base + "/commit", {"generation": generation}, commit_status
        )

    @unittest.skipUnless(
        os.environ.get("C115_DECLARED_CONTENT_CONTROL"),
        "no pinned Content oracle",
    )
    def test_strict_declared_content_without_audit_credentials(self):
        control = Path(os.environ["C115_DECLARED_CONTENT_CONTROL"])
        declarations = json.loads(control.read_bytes())
        self.start(config=self.workbench_config(), profile="declared")
        startup = {"capture": self.header, "catalog": self.catalog}
        inline = {"result_delivery": "inline"}

        def publish(
            route,
            submission,
            source,
            case,
            *,
            watcher=None,
            status=200,
            rows=None,
        ):
            facts = {
                "watcher": watcher,
                "live_runs": False,
                "runtime_diagnostics": False,
                "audit_roles": [],
                "declared_content": case is not None,
            }
            prefix = [["publication_facts", facts]]
            if case is not None:
                prefix += [["declared_content_schema", case["schema"]]]
                prefix += [["declared_content_row", row] for row in rows]
            prefix += [["publication_facts_end", None]]
            payload = (
                b"".join(
                    json.dumps(frame).encode() + b"\n" for frame in prefix
                )
                + source
            )
            generation = self.stage(route, payload)
            self.call(
                route + "/seal",
                {
                    "generation": generation,
                    "part_count": 2,
                    "byte_count": len(payload),
                    "stream_sha256": hashlib.sha256(payload).hexdigest(),
                    "fact_prefix": True,
                    "submission": submission,
                },
            )
            return self.commit(route, generation, status)

        source = self.inputs["stream.jsonl"]
        selected = declarations["selected"]
        expanded = declarations["expanded"]
        publish(STARTUP, startup, source, None, watcher="snapshot", status=400)
        publish(
            STARTUP,
            startup,
            source,
            selected,
            rows=selected["startup"],
            status=400,
        )
        publish(
            STARTUP,
            startup,
            source,
            selected,
            watcher="snapshot",
            status=400,
            rows=[],
        )
        wrong_digest = deepcopy(selected["startup"])
        wrong_digest[0][2] = "0" * 64
        publish(
            STARTUP,
            startup,
            source,
            selected,
            watcher="snapshot",
            status=400,
            rows=wrong_digest,
        )
        publish(
            STARTUP,
            startup,
            source,
            selected,
            watcher="snapshot",
            rows=selected["startup"],
        )
        audit_status, _ = request(
            self.socket,
            "/database/atom-audit-basis",
            {"instance_id": self.instance, "mode": "full"},
            WORKBENCH_TOKEN,
            caller="C45",
        )
        self.assertEqual(audit_status, 403)

        sql = (
            'SELECT "content.claim.formal_claim" FROM atoms ORDER BY reference'
        )
        old = self.workbench("run", [sql], inline)["result"]
        self.assertEqual(old["rows"], [[None]])
        self.assertEqual(
            self.workbench(
                "run",
                ["SELECT count(*) FROM mrt.atom_graph_relations"],
                inline,
            )["result"]["rows"],
            [[2]],
        )
        area = scope(event("create", new_path=self.added))
        basis = self.atom_basis(area)
        delta = self.atom_submission(basis, area)
        source = self.inputs["delta.jsonl"]
        delta_row = next(
            row
            for row in selected["full"]
            if f"{row[0]}/{row[1]}" == self.added
        )
        publish(ATOM, delta, source, expanded, status=400, rows=[delta_row])
        self.assertEqual(self.atom_basis(area), basis)
        publish(ATOM, delta, source, selected, rows=[delta_row])
        self.assertEqual(
            self.workbench("page", [old["query_id"], 0], inline)["result"][
                "rows"
            ],
            [[None], [None]],
        )

        area = scope(full=True)
        basis = self.atom_basis(area)
        full_source = control.parent.joinpath(
            "current-full-refresh.jsonl"
        ).read_bytes()
        publish(
            ATOM,
            self.atom_submission(basis, area),
            full_source,
            expanded,
            rows=expanded["full"],
        )
        rows = [
            [row[3]["content.claim.formal_claim"]] for row in expanded["full"]
        ]
        self.assertEqual(
            self.workbench("page", [old["query_id"], 0], inline)["result"][
                "rows"
            ],
            rows,
        )

    def test_native_profile_required_facts_and_query_log_remap(self):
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
            self.workbench(
                "run", ['SELECT "content.claim" FROM atoms'], inline
            )["error"]["code"],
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
            basis = self.call(
                REBUILD_BASIS, {"target": "ops.query_log_records"}
            )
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
            self.workbench("page", [independent_id, 0], inline)["result"][
                "rows"
            ],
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

    def _native_profile_config(self):
        config = self.workbench_config()
        config["grants"] += [
            {"component": c, "operations": [operation], "token": token}
            for c, operation, token in REBUILD_CREDENTIALS.values()
        ]
        invalid = deepcopy(config)
        invalid["grants"] += [
            {"component": "C45", "operations": [op], "token": letter * 32}
            for op, letter in (
                ("atom_audit_basis", "A"),
                ("atom_audit_publication", "B"),
            )
        ]
        self.start(config=invalid, profile="native", rejected=True)
        return config

    def test_selected_requires_observed_header_mode(self):
        config = self.workbench_config()
        config["publication"]["selection"].setdefault(
            "parameters", {}
        ).setdefault("runtime", {})["iwe_console"] = {"schema_mode": 1}
        self.start(config=config, profile="native", rejected=True)
