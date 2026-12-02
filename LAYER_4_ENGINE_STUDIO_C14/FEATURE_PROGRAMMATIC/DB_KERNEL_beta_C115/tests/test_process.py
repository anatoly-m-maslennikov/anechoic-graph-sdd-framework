"""Exercise the standalone Beta process with C115-owned fixtures."""

import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
import unittest

from c115_current_startup_support import CurrentStartupSupport


class UnixConnection(http.client.HTTPConnection):
    def __init__(self, path, timeout=3):
        super().__init__("private", timeout=timeout)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(self.path))


def raw_request(path, route, payload, grant=None, *, caller=None, timeout=3):
    connection = UnixConnection(path, timeout)
    headers = {"Content-Type": "application/json"}
    if caller is not None:
        headers["X-Anechoic-Component"] = caller
    if grant is not None:
        headers["Authorization"] = f"Bearer {grant}"
    try:
        connection.request("POST", route, payload, headers)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def request(path, route, payload, grant=None, *, caller=None, timeout=3):
    status, body = raw_request(
        path, route, json.dumps(payload), grant, caller=caller, timeout=timeout
    )
    return status, json.loads(body)


class ProcessBoundary(unittest.TestCase):
    def test_scoped_project_and_operations(self):
        from c115_process_boundary import run_scoped_project_and_operations

        run_scoped_project_and_operations(self)

    def test_unsafe_socket_is_rejected_before_database_open(self):
        from c115_process_boundary import (
            run_unsafe_socket_is_rejected_before_database_open,
        )

        run_unsafe_socket_is_rejected_before_database_open(self)

    def test_missing_extension_does_not_start_the_server(self):
        from c115_process_boundary import (
            run_missing_extension_does_not_start_the_server,
        )

        run_missing_extension_does_not_start_the_server(self)

    def test_private_socket_and_transactions(self):
        from c115_process_boundary import run_private_socket_and_transactions

        run_private_socket_and_transactions(self)


SQL = (
    'SELECT reference, "content.summary" FROM atoms '
    "WHERE reference IN ('EX-S-1','EX-T-1') ORDER BY reference"
)
COLUMNS = [
    {"name": "reference", "type": "VARCHAR", "has_values": True},
    {"name": "content.summary", "type": "VARCHAR", "has_values": True},
]


class CapturedProjection(unittest.TestCase):
    def test_two_fixture_projects_and_transaction_recovery(self):
        from c115_projection_cases import (
            run_two_fixture_projects_and_transaction_recovery,
        )

        run_two_fixture_projects_and_transaction_recovery(
            self, request, SQL, COLUMNS
        )

    def _check_fixture_project_rollback(self, run, sockets):
        from c115_projection_cases import _check_fixture_project_rollback

        _check_fixture_project_rollback(self, run, sockets, request)

    def _check_fixture_project_pages(self, run, sockets):
        from c115_projection_cases import _check_fixture_project_pages

        _check_fixture_project_pages(self, run, sockets, request, COLUMNS)

    def _start_fixture_projects(self, root, processes, sockets):
        from c115_projection_cases import _start_fixture_projects

        _start_fixture_projects(self, root, processes, sockets, request)


class WorkbenchParity(unittest.TestCase):
    def test_grid_delivery_bookmarks_and_retained_lifecycle(self):
        from c115_workbench_grid import (
            run_grid_delivery_bookmarks_and_retained_lifecycle,
        )

        run_grid_delivery_bookmarks_and_retained_lifecycle(self)


class WorkspaceParity(unittest.TestCase):
    def test_workspace_revisions_results_and_restart(self):
        from c115_workspace_cases import (
            run_workspace_revisions_results_and_restart,
        )

        run_workspace_revisions_results_and_restart(self)


class HistoricalProjectionReplay(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_HISTORICAL_PROJECTION_CONTROL"),
        "no independent historical Python projection control",
    )
    def test_independent_projection_counts_and_revision_rows(self):
        from c115_historical_projection import (
            run_independent_projection_counts_and_revision_rows,
        )

        run_independent_projection_counts_and_revision_rows(self)


