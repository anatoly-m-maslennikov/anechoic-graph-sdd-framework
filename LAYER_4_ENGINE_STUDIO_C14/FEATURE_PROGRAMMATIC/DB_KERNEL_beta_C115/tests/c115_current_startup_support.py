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
