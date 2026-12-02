"""Private-copy Current wire replay fixture helpers."""

import tempfile
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from test_process import request


def read_rebuild_artifact(self, artifact, digest):
    stream_path = artifact / "upload-stream.bin"
    submission_path = artifact / "submission.json"
    manifest = artifact / "sha256.txt"
    self.assertEqual(
        digest(manifest),
        os.environ["C115_REBUILD_MANIFEST_SHA256"],
    )
    for line in manifest.read_text(encoding="utf-8").splitlines():
        expected_file_hash, name = line.split("  ", 1)
        if name.startswith("source-after-edit/"):
            path = Path(name)
            self.assertNotIn("..", path.parts)
            self.assertEqual(digest(artifact / path), expected_file_hash)
    self.assertEqual(
        digest(stream_path),
        os.environ["C115_REBUILD_STREAM_SHA256"],
    )
    self.assertEqual(
        digest(submission_path),
        os.environ["C115_REBUILD_SUBMISSION_SHA256"],
    )
    submission = json.loads(submission_path.read_text(encoding="utf-8"))
    return stream_path, submission


def stage_rebuild(self, root, sock, payload, digest):
    artifact = Path(os.environ["C115_REBUILD_ARTIFACT"])
    stream_path, submission = read_rebuild_artifact(self, artifact, digest)
    old_root = str(Path(submission["model_pin"][0]).parent)
    new_root = str(root / "source")
    shutil.copytree(artifact / "source-after-edit", new_root)
    stream = stream_path.read_bytes().replace(
        old_root.encode(), new_root.encode()
    )
    submission["instance_id"] = "frozen"
    submission["model_pin"][0] = submission["model_pin"][0].replace(
        old_root, new_root, 1
    )
    generation = payload["generation"]
    statements = [
        {
            "sql": "CREATE SCHEMA IF NOT EXISTS stg",
            "parameters": [],
        },
        {
            "sql": "CREATE SCHEMA IF NOT EXISTS ops",
            "parameters": [],
        },
        {
            "sql": "CREATE TABLE IF NOT EXISTS stg.capture_parts (generation UUID NOT NULL, ordinal BIGINT NOT NULL CHECK (ordinal >= 0), payload BLOB NOT NULL, PRIMARY KEY (generation, ordinal))",
            "parameters": [],
        },
        {
            "sql": "CREATE TABLE IF NOT EXISTS ops.capture_uploads (generation UUID PRIMARY KEY, part_count BIGINT NOT NULL CHECK (part_count >= 0), submission VARCHAR NOT NULL)",
            "parameters": [],
        },
        {
            "sql": "INSERT INTO stg.capture_parts VALUES (?::UUID, 0, from_base64(?))",
            "parameters": [
                generation,
                base64.b64encode(stream).decode("ascii"),
            ],
        },
        {
            "sql": "INSERT INTO ops.capture_uploads VALUES (?::UUID, 1, ?)",
            "parameters": [
                generation,
                json.dumps(submission, separators=(",", ":")),
            ],
        },
    ]
    stage_started = time.perf_counter_ns()
    staged_status, staged_body = request(
        sock,
        "/database/write",
        {
            "instance_id": "frozen",
            "statements": statements,
        },
        "disposable-fixture-grant",
    )
    staged = {
        "elapsed_ns": time.perf_counter_ns() - stage_started,
        "status": staged_status,
        "body": staged_body,
        "original_stream_sha256": digest(stream_path),
        "rebound_stream_sha256": hashlib.sha256(stream).hexdigest(),
    }
    self.assertEqual(staged_status, 200, staged_body)
    self.assertEqual(
        staged_body,
        {"result": {"executed": len(statements)}},
    )
    return staged


def normalize(self, body, ids):
    if "result" not in body:
        return body
    result = dict(body["result"])
    if "query_id" in result:
        result["query_id"] = ids[result["query_id"]]
    if "result_ids" in result:
        replacement_ids = result["result_ids"]
        self.assertEqual(
            len(set(replacement_ids.values())), len(replacement_ids)
        )
        for new in replacement_ids.values():
            self.assertRegex(new, r"^[a-f0-9]{32}$")
            self.assertNotIn(new, ids)
        result["result_ids"] = {
            ids[old]: f"replacement:{ids[old]}" for old in replacement_ids
        }
    return {"result": result}


def prepare_payload(reference, current_instance, current_ids, beta_ids):
    label = reference["label"]
    payload = json.loads(json.dumps(reference["request_json"]))
    if payload.get("instance_id") == current_instance:
        payload["instance_id"] = "frozen"
    if label == "page":
        current_id = current_ids[payload["args"][0]]
        payload["args"][0] = next(
            q for q, name in beta_ids.items() if name == current_id
        )
    return payload