class FrozenProjectProbe(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_FROZEN_DB"), "no frozen database supplied"
    )
    def test_disposable_copy_of_frozen_database(self):
        from c115_frozen_probe import run_disposable_copy_of_frozen_database

        run_disposable_copy_of_frozen_database(self)


class FrozenTiming(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_TIMING"), "timing run not requested"
    )
    def test_repeat_private_snapshot_timings(self):
        from c115_frozen_timing import run_repeat_private_snapshot_timings

        run_repeat_private_snapshot_timings(self)


class FrozenWireReplay(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_CURRENT_WIRE"), "no Current wire capture supplied"
    )
    def test_replay_captured_wire_on_private_copy(self):
        from c115_wire_cases import run_replay_captured_wire_on_private_copy

        run_replay_captured_wire_on_private_copy(self)


class FrozenAtomPublicationReplay(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_ATOM_PACKET"),
        "no Current Atom publication packet supplied",
    )
    def test_ordered_mutations(self):  # noqa: C901 - sequential fixture protocol
        packet = Path(os.environ["C115_ATOM_PACKET"])
        ledger = packet / "sha256.txt"

        def digest(path):
            with path.open("rb") as handle:
                return hashlib.file_digest(handle, "sha256").hexdigest()

        ledger_hash = os.environ["C115_ATOM_PACKET_SHA256"]
        self.assertEqual(digest(ledger), ledger_hash)
        hashes = {}
        for line in ledger.read_text().splitlines():
            expected, name = line.split("  ", 1)
            path = Path(name)
            self.assertFalse(path.is_absolute() or ".." in path.parts)
            hashes[path.as_posix()] = expected

        def pinned(name):
            path = packet / name
            self.assertEqual(digest(path), hashes[Path(name).as_posix()])
            return path

        manifest = json.loads(pinned("manifest.json").read_text())
        cases = manifest["ordered_cases"]
        self.assertEqual(
            [case["case"] for case in cases],
            ["01-archive", "02-duplicate", "03-recovery", "04-relation"],
        )
        startup = manifest.get("startup")
        if "provider_identity" in manifest:
            name = manifest["provider_identity"]
            self.assertEqual(
                hashes[name], manifest["provider_identity_sha256"]
            )
            pinned(name)
        instance = manifest["instance_id"]
        binary = Path(os.environ["DB_KERNEL_BETA_BINARY"])
        observations = []
        startup_observation = None
        pin_atoms = f"{cases[0]['before']}/outcomes.json"
        initial_atoms = json.loads(pinned(pin_atoms).read_text())["atoms"][
            "rows"
        ]
        self.assertEqual(len(initial_atoms), 2)
        compared_files = {"manifest.json"}

        with tempfile.TemporaryDirectory(
            prefix="c115-atom-", dir="/private/tmp"
        ) as tmp:
            root = Path(tmp)
            baseline = (
                startup["before_database"]
                if startup
                else f"{cases[0]['before']}/project.duckdb"
            )
            if startup:
                self.assertEqual(
                    hashes[baseline], startup["before_database_sha256"]
                )
            db, sock, grant = (
                root / "project.duckdb",
                root / "s",
                root / "grant",
            )
            self.assertFalse(Path(str(packet / baseline) + ".wal").exists())
            shutil.copyfile(pinned(baseline), db)
            self.assertEqual(digest(db), hashes[baseline])
            secret = "disposable-fixture-grant"
            grant.write_text(secret)
            grant.chmod(0o600)
            launched = time.perf_counter_ns()
            process = subprocess.Popen(
                [
                    str(binary),
                    "--fixture-grant",
                    str(db),
                    str(sock),
                    instance,
                    str(grant),
                    os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                    *(["--await-startup"] if startup else []),
                ]
            )

            compared_files.add(baseline)

            def verify_staged(generation, submission, stream):
                for sql, rows in (
                    (
                        f"SELECT submission FROM ops.capture_uploads WHERE generation = '{generation}'::UUID",
                        [[submission]],
                    ),
                    (
                        f"SELECT decode(payload) FROM stg.capture_parts WHERE generation = '{generation}'::UUID ORDER BY ordinal",
                        [[stream.decode("utf-8")]],
                    ),
                ):
                    self.assertEqual(
                        request(
                            sock,
                            "/database/read",
                            {"instance_id": instance, "sql": sql},
                        ),
                        (200, {"result": {"rows": rows}}),
                    )

            def compare_snapshot(label):
                checkpoint = f"{label}/project.duckdb"
                outcomes = f"{label}/outcomes.json"
                pinned(checkpoint)
                compared_files.update((checkpoint, outcomes))
                records = json.loads(pinned(outcomes).read_text())
                matched = []
                for key, reference in records.items():
                    observed = request(
                        sock,
                        "/database/read",
                        {"instance_id": instance, "sql": reference["sql"]},
                    )
                    self.assertEqual(
                        observed,
                        (200, {"result": {"rows": reference["rows"]}}),
                        f"{label} {key}",
                    )
                    matched.append(key)
                expected = sorted(
                    [src, target]
                    for src, label, target in records["relations"]["rows"]
                    if label == "REFERENCES"
                )
                graph = """SELECT source, target FROM GRAPH_TABLE(anechoic
                    MATCH (a:Reference)-[e:"REFERENCES"]->(b:Reference)
                    COLUMNS (a.ref AS source, b.ref AS target)) ORDER BY source, target"""
                self.assertEqual(
                    request(
                        sock,
                        "/database/read",
                        {"instance_id": instance, "sql": graph},
                    ),
                    (200, {"result": {"rows": expected}}),
                    label,
                )
                return matched

            try:
                for _ in range(2000):
                    if sock.exists():
                        break
                    self.assertIsNone(
                        process.poll(), "Atom replay exited before readiness"
                    )
                    time.sleep(0.005)
                else:
                    self.fail("Atom replay did not become ready")
                startup_ns = time.perf_counter_ns() - launched
                if startup:
                    name = startup["pre_state"]
                    pre = json.loads(pinned(name).read_text())
                    self.assertFalse(pre["prepared_store_initialized"])
                    self.assertTrue(pre["capture_is_none"])
                    compared_files.add(name)
                    for key in ("submission", "stream"):
                        self.assertEqual(
                            hashes[startup[key]], startup[f"{key}_sha256"]
                        )
                    for key in (
                        "wire",
                        "request_body",
                        "response_body",
                        "submission",
                        "stream",
                    ):
                        pinned(startup[key])
                        compared_files.add(startup[key])
                    reference = json.loads(pinned(startup["wire"]).read_text())
                    request_body = pinned(startup["request_body"]).read_bytes()
                    response_body = pinned(
                        startup["response_body"]
                    ).read_bytes()
                    self.assertEqual(
                        reference["request_json"], json.loads(request_body)
                    )
                    self.assertEqual(
                        reference["response_json"], json.loads(response_body)
                    )
                    self.assertEqual(
                        reference["request_json"],
                        {"generation": startup["generation"]},
                    )
                    self.assertEqual(reference["route"], startup["route"])
                    read_request = {"instance_id": instance, "sql": "SELECT 1"}
                    self.assertEqual(
                        request(sock, "/database/read", read_request)[0], 503
                    )
                    self.assertEqual(
                        raw_request(sock, startup["route"], request_body)[0],
                        403,
                    )
                    missing = {
                        "generation": "00000000-0000-0000-0000-000000000000"
                    }
                    self.assertEqual(
                        request(sock, startup["route"], missing, secret)[0],
                        400,
                    )
                    self.assertEqual(
                        request(sock, "/database/read", read_request)[0], 503
                    )
                    before = time.perf_counter_ns()
                    reply = raw_request(
                        sock, startup["route"], request_body, secret
                    )
                    elapsed = time.perf_counter_ns() - before
                    self.assertEqual(
                        reply, (reference["status"], response_body)
                    )
                    self.assertEqual(
                        hashes[f"{startup['after']}/project.duckdb"],
                        startup["after_database_sha256"],
                    )
                    verify_staged(
                        startup["generation"],
                        pinned(startup["submission"])
                        .read_text()
                        .removesuffix("\n"),
                        pinned(startup["stream"]).read_bytes(),
                    )
                    expected_scopes = next(
                        frame[1]
                        for frame in map(
                            json.loads,
                            pinned(startup["stream"]).read_text().splitlines(),
                        )
                        if isinstance(frame, list)
                        and frame[0] == "deferred_archives"
                    )
                    for sql, rows in (
                        (
                            "SELECT atom_epoch, graph_epoch FROM ops.c115_rebuild_basis",
                            [[1, 0]],
                        ),
                        (
                            "SELECT model_path, digest, generation_digest FROM ops.c115_model_pin",
                            [manifest["model_pin"]],
                        ),
                        (
                            "SELECT capture_mode, deferred FROM ops.source_generations WHERE scope='atoms'",
                            [["foreground", expected_scopes]],
                        ),
                    ):
                        self.assertEqual(
                            request(
                                sock,
                                "/database/read",
                                {"instance_id": instance, "sql": sql},
                            ),
                            (200, {"result": {"rows": rows}}),
                        )
                    matched = compare_snapshot(startup["after"])
                    source_graph = json.loads(
                        pinned(startup["stream"]).read_bytes().splitlines()[-1]
                    )["result"]
                    for table, expected in (
                        (
                            "import_nodes",
                            [row + [None] for row in source_graph["facts"][0]],
                        ),
                        ("module_imports", source_graph["facts"][1]),
                        ("import_edges", source_graph["facts"][2]),
                    ):
                        status, observed = request(
                            sock,
                            "/database/read",
                            {
                                "instance_id": instance,
                                "sql": f"SELECT * FROM {table}",
                            },
                        )
                        self.assertEqual(status, 200)
                        self.assertCountEqual(
                            observed["result"]["rows"], expected
                        )
                    self.assertEqual(
                        request(
                            sock,
                            startup["route"],
                            reference["request_json"],
                            secret,
                        )[0],
                        400,
                    )
                    startup_observation = dict(
                        status=reply[0],
                        body=json.loads(reply[1]),
                        elapsed_ns=elapsed,
                        after_queries=matched,
                        graph_fact_tables=[
                            "import_nodes",
                            "module_imports",
                            "import_edges",
                        ],
                    )

                _, retained = request(
                    sock,
                    "/database",
                    {
                        "instance_id": instance,
                        "operation": "run",
                        "args": [
                            "SELECT reference FROM atoms ORDER BY reference"
                        ],
                        "kwargs": {
                            "page_size": 1,
                            "result_delivery": "inline",
                        },
                    },
                )
                self.assertEqual(
                    retained["result"]["rows"], [[initial_atoms[0][0]]]
                )
                result_id = retained["result"]["query_id"]
                for position, case in enumerate(cases):
                    with self.subTest(case=case["case"]):
                        before = compare_snapshot(case["before"])
                        for label in ("before", "after"):
                            checkpoint = case[f"{label}_database"]
                            self.assertEqual(
                                checkpoint["path"],
                                f"{case[label]}/project.duckdb",
                            )
                            self.assertEqual(
                                hashes[checkpoint["path"]],
                                checkpoint["sha256"],
                            )
                        artifacts = {}
                        for key in (
                            "wire",
                            "submission",
                            "stream",
                            "request_body",
                            "response_body",
                        ):
                            name = case[key]
                            self.assertEqual(
                                hashes[name], case[f"{key}_sha256"]
                            )
                            artifacts[key] = pinned(name).read_bytes()
                            compared_files.add(name)
                        reference = json.loads(artifacts["wire"])
                        submission = (
                            artifacts["submission"]
                            .decode("utf-8")
                            .removesuffix("\n")
                        )
                        stream = artifacts["stream"]
                        generation = case["generation"]
                        self.assertEqual(
                            reference["request_json"],
                            {"generation": generation},
                        )
                        self.assertEqual(
                            reference["request_json"],
                            json.loads(artifacts["request_body"]),
                        )
                        self.assertEqual(
                            reference["response_json"],
                            json.loads(artifacts["response_body"]),
                        )
                        if startup or position:
                            statements = [
                                {
                                    "sql": "INSERT INTO ops.capture_uploads VALUES (?::UUID, 1, ?)",
                                    "parameters": [generation, submission],
                                },
                                {
                                    "sql": "INSERT INTO stg.capture_parts VALUES (?::UUID, 0, from_base64(?))",
                                    "parameters": [
                                        generation,
                                        base64.b64encode(stream).decode(
                                            "ascii"
                                        ),
                                    ],
                                },
                            ]
                            self.assertEqual(
                                request(
                                    sock,
                                    "/database/write",
                                    {
                                        "instance_id": instance,
                                        "statements": statements,
                                    },
                                    secret,
                                ),
                                (200, {"result": {"executed": 2}}),
                            )
                        verify_staged(generation, submission, stream)
                        start = time.perf_counter_ns()
                        status, raw_body = raw_request(
                            sock,
                            reference["route"],
                            artifacts["request_body"],
                            secret,
                        )
                        elapsed = time.perf_counter_ns() - start
                        self.assertEqual(
                            (status, raw_body),
                            (reference["status"], artifacts["response_body"]),
                        )
                        body = json.loads(raw_body)
                        after = compare_snapshot(case["after"])
                        _, page = request(
                            sock,
                            "/database",
                            {
                                "instance_id": instance,
                                "operation": "page",
                                "args": [result_id, 1],
                                "kwargs": {
                                    "page_size": 1,
                                    "result_delivery": "inline",
                                },
                            },
                        )
                        self.assertEqual(
                            page["result"]["rows"], [[initial_atoms[1][0]]]
                        )
                        observations.append(
                            dict(
                                case=case["case"],
                                status=status,
                                body=body,
                                elapsed_ns=elapsed,
                                before_queries=before,
                                after_queries=after,
                            )
                        )
            finally:
                process.terminate()
                process.wait(timeout=5)
        for name in sorted(compared_files):
            pinned(name)
        self.assertEqual(digest(ledger), ledger_hash)
        self.assertEqual(len(observations), len(cases))
        print(
            "C115_ATOM_REPLAY="
            + json.dumps(
                dict(
                    packet_sha256=ledger_hash,
                    binary_sha256=digest(binary),
                    source_commit=manifest["source_commit"],
                    startup_ns=startup_ns,
                    project_manifest=manifest["manifest_ref"],
                    startup_publication=startup_observation,
                    standalone_checks=[
                        "DuckPGQ REFERENCES",
                        "retained Result paging",
                    ],
                    cases=observations,
                ),
                sort_keys=True,
            ),
            flush=True,
        )


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(
    os.environ.get("C115_CURRENT_STARTUP_SPECIMEN"),
    "no verified Current startup specimen supplied",
)
class CurrentStartupWire(CurrentStartupSupport, unittest.TestCase):
    def test_current_wire_with_null_selection(self):
        self._run_current_wire_with_null_selection()

    def test_bound_selection_rolls_back_and_pins_model(self):
        self._run_bound_selection_rolls_back_and_pins_model()

    def test_rejects_foreign_project_manifest_and_model_reference(self):
        self._run_rejects_foreign_project_manifest_and_model_reference()

    def test_rejects_malformed_and_foreign_status(self):
        self._run_rejects_malformed_and_foreign_status()

    def test_rejects_ticket_status_on_a_spec_carrier(self):
        self._run_rejects_ticket_status_on_a_spec_carrier()

    def test_scoped_runtime_still_blocks_pre_ready_writes(self):
        self._run_scoped_runtime_still_blocks_pre_ready_writes()
