"""Timing checks on fresh private frozen database copies."""

import json
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import time

from test_process import request


def measure_timed_queries(self, sock, sql):
    records = [None, None]
    barrier = threading.Barrier(3)

    def timed(label, route, payload):
        before = time.perf_counter_ns()
        status, body = request(sock, route, payload)
        return {
            "label": label,
            "route": route,
            "request_json": payload,
            "status": status,
            "response_json": body,
            "elapsed_ns": time.perf_counter_ns() - before,
        }

    def read(index):
        try:
            barrier.wait(timeout=10)
            records[index] = timed(
                f"read-{index + 1}",
                "/database/read",
                {"instance_id": "frozen", "sql": sql},
            )
        except Exception as error:
            records[index] = {"failure": repr(error)}

    threads = [
        threading.Thread(target=read, args=(index,)) for index in range(2)
    ]
    for thread in threads:
        thread.start()
    barrier.wait(timeout=10)
    for thread in threads:
        thread.join(timeout=15)
    self.assertTrue(all(not thread.is_alive() for thread in threads))
    for record in records:
        self.assertEqual(record.get("status"), 200, record)
        self.assertEqual(
            record["response_json"]["result"]["rows"],
            [["AN-S-1", "Example"], ["AN-S-2", "Link"]],
        )

    def operation(name, args, kwargs):
        return {
            "instance_id": "frozen",
            "operation": name,
            "args": args,
            "kwargs": kwargs,
        }

    run = timed(
        "run",
        "/database",
        operation(
            "run",
            [sql],
            {"page_size": 1, "result_delivery": "inline"},
        ),
    )
    self.assertEqual(run["status"], 200)
    self.assertEqual(
        run["response_json"]["result"]["rows"],
        [["AN-S-1", "Example"]],
    )
    query_id = run["response_json"]["result"]["query_id"]
    page = timed(
        "page",
        "/database",
        operation(
            "page",
            [query_id, 1],
            {"page_size": 1, "result_delivery": "inline"},
        ),
    )
    self.assertEqual(
        page["response_json"]["result"]["rows"],
        [["AN-S-2", "Link"]],
    )
    check = timed("check", "/database", operation("check", [sql], {}))
    self.assertTrue(check["response_json"]["result"]["valid"])
    records.extend([run, page, check])
    return records


def time_snapshot(self, sample, source, expected, sql):
    binary = Path(os.environ["DB_KERNEL_BETA_BINARY"])

    def digest(path):
        with path.open("rb") as file:
            return hashlib.file_digest(file, "sha256").hexdigest()

    with tempfile.TemporaryDirectory(
        prefix="c115-timing-", dir="/private/tmp"
    ) as tmp:
        root = Path(tmp)
        db, sock, grant = (
            root / "project.duckdb",
            root / "s",
            root / "grant",
        )
        shutil.copyfile(source, db)
        self.assertEqual(digest(db), expected)
        grant.write_text("disposable-fixture-grant", encoding="utf-8")
        grant.chmod(0o600)
        start = time.perf_counter_ns()
        process = subprocess.Popen(
            [
                str(binary),
                "--fixture-grant",
                str(db),
                str(sock),
                "frozen",
                str(grant),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
            ]
        )
        try:
            for _ in range(400):
                if sock.exists():
                    break
                if process.poll() is not None:
                    self.fail("timing process exited before readiness")
                time.sleep(0.005)
            else:
                self.fail("timing process did not become ready")
            startup = time.perf_counter_ns() - start
            records = measure_timed_queries(self, sock, sql)
            return {
                "sample": sample + 1,
                "startup_elapsed_ns": startup,
                "snapshot_sha256_before_open": expected,
                "records": records,
            }
        finally:
            process.terminate()
            process.wait(timeout=5)


def run_repeat_private_snapshot_timings(self):
    from c115_frozen_timing import time_snapshot

    source = Path(os.environ["C115_FROZEN_DB"])
    binary = Path(os.environ["DB_KERNEL_BETA_BINARY"])

    def digest(path):
        with path.open("rb") as file:
            return hashlib.file_digest(file, "sha256").hexdigest()

    expected = os.environ["C115_FROZEN_DB_SHA256"]
    self.assertEqual(digest(source), expected)
    self.assertFalse(Path(str(source) + ".wal").exists())
    sql = os.environ["C115_FROZEN_SQL"]
    samples = []
    for sample in range(5):
        samples.append(time_snapshot(self, sample, source, expected, sql))
    self.assertEqual(digest(source), expected)
    print(
        "C115_TIMING_EVIDENCE="
        + json.dumps(
            {
                "database_sha256": expected,
                "binary_sha256": digest(binary),
                "samples": samples,
                "limits": "five sequential fresh copies; socket readiness startup includes subprocess; clients start together but overlap is not asserted",
            },
            sort_keys=True,
        ),
        flush=True,
    )
