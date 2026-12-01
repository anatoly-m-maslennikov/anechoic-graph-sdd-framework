"""Exercise the standalone Beta process with C115-owned fixtures."""
import http.client
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time
import unittest


class UnixConnection(http.client.HTTPConnection):
    def __init__(self, path):
        super().__init__("private", timeout=3)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(self.path))


def request(path, route, payload, grant=None):
    connection = UnixConnection(path)
    headers = {"Content-Type": "application/json"}
    if grant is not None:
        headers["Authorization"] = f"Bearer {grant}"
    try:
        connection.request("POST", route, json.dumps(payload), headers)
        response = connection.getresponse()
        return response.status, json.loads(response.read())
    finally:
        connection.close()


class ProcessBoundary(unittest.TestCase):
    def test_unsafe_socket_is_rejected_before_database_open(self):
        with tempfile.TemporaryDirectory(prefix="an-db-beta-", dir="/private/tmp") as tmp:
            root = Path(tmp)
            grant = root / "grant"
            grant.write_text("private-test-grant", encoding="utf-8")
            grant.chmod(0o600)
            root.chmod(0o755)
            database = root / "project.duckdb"
            result = subprocess.run(
                [
                    os.environ["DB_KERNEL_BETA_BINARY"], str(database), str(root / "s"),
                    "project-a", str(grant), os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                ],
                capture_output=True,
                timeout=5,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(database.exists())

    def test_missing_extension_does_not_start_the_server(self):
        with tempfile.TemporaryDirectory(prefix="an-db-beta-", dir="/private/tmp") as tmp:
            root = Path(tmp)
            grant = root / "grant"
            grant.write_text("private-test-grant", encoding="utf-8")
            grant.chmod(0o600)
            extensions = root / "empty-extensions"
            extensions.mkdir()
            result = subprocess.run(
                [os.environ["DB_KERNEL_BETA_BINARY"], str(root / "project.duckdb"),
                 str(root / "s"), "project-a", str(grant), str(extensions)],
                capture_output=True,
                timeout=10,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((root / "s").exists())

    def test_private_socket_and_transactions(self):
        with tempfile.TemporaryDirectory(prefix="an-db-beta-", dir="/private/tmp") as tmp:
            root = Path(tmp)
            socket_path = root / "s"
            grant = root / "grant"
            grant.write_text("private-test-grant", encoding="utf-8")
            grant.chmod(0o600)
            process = subprocess.Popen(
                [
                    os.environ["DB_KERNEL_BETA_BINARY"], str(root / "project.duckdb"),
                    str(socket_path), "project-a", str(grant),
                    os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                ]
            )
            try:
                for _ in range(100):
                    if socket_path.exists():
                        break
                    if process.poll() is not None:
                        self.fail("Beta process exited before opening its socket")
                    time.sleep(0.05)
                def write(statements, project="project-a", token="private-test-grant"):
                    return request(socket_path, "/database/write", {"instance_id": project, "statements": statements}, token)
                def read(sql, project="project-a"):
                    return request(socket_path, "/database/read", {"instance_id": project, "sql": sql})

                statements = [
                    {"sql": "CREATE TABLE facts(i INTEGER)", "parameters": []},
                    {"sql": "INSERT INTO facts VALUES (?)", "parameters": [4]},
                ]
                self.assertEqual(write(statements), (200, {"result": {"executed": 2}}))
                self.assertEqual(read("SELECT i FROM facts"), (200, {"result": {"rows": [[4]]}}))
                settings = read("SELECT current_setting('temp_directory'), current_setting('enable_external_access'), current_setting('autoinstall_known_extensions'), current_setting('autoload_known_extensions')")[1]["result"]["rows"][0]
                self.assertEqual(settings, [str(root / "project.duckdb.tmp"), False, False, False])
                nested = [
                    {"sql": "CREATE TABLE batches(ordinal BIGINT, payload VARCHAR)", "parameters": []},
                    {"sql": "INSERT INTO batches SELECT part.ordinal, part.payload FROM unnest(?::STRUCT(ordinal BIGINT, payload VARCHAR)[]) AS t(part)",
                     "parameters": [[{"ordinal": 0, "payload": "standalone"}]]},
                ]
                self.assertEqual(write(nested), (200, {"result": {"executed": 2}}))
                self.assertEqual(read("SELECT ordinal, payload FROM batches"), (200, {"result": {"rows": [[0, "standalone"]]}}))
                status, body = request(socket_path, "/database", {
                    "instance_id": "project-a", "operation": "run", "args": ["SELECT i FROM facts"],
                    "kwargs": {"page_size": 1, "result_delivery": "inline"},
                })
                self.assertEqual(status, 200)
                result = body["result"]
                self.assertEqual(result["rows"], [[4]])
                status, body = request(socket_path, "/database", {
                    "instance_id": "project-a", "operation": "page", "args": [result["query_id"], 0],
                    "kwargs": {"page_size": 1, "result_delivery": "inline"},
                })
                self.assertEqual((status, body["result"]["rows"]), (200, [[4]]))
                failed = [
                    {"sql": "INSERT INTO facts VALUES (5)", "parameters": []},
                    {"sql": "INSERT INTO absent VALUES (6)", "parameters": []},
                ]
                self.assertIn("error", write(failed)[1])
                self.assertEqual(read("SELECT i FROM facts")[1]["result"]["rows"], [[4]])
                self.assertIn("error", read("SELECT i FROM facts", "project-b")[1])
                self.assertIn("error", read("INSERT INTO facts VALUES (8); SELECT i FROM facts")[1])
                self.assertIn("error", read("SELECT * FROM read_csv('/etc/passwd')")[1])
                self.assertEqual(read("SELECT i FROM facts")[1]["result"]["rows"], [[4]])
                self.assertEqual(write(statements, token="wrong")[0], 403)
            finally:
                process.terminate()
                process.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
