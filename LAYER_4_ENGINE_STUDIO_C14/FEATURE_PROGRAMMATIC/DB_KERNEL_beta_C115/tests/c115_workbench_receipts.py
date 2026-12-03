"""Selected Workbench receipt checks for the standalone C115 fixtures."""

from copy import deepcopy

from c115_test_contract import (
    ATOM,
    CATALOG,
    SAVE_TOKEN,
    WORKBENCH,
    WORKBENCH_TOKEN,
    event,
    scope,
)


def check_workbench_receipts(self):
    self.start(config=self.workbench_config())
    pins = self.startup()
    sql = 'SELECT reference, "content.summary" FROM atoms ORDER BY reference'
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
        self.assertEqual(op("page", [initial["query_id"], 0], inline), initial)
        generation = self.stage(ATOM, delta)
        self.seal(ATOM, generation, submission)
        self.assertEqual(self.commit(ATOM, generation)["atom_epoch"], 2)
        self.assertEqual(op("page", [initial["query_id"], 0], inline), initial)

    check_atom_retry()

    def check_preview_export():
        preview = op(
            "run",
            [sql],
            {**inline, "preview": 1, "cursor_position": 7, "save": False},
        )
        self.assertEqual(preview["rows"], initial["rows"])
        self.assertEqual(preview["row_count"], 1)
        export = op("page", [initial["query_id"], 0], {"result_format": "csv"})
        export_file = self.socket.parent / export["result_file"]["path"]
        self.assertEqual(
            export_file.read_bytes(),
            b'"reference","content.summary"\r\n"AN-S-1","Example"\r\n',
        )
        self.assertEqual(export_file.stat().st_mode & 0o777, 0o600)

    check_preview_export()

    def check_saves():
        self.workbench("run", [sql], {**inline, "save": True}, expected=403)
        self.workbench("run", [sql], inline, token=SAVE_TOKEN, expected=403)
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
        page = op("page", [saved_run["query_id"], 0], {**inline, "grid": grid})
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
            self.assertEqual(op("load", [saved["saved_query_id"]])["sql"], sql)

    save_and_replay_view()

    self._check_view_management(interface, refs)

    self._check_query_log(interface)


def check_frozen_receipts(self):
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
                self.assertEqual(selected["result"]["query_id"], selected_id)
                current["result"]["query_id"] = selected_id
            self.assertEqual(selected, current)
