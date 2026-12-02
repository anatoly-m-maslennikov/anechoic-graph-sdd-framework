"""Exercise both L0 clients against a private Unix socket."""

from hashlib import sha256
from http.server import BaseHTTPRequestHandler
import json
from pathlib import Path
import socketserver
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import Mock

from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub import (
    DatabaseGrant,
    KernelRead,
    KernelReadError,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_WRITE.kernel_write__pub import (
    KernelWrite,
    KernelWriteError,
    PublicationUpload,
)

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    ATOM_AUDIT_PUBLICATION_PATH,
)


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.server.requests.append(
            (
                self.path,
                self.headers.get("Authorization"),
                json.loads(
                    self.rfile.read(int(self.headers["Content-Length"]))
                ),
            )
        )
        status, body = self.server.responses.pop(0)
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *_args):
        pass


class KernelWriteTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.path = Path(self.temp.name) / "db.sock"
        self.server = socketserver.UnixStreamServer(str(self.path), Handler)
        self.server.requests = []
        self.server.responses = []
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.thread.join)
        self.addCleanup(self.server.shutdown)

    def test_authorized_batch_and_unchanged_read(self):
        self.server.responses = [
            (200, {"result": {"executed": 2}}),
            (200, {"result": {"rows": [[42]]}}),
        ]
        statements = [
            {"sql": "INSERT INTO x VALUES (?)", "parameters": [42]},
            {"sql": "DELETE FROM x WHERE v = ?", "parameters": [1]},
        ]
        client = KernelWrite(
            self.path, "project", write_grant="secret", timeout=2
        )
        self.assertEqual(2, client.execute(statements))
        self.assertEqual(
            [[42]],
            KernelRead(self.path, "project", timeout=2).select("SELECT 42"),
        )
        self.assertEqual(
            (
                "/database/write",
                "Bearer secret",
                {"instance_id": "project", "statements": statements},
            ),
            self.server.requests[0],
        )
        self.assertEqual(
            (
                "/database/read",
                None,
                {"instance_id": "project", "sql": "SELECT 42"},
            ),
            self.server.requests[1],
        )

    def test_reads_atom_audit_pages_on_one_job(self):
        basis = {"job_id": "job", "atom_epoch": 2}
        self.server.responses = [
            (200, {"result": {"basis": basis, "rows": [], "next": "path"}}),
            (200, {"result": {"basis": basis, "rows": [], "next": None}}),
        ]
        client = KernelRead(
            self.path,
            "project",
            timeout=2,
            grant=DatabaseGrant("C45", "project", "audit-reader"),
        )
        page = client.atom_audit_basis("delta")
        final = client.atom_audit_basis(
            "delta", cursor=(page["basis"]["job_id"], page["next"])
        )
        self.assertEqual(final["basis"], basis)
        self.assertIsNone(final["next"])
        first = {"instance_id": "project", "mode": "delta"}
        self.assertEqual(
            self.server.requests,
            [
                ("/database/atom-audit-basis", "Bearer audit-reader", first),
                (
                    "/database/atom-audit-basis",
                    "Bearer audit-reader",
                    {**first, "job_id": "job", "after": "path"},
                ),
            ],
        )

    def test_rejection_and_invalid_count(self):
        self.server.responses = [
            (403, {"error": {"message": "Denied"}}),
            (200, {"result": {"executed": 0}}),
            (200, {"error": {"message": "Read denied"}}),
        ]
        client = KernelWrite(
            self.path, "project", write_grant="secret", timeout=2
        )
        with self.assertRaisesRegex(KernelWriteError, "Denied"):
            client.execute([])
        with self.assertRaisesRegex(KernelWriteError, "invalid write count"):
            client.execute([{"sql": "SELECT 1", "parameters": []}])
        with self.assertRaisesRegex(KernelReadError, "Read denied"):
            KernelRead(self.path, "project", timeout=2).select("SELECT 1")
        self.assertEqual(3, len(self.server.requests))

    def test_grant_required(self):
        with self.assertRaisesRegex(ValueError, "grant"):
            KernelWrite(self.path, "project", write_grant="")


class PublicationUploadTests(unittest.TestCase):
    def test_retries_identical_bytes_and_seals_the_concatenated_stream(self):
        generation = "test"
        writer = Mock(instance_id="project")
        writer._write.side_effect = [
            KernelWriteError("first stage receipt lost"),
            {"status": "staged", "generation": generation},
            {"status": "staged", "generation": generation},
            {"status": "sealed", "generation": generation},
        ]
        upload = PublicationUpload(writer, "/rebuild", generation)
        graph = b"a" * 65535 + b"\n"
        atom = b"null\n"
        upload.append(iter([graph[:-1]]))
        upload.append(iter([graph[-1:], atom]))
        upload.seal({"basis": {}})
        calls = writer._write.call_args_list
        self.assertEqual(calls[0], calls[1])
        self.assertEqual(calls[0].args[0]["payload"], list(graph))
        self.assertEqual(calls[2].args[0]["payload"], list(atom))
        self.assertEqual(
            calls[3].args[0],
            {
                "instance_id": "project",
                "generation": generation,
                "submission": {"basis": {}},
                "part_count": 2,
                "byte_count": len(graph) + len(atom),
                "stream_sha256": sha256(graph + atom).hexdigest(),
            },
        )

    def test_audit_seal_includes_facts_and_checks_commit_basis(self):
        writer = Mock(instance_id="project")
        basis = {"job_id": "job", "atom_epoch": 5}
        expected = {"status": "ready", **basis, "pending": True}
        writer._write.side_effect = [
            {"status": "staged", "generation": "audit"},
            {"status": "sealed", "generation": "audit"},
            expected,
            {**expected, "atom_epoch": 6},
        ]
        upload = PublicationUpload(
            writer, ATOM_AUDIT_PUBLICATION_PATH, "audit"
        )
        prefix = (
            b'["publication_facts",{"watcher":null,"live_runs":false,'
            b'"runtime_diagnostics":false,"audit_roles":["atom_parse_issues",'
            b'"atom_schema_issues","atom_declared_carrier_issues",'
            b'"atom_physical_carrier_issues"]}]\n["publication_facts_end",null]\n'
        )
        upload.append([prefix])
        upload.seal({"basis": basis}, fact_prefix=True)
        seal = writer._write.call_args.args[0]
        self.assertIs(seal["fact_prefix"], True)
        self.assertEqual(seal["stream_sha256"], sha256(prefix).hexdigest())
        self.assertEqual(seal["submission"], {"basis": basis})
        self.assertEqual(upload.commit(audit_basis=basis), expected)
        with self.assertRaisesRegex(
            KernelWriteError, "Invalid Atom audit commit receipt"
        ):
            upload.commit(audit_basis=basis)

    def test_empty_rebuild_seals_without_staging(self):
        writer = Mock(instance_id="project")
        writer._write.return_value = {"status": "sealed", "generation": "test"}
        upload = PublicationUpload(writer, "/rebuild", "test")
        upload.seal({"basis": {}})
        body = writer._write.call_args.args[0]
        self.assertEqual(writer._write.call_count, 1)
        self.assertEqual(body["part_count"], 0)
        self.assertEqual(body["byte_count"], 0)
        self.assertEqual(body["stream_sha256"], sha256(b"").hexdigest())


if __name__ == "__main__":
    unittest.main()
