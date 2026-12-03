"""Support frozen Atom publication replay."""

import base64
import json
import os
import shutil
import subprocess
import time
from pathlib import Path


class AtomReplayPart2:
    def _publish_case(self):
        self.test.assertEqual(
            self.reference["response_json"],
            json.loads(self.artifacts["response_body"]),
        )
        if self.startup or self.position:
            self.statements = [
                {
                    "sql": "INSERT INTO ops.capture_uploads VALUES (?::UUID, 1, ?)",
                    "parameters": [self.generation, self.submission],
                },
                {
                    "sql": "INSERT INTO stg.capture_parts VALUES (?::UUID, 0, from_base64(?))",
                    "parameters": [
                        self.generation,
                        base64.b64encode(self.stream).decode("ascii"),
                    ],
                },
            ]
            self.test.assertEqual(
                self.request(
                    self.sock,
                    "/database/write",
                    {
                        "instance_id": self.instance,
                        "statements": self.statements,
                    },
                    self.secret,
                ),
                (200, {"result": {"executed": 2}}),
            )
        self.verify_staged(self.generation, self.submission, self.stream)
        self.start = time.perf_counter_ns()
        self.status, self.raw_body = self.raw_request(
            self.sock,
            self.reference["route"],
            self.artifacts["request_body"],
            self.secret,
        )
        self.elapsed = time.perf_counter_ns() - self.start
        self.test.assertEqual(
            (self.status, self.raw_body),
            (self.reference["status"], self.artifacts["response_body"]),
        )
        self.body = json.loads(self.raw_body)
        self.after = self.compare_snapshot(self.case["after"])
        self._, self.page = self.request(
            self.sock,
            "/database",
            {
                "instance_id": self.instance,
                "operation": "page",
                "args": [self.result_id, 1],
                "kwargs": {"page_size": 1, "result_delivery": "inline"},
            },
        )
        self.test.assertEqual(
            self.page["result"]["rows"], [[self.initial_atoms[1][0]]]
        )
        self.observations.append(
            {
                "case": self.case["case"],
                "status": self.status,
                "body": self.body,
                "elapsed_ns": self.elapsed,
                "before_queries": self.before,
                "after_queries": self.after,
            }
        )

    def _launch(self):
        self.root = Path(self.tmp)
        self.baseline = (
            self.startup["before_database"]
            if self.startup
            else f"{self.cases[0]['before']}/project.duckdb"
        )
        if self.startup:
            self.test.assertEqual(
                self.hashes[self.baseline],
                self.startup["before_database_sha256"],
            )
        self.db, self.sock, self.grant = (
            self.root / "project.duckdb",
            self.root / "s",
            self.root / "grant",
        )
        self.test.assertFalse(
            Path(str(self.packet / self.baseline) + ".wal").exists()
        )
        shutil.copyfile(self.pinned(self.baseline), self.db)
        self.test.assertEqual(self.digest(self.db), self.hashes[self.baseline])
        self.secret = "disposable-fixture-grant"
        self.grant.write_text(self.secret)
        self.grant.chmod(384)
        self.launched = time.perf_counter_ns()
        self.process = subprocess.Popen(
            [
                str(self.binary),
                "--fixture-grant",
                str(self.db),
                str(self.sock),
                self.instance,
                str(self.grant),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                *(["--await-startup"] if self.startup else []),
            ]
        )
        self.compared_files.add(self.baseline)

    def _load_packet(self):
        self.packet = Path(os.environ["C115_ATOM_PACKET"])
        self.ledger = self.packet / "sha256.txt"
        self.ledger_hash = os.environ["C115_ATOM_PACKET_SHA256"]
        self.test.assertEqual(self.digest(self.ledger), self.ledger_hash)
        self.hashes = {}
        for loop_line in self.ledger.read_text().splitlines():
            self.line = loop_line
            self.expected, self.name = self.line.split("  ", 1)
            self.path = Path(self.name)
            self.test.assertFalse(
                self.path.is_absolute() or ".." in self.path.parts
            )
            self.hashes[self.path.as_posix()] = self.expected
        self.manifest = json.loads(self.pinned("manifest.json").read_text())
        self.cases = self.manifest["ordered_cases"]
        self.test.assertEqual(
            [case["case"] for case in self.cases],
            ["01-archive", "02-duplicate", "03-recovery", "04-relation"],
        )
        self.startup = self.manifest.get("startup")

    def _load_manifest(self):
        if "provider_identity" in self.manifest:
            self.name = self.manifest["provider_identity"]
            self.test.assertEqual(
                self.hashes[self.name],
                self.manifest["provider_identity_sha256"],
            )
            self.pinned(self.name)
        self.instance = self.manifest["instance_id"]
        self.binary = Path(os.environ["DB_KERNEL_BETA_BINARY"])
        self.observations = []
        self.startup_observation = None
        self.pin_atoms = f"{self.cases[0]['before']}/outcomes.json"
        self.initial_atoms = json.loads(
            self.pinned(self.pin_atoms).read_text()
        )["atoms"]["rows"]
        self.test.assertEqual(len(self.initial_atoms), 2)
        self.compared_files = {"manifest.json"}

    def _report(self):
        for loop_name in sorted(self.compared_files):
            self.name = loop_name
            self.pinned(self.name)
        self.test.assertEqual(self.digest(self.ledger), self.ledger_hash)
        self.test.assertEqual(len(self.observations), len(self.cases))
        print(
            "C115_ATOM_REPLAY="
            + json.dumps(
                {
                    "packet_sha256": self.ledger_hash,
                    "binary_sha256": self.digest(self.binary),
                    "source_commit": self.manifest["source_commit"],
                    "startup_ns": self.startup_ns,
                    "project_manifest": self.manifest["manifest_ref"],
                    "startup_publication": self.startup_observation,
                    "standalone_checks": [
                        "DuckPGQ REFERENCES",
                        "retained Result paging",
                    ],
                    "cases": self.observations,
                },
                sort_keys=True,
            ),
            flush=True,
        )
