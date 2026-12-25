"""Exercise owner creation, existing database and scoped queries in one process."""

import hashlib
import http.client
import json
import os
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path


class UnixConnection(http.client.HTTPConnection):
    def __init__(self, path):
        super().__init__("private", timeout=10)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(10)
        self.sock.connect(str(self.path))


def request(path, token, operation, sql=None, route="/database"):
    connection = UnixConnection(path)
    body = {
        "instance_id": path.stem,
        "operation": operation,
        "args": [] if sql is None else [sql],
        "kwargs": {"result_delivery": "inline"} if operation == "run" else {},
    }
    try:
        connection.request(
            "POST",
            route,
            json.dumps(body),
            {
                "Content-Type": "application/json",
                "X-Anechoic-Component": "C45",
                "Authorization": "Bearer " + token,
            },
        )
        response = connection.getresponse()
        return response.status, json.loads(response.read())
    finally:
        connection.close()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class MultiDatabase(unittest.TestCase):
    def test_create_open_query_and_refusals(self):
        binary = Path(os.environ["C115_TEST_BINARY"]).resolve(strict=True)
        generation = Path(os.environ["C115_TEST_GENERATION"]).resolve(
            strict=True
        )
        extension = Path(os.environ["C115_TEST_EXTENSION_DIRECTORY"]).resolve(
            strict=True
        )
        with tempfile.TemporaryDirectory(
            prefix="c115-multi-", dir="/private/tmp"
        ) as tmp:
            root = Path(tmp).resolve()
            dbdir, sockdir = root / "db", root / "sock"
            dbdir.mkdir(mode=0o700)
            sockdir.mkdir(mode=0o700)
            created, existing = (
                dbdir / "created.duckdb",
                dbdir / "existing.duckdb",
            )
            shutil.copyfile(generation, existing)
            before = digest(existing)
            tokens = {"A": "a" * 32, "B": "b" * 32}
            entries = []
            for name, path, create in (
                ("A", created, True),
                ("B", existing, False),
            ):
                grant = root / (name + ".json")
                grant.write_text(
                    json.dumps(
                        {
                            "instance_id": name,
                            "grants": [
                                {
                                    "component": "C45",
                                    "token": tokens[name],
                                    "operations": [
                                        "check",
                                        "run",
                                        "page",
                                        "pin",
                                        "unpin",
                                        "drop",
                                    ],
                                }
                            ],
                        }
                    )
                )
                grant.chmod(0o600)
                entries.append(
                    {
                        "instance_id": name,
                        "database": str(path),
                        "socket": str(sockdir / (name + ".sock")),
                        "grant_file": str(grant),
                        "create": create,
                    }
                )
            config = root / "config.json"
            config.write_text(
                json.dumps(
                    {
                        "extension_directory": str(extension),
                        "databases": entries,
                    }
                )
            )
            config.chmod(0o600)
            parked = dbdir / "parked.duckdb"
            existing.rename(parked)
            missing = subprocess.run(
                [str(binary), "--databases", str(config)],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=30,
            )
            self.assertNotEqual(missing.returncode, 0)
            self.assertFalse(created.exists())
            self.assertFalse(
                any(Path(entry["socket"]).exists() for entry in entries)
            )
            parked.rename(existing)
            sockdir.chmod(0o755)
            unsafe = subprocess.run(
                [str(binary), "--databases", str(config)],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=30,
            )
            self.assertNotEqual(unsafe.returncode, 0)
            self.assertFalse(created.exists())
            sockdir.chmod(0o700)
            process = subprocess.Popen(
                [str(binary), "--databases", str(config)],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            stderr = process.stderr
            assert stderr is not None
            try:
                deadline = time.monotonic() + 30
                while not all(
                    Path(entry["socket"]).exists() for entry in entries
                ):
                    if process.poll() is not None:
                        self.fail(
                            "server exited during startup: "
                            + stderr.read().decode()
                        )
                    if time.monotonic() >= deadline:
                        self.fail("server did not open both sockets")
                    time.sleep(0.05)
                a, b = (Path(entry["socket"]) for entry in entries)
                status, value = request(
                    a, tokens["A"], "run", "SELECT 42 AS value"
                )
                self.assertEqual(status, 200)
                self.assertEqual(value["result"]["rows"], [[42]])
                status, value = request(
                    b,
                    tokens["B"],
                    "run",
                    "SELECT reference FROM atoms ORDER BY reference",
                )
                self.assertEqual(status, 200)
                self.assertEqual(value["result"]["rows"], [["AN-S-001"]])
                self.assertEqual(
                    request(b, tokens["A"], "run", "SELECT 1")[0], 403
                )
                self.assertEqual(
                    request(
                        b, tokens["B"], "run", "SELECT 1", "/database/write"
                    )[0],
                    403,
                )
                self.assertEqual(
                    request(
                        b,
                        tokens["B"],
                        "run",
                        "CREATE TABLE denied (n INTEGER)",
                    )[1]["error"]["code"],
                    "query_error",
                )
                self.assertIsNone(process.poll())
            finally:
                process.terminate()
                process.wait(timeout=10)
                stderr.close()
            self.assertTrue(created.is_file())
            self.assertEqual(digest(existing), before)
            created_before = digest(created)
            for entry in entries:
                Path(entry["socket"]).unlink(missing_ok=True)
            refused = subprocess.run(
                [str(binary), "--databases", str(config)],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=30,
            )
            self.assertNotEqual(refused.returncode, 0)
            self.assertEqual(digest(created), created_before)
            self.assertEqual(digest(existing), before)


if __name__ == "__main__":
    unittest.main()
