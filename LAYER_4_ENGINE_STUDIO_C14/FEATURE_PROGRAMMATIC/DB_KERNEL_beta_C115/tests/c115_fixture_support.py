"""Shared setup and transport for standalone C115 fixture cases."""

import hashlib
import json
import os
import subprocess
import tempfile
import time
from copy import deepcopy
from pathlib import Path
from uuid import uuid4

from test_process import request
from c115_test_contract import (
    ATOM,
    BASIS,
    CATALOG,
    CREDENTIALS,
    LOOKUP,
    REBUILD,
    REBUILD_CREDENTIALS,
    SAVE_OPERATIONS,
    SAVE_TOKEN,
    STARTUP,
    WORKBENCH,
    WORKBENCH_OPERATIONS,
    WORKBENCH_TOKEN,
)


class FixtureSupport:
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
