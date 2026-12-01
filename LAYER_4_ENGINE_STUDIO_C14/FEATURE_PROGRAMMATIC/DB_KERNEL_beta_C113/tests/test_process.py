"""Run the private SQL libraries against a separate disposable Beta process."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub import KernelRead, KernelReadError, post_json
from FEATURE_PROGRAMMATIC.DATABASE_READ_WRITE.kernel_write__pub import KernelWrite, KernelWriteError
from FEATURE_PROGRAMMATIC.kernel_http_contract.capture_staging__shared import prepare_capture_staging, stage_capture


class ProcessBoundary(unittest.TestCase):
    def test_unsafe_socket_is_rejected_before_database_open(self):
        with tempfile.TemporaryDirectory(prefix="an-db-beta-", dir="/private/tmp") as tmp:
            root = Path(tmp)
            grant = root / "grant"
            grant.write_text("private-test-grant", encoding="utf-8")
            grant.chmod(0o600)
            root.chmod(0o755)
            database = root / "project.duckdb"
            result = subprocess.run([
                os.environ["DB_KERNEL_BETA_BINARY"], str(database), str(root / "s"),
                "project-a", str(grant), os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
            ], capture_output=True, timeout=5)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(database.exists())

    def test_existing_libraries(self):
        with tempfile.TemporaryDirectory(prefix="an-db-beta-", dir="/private/tmp") as tmp:
            root = Path(tmp)
            socket = root / "s"
            grant = root / "grant"
            grant.write_text("private-test-grant", encoding="utf-8")
            grant.chmod(0o600)
            process = subprocess.Popen([
                os.environ["DB_KERNEL_BETA_BINARY"], str(root / "project.duckdb"),
                str(socket), "project-a", str(grant),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
            ])
            try:
                for _ in range(100):
                    if socket.exists():
                        break
                    if process.poll() is not None:
                        self.fail("Beta process exited before opening its socket")
                    time.sleep(0.05)
                reader = KernelRead(socket, "project-a", timeout=3)
                writer = KernelWrite(socket, "project-a", write_grant="private-test-grant", timeout=3)
                self.assertEqual(writer.execute([
                    {"sql": "CREATE TABLE facts(i INTEGER)", "parameters": []},
                    {"sql": "INSERT INTO facts VALUES (?)", "parameters": [4]},
                ]), 2)
                self.assertEqual(reader.select("SELECT i FROM facts"), [[4]])
                prepare_capture_staging(writer)
                generation = "f0c63270-2d2e-4a31-8917-0cac25d7e9aa"
                stage_capture(writer, generation, "{}", [b"capture frame"])
                self.assertEqual(reader.select("SELECT ordinal, to_base64(payload) FROM stg.capture_parts"), [[0, "Y2FwdHVyZSBmcmFtZQ=="]])
                self.assertEqual(reader.select("SELECT part_count, submission FROM ops.capture_uploads"), [[1, "{}"]])
                status, raw = post_json(socket, 3, "/database", json.dumps({
                    "instance_id": "project-a", "operation": "run", "args": ["SELECT i FROM facts"],
                    "kwargs": {"page_size": 1, "result_delivery": "inline"},
                }), {"Content-Type": "application/json"})
                result = json.loads(raw)["result"]
                self.assertEqual(status, 200)
                self.assertEqual(result["rows"], [[4]])
                status, raw = post_json(socket, 3, "/database", json.dumps({
                    "instance_id": "project-a", "operation": "page", "args": [result["query_id"], 0],
                    "kwargs": {"page_size": 1, "result_delivery": "inline"},
                }), {"Content-Type": "application/json"})
                self.assertEqual(json.loads(raw)["result"]["rows"], [[4]])
                with self.assertRaises(KernelWriteError):
                    writer.execute([
                        {"sql": "INSERT INTO facts VALUES (5)", "parameters": []},
                        {"sql": "INSERT INTO absent VALUES (6)", "parameters": []},
                    ])
                self.assertEqual(reader.select("SELECT i FROM facts"), [[4]])
                with self.assertRaises(KernelReadError):
                    KernelRead(socket, "project-b", timeout=3).select("SELECT i FROM facts")
                with self.assertRaises(KernelWriteError):
                    KernelWrite(socket, "project-a", write_grant="wrong", timeout=3).execute([
                        {"sql": "INSERT INTO facts VALUES (8)", "parameters": []},
                    ])
            finally:
                process.terminate()
                process.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
