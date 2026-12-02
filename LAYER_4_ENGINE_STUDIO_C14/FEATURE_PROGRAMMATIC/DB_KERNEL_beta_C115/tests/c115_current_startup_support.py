"""Fixture setup and publication helpers for Current startup tests."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time


class CurrentStartupSupport:
    def setUp(self):
        self.specimen = Path(os.environ["C115_CURRENT_STARTUP_SPECIMEN"])
        expected = os.environ["C115_CURRENT_STARTUP_SHA256"]
        ledger = (self.specimen / "sha256.txt").read_bytes()
        self.assertEqual(hashlib.sha256(ledger).hexdigest(), expected)
        self.specimens = {}
        for line in ledger.decode().splitlines():
            digest, name = line.split("  ", 1)
            self.assertIn(
                name,
                {"submission.json", "bound-submission.json", "stream.jsonl"},
            )
            data = (self.specimen / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
            self.specimens[name] = data
        self.header = json.loads(self.specimens["bound-submission.json"])
        self.stream = self.specimens["stream.jsonl"].decode()
        self.instance = self.header["instance_id"]
        self.root = Path(
            self.enterContext(
                tempfile.TemporaryDirectory(
                    dir="/private/tmp", prefix="c115-native-"
                )
            )
        )
        self.socket = self.root / "s"
        self.database = self.root / "project.duckdb"
        self.grant = self.root / "grant"
        self.token = "disposable-native-startup-fixture-token"
        self.grant.write_text(self.token)
        self.grant.chmod(0o600)
        self.addCleanup(self.stop)

    def start(self, *, await_startup=True, fixture=True):
        self.process = subprocess.Popen(
            [
                os.environ["DB_KERNEL_BETA_BINARY"],
                *(["--fixture-grant"] if fixture else []),
                str(self.database),
                str(self.socket),
                self.instance,
                str(self.grant),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                *(["--await-startup"] if await_startup else []),
            ]
        )
        for _ in range(150):
            if self.socket.exists() or self.process.poll() is not None:
                break
            time.sleep(0.02)
        self.assertTrue(self.socket.exists())

    def stop(self):
        process = getattr(self, "process", None)
        if process is not None and process.poll() is None:
            process.terminate()
            process.wait(timeout=5)
        self.socket.unlink(missing_ok=True)

    def stage(self, header, stream):
        from test_process import request

        generation = os.urandom(16).hex()
        commands = [
            ("CREATE SCHEMA IF NOT EXISTS ops", []),
            ("CREATE SCHEMA IF NOT EXISTS stg", []),
            (
                "CREATE TABLE IF NOT EXISTS ops.capture_uploads(generation UUID, part_count BIGINT, submission VARCHAR)",
                [],
            ),
            (
                "CREATE TABLE IF NOT EXISTS stg.capture_parts(generation UUID, ordinal BIGINT, payload BLOB)",
                [],
            ),
            (
                "INSERT INTO ops.capture_uploads VALUES (?::UUID, 1, ?)",
                [generation, header],
            ),
            (
                "INSERT INTO stg.capture_parts VALUES (?::UUID, 0, encode(?))",
                [generation, stream],
            ),
        ]
        status, response = request(
            self.socket,
            "/database/write",
            {
                "instance_id": self.instance,
                "statements": [
                    {"sql": sql, "parameters": values}
                    for sql, values in commands
                ],
            },
            self.token,
        )
        self.assertEqual(status, 200, response)
        return generation

    def publish(self, header, stream):
        from test_process import request

        generation = self.stage(header, stream)
        return request(
            self.socket,
            "/database/startup-publication",
            {"generation": generation},
            self.token,
        )

    def read(self, sql):
        from test_process import request

        return request(
            self.socket,
            "/database/read",
            {"instance_id": self.instance, "sql": sql},
        )

    def rejected(self, header, stream, message):
        status, response = self.publish(header, stream)
        self.assertEqual(status, 400, response)
        self.assertIn(message, response["error"]["message"])
        self.assertEqual(self.read("SELECT 1")[0], 503)

    def _run_current_wire_with_null_selection(self):
        self.start()
        header = self.specimens["submission.json"].decode()
        self.assertEqual(
            self.publish(header, self.stream),
            (200, {"result": {"accepted": True}}),
        )
        self.assertEqual(
            self.read("SELECT reference FROM main.atoms"),
            (200, {"result": {"rows": [["AN-S-1"]]}}),
        )

    def _run_bound_selection_rolls_back_and_pins_model(self):
        self.start()
        header = json.dumps(self.header)
        self.rejected(
            header, self.stream + "{}\n", "did not match any variant"
        )
        self.stop()
        self.start(await_startup=False)
        self.assertEqual(
            self.read(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_name IN ('atoms', 'source_generations', 'c115_model_pin')"
            ),
            (200, {"result": {"rows": []}}),
        )
        self.stop()
        self.start()
        self.assertEqual(
            self.publish(header, self.stream),
            (200, {"result": {"accepted": True}}),
        )
        self.stop()
        self.start()
        different = json.loads(header)
        different["model_pin"][2] = "f" * 64
        self.rejected(
            json.dumps(different),
            self.stream,
            "Project or Model binding differs",
        )
        self.assertEqual(
            self.publish(header, self.stream),
            (200, {"result": {"accepted": True}}),
        )
        self.assertEqual(
            self.read(
                "SELECT model_path, digest, generation_digest FROM ops.c115_model_pin"
            ),
            (200, {"result": {"rows": [self.header["model_pin"]]}}),
        )

    def _run_rejects_foreign_project_manifest_and_model_reference(self):
        self.start()
        for key, value, message in (
            ("instance_id", "f" * 64, "Project or Model binding differs"),
            ("root", "/foreign", "Project or Model binding differs"),
            ("manifest_sha256", "f" * 64, "Manifest binding differs"),
            ("manifest_ref", "AN-S-1@99", "Manifest binding differs"),
            (
                "structure_snapshot",
                "/foreign/structure.json",
                "Project or Model binding differs",
            ),
        ):
            with self.subTest(key=key):
                selection = {**self.header["selection"], key: value}
                self.rejected(
                    json.dumps({**self.header, "selection": selection}),
                    self.stream,
                    message,
                )

    def _run_rejects_malformed_and_foreign_status(self):
        self.start()
        raw, remaining = self.stream.split("\n", 1)
        domains = json.loads(raw)[1]
        header = json.dumps(self.header)
        for changed, message in (
            ({**domains, "X": ["active"]}, "unknown field"),
            ({**domains, "P": "active"}, "invalid type"),
            (
                {**domains, "T": ["active", "active"]},
                "Invalid Atom capture Status domain",
            ),
            (
                {**domains, "S": ["archived"]},
                "outside its capture family domain",
            ),
        ):
            with self.subTest(message=message):
                self.rejected(
                    header,
                    json.dumps(["status_domains", changed]) + "\n" + remaining,
                    message,
                )

    def _run_rejects_ticket_status_on_a_spec_carrier(self):
        self.start()
        frames = [json.loads(line) for line in self.stream.splitlines()]
        atom = next(
            frame[1] for frame in frames if frame and frame[0] == "atoms"
        )
        atom["status"] = atom["header_json"]["state"]["status"] = "done"
        changed_stream = "".join(json.dumps(frame) + "\n" for frame in frames)
        self.rejected(
            json.dumps(self.header),
            changed_stream,
            "outside its capture family domain",
        )

    def _run_scoped_runtime_still_blocks_pre_ready_writes(self):
        from test_process import request

        self.grant.write_text(
            json.dumps(
                {
                    "instance_id": self.instance,
                    "grants": [
                        {
                            "component": "C68",
                            "token": self.token,
                            "operations": ["transaction"],
                        }
                    ],
                }
            )
        )
        self.start(fixture=False)
        status, response = request(
            self.socket,
            "/database/write",
            {
                "instance_id": self.instance,
                "statements": [
                    {"sql": "CREATE TABLE premature(i INT)", "parameters": []}
                ],
            },
            self.token,
            caller="C68",
        )
        self.assertEqual(status, 503, response)