def replay_records(self, sock, root, captured, digest):
    records = []
    differences = []
    current_instance = next(
        row["request_json"]["instance_id"]
        for row in captured
        if row["label"] == "read-1"
    )
    current_ids, beta_ids = {}, {}

    staged = None
    for reference in captured:
        label = reference["label"]
        payload = prepare_payload(
            reference, current_instance, current_ids, beta_ids
        )
        if label == "incremental-rebuild" and os.environ.get(
            "C115_REBUILD_ARTIFACT"
        ):
            staged = stage_rebuild(self, root, sock, payload, digest)
        start = time.perf_counter_ns()
        status, body = request(
            sock,
            reference["route"],
            payload,
            "disposable-fixture-grant"
            if reference["route"]
            in {"/database/write", "/database/rebuild-publication"}
            else None,
        )
        elapsed = time.perf_counter_ns() - start
        if label in {"run", "graph-run"}:
            current_ids[reference["response_json"]["result"]["query_id"]] = (
                label
            )
            if "result" in body:
                beta_id = body["result"]["query_id"]
                self.assertRegex(beta_id, r"^[a-f0-9]{32}$")
                self.assertNotIn(beta_id, beta_ids)
                beta_ids[beta_id] = label
        same = status == reference["status"] and normalize(
            self, body, beta_ids
        ) == normalize(self, reference["response_json"], current_ids)
        records.append(
            {
                "label": label,
                "status": status,
                "body": body,
                "elapsed_ns": elapsed,
                "same_as_current": same,
            }
        )
        if not same:
            differences.append(label)
    return records, differences, staged


def launch_wire(self, root, source, expected_hash, digest):
    db, sock, grant = (
        root / "project.duckdb",
        root / "s",
        root / "grant",
    )
    shutil.copyfile(source, db)
    self.assertEqual(digest(db), expected_hash)
    grant.write_text("disposable-fixture-grant", encoding="utf-8")
    grant.chmod(0o600)
    launched = time.perf_counter_ns()
    process = subprocess.Popen(
        [
            os.environ["DB_KERNEL_BETA_BINARY"],
            "--fixture-grant",
            str(db),
            str(sock),
            "frozen",
            str(grant),
            os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
        ]
    )
    return process, sock, launched


def wait_for_wire(self, process, sock):
    for _ in range(2000):
        if sock.exists():
            break
        if process.poll() is not None:
            self.fail("wire replay exited before readiness")
        time.sleep(0.005)
    else:
        self.fail("wire replay did not become ready")


def run_replay_captured_wire_on_private_copy(self):
    from c115_wire_cases import launch_wire, replay_records, wait_for_wire

    source = Path(os.environ["C115_FROZEN_DB"])
    capture_path = Path(os.environ["C115_CURRENT_WIRE"])

    def digest(path):
        with path.open("rb") as file:
            return hashlib.file_digest(file, "sha256").hexdigest()

    expected_hash = os.environ["C115_FROZEN_DB_SHA256"]
    self.assertEqual(digest(source), expected_hash)
    self.assertEqual(
        digest(capture_path), os.environ["C115_CURRENT_WIRE_SHA256"]
    )
    self.assertFalse(Path(str(source) + ".wal").exists())
    captured = json.loads(capture_path.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(
        prefix="c115-wire-", dir="/private/tmp"
    ) as tmp:
        root = Path(tmp)
        process, sock, launched = launch_wire(
            self, root, source, expected_hash, digest
        )
        try:
            wait_for_wire(self, process, sock)
            startup_ns = time.perf_counter_ns() - launched
            records, differences, staged = replay_records(
                self, sock, root, captured, digest
            )
            print(
                "C115_WIRE_REPLAY="
                + json.dumps(
                    {
                        "database_sha256": expected_hash,
                        "current_wire_sha256": digest(capture_path),
                        "binary_sha256": digest(
                            Path(os.environ["DB_KERNEL_BETA_BINARY"])
                        ),
                        "records": records,
                        "staged_rebuild": staged,
                        "startup_elapsed_ns": startup_ns,
                        "limits": "sequential replay; connection-local catalog parity not established",
                    },
                    sort_keys=True,
                ),
                flush=True,
            )
        finally:
            process.terminate()
            process.wait(timeout=5)
    self.assertEqual(digest(source), expected_hash)
    self.assertEqual(
        differences, [], "wire differences: " + ", ".join(differences)
    )
