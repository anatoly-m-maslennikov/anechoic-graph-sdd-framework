"""Startup and admission cases for standalone C115 fixtures."""

from copy import deepcopy

from test_process import request
from c115_test_contract import (
    ATOM,
    CATALOG,
    CREDENTIALS,
    STARTUP,
    event,
    scope,
)


def run_runtime_binding_and_route_separation(self):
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
        lambda config: config["grants"][0]["operations"].append("transaction"),
        lambda config: config["grants"][0].update(component="C111"),
        lambda config: config["grants"][0].update(component="C46"),
        lambda config: config["grants"][1].update(
            token=config["grants"][0]["token"]
        ),
        lambda config: config["grants"][-1]["operations"].append("run_save"),
    ):
        config = deepcopy(self.config)
        mutation(config)
        self.start(config=config, rejected=True)
    self.start(awaiting=False, rejected=True)
    self.start()
    self.call(CATALOG, expected=503)
    self.atom_basis(scope(), expected=503)
    generation = self.stage(STARTUP, self.inputs["stream.jsonl"])
    self.call(STARTUP + "/commit", {"generation": generation}, expected=409)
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
        self.call(STARTUP + "/discard", {"generation": generation})["status"],
        "discarded",
    )
    self.commit(STARTUP, generation, expected=409)


def run_cold_activation_rolls_back_and_retries(self):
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


def run_full_reconciliation_and_selected_checkpoint_restart(self):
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


def run_archive_uses_committed_pending_scope(self):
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
    self.seal(ATOM, generation, self.atom_submission(archive, archive_scope))
    self.assertEqual(self.commit(ATOM, generation)["atom_epoch"], 2)
    self.assertIsNone(self.atom_basis(archive_scope)["capture"])
    [(generation, path)] = self.lookup(pins, "AN-S-3", 1)
    self.assertEqual(generation, pins["catalog_generation"])
    self.assertTrue(path.startswith(f"{self.control}/09_archived/"))


def run_selected_requires_observed_header_mode(self):
    config = self.workbench_config()
    config["publication"]["selection"].setdefault("parameters", {}).setdefault(
        "runtime", {}
    )["iwe_console"] = {"schema_mode": 1}
    self.start(config=config, profile="native", rejected=True)
